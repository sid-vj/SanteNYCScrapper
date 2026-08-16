import logging
from datetime import datetime
from apify import Actor

from src.sources.ny_sla import fetch_ny_sla_pending_licenses
from src.normalization.license import classify_license, LicenseCategory
from src.normalization.address import normalize_address
from src.normalization.company import normalize_company_name
from src.storage.state import StateManager
from src.matching.entity_resolution import EntityResolution
from src.scoring.signal_score import calculate_signal_score

logger = logging.getLogger(__name__)

async def run_new_york_radar():
    """
    Orchestrates the New York Pre-Opening Liquor Store Radar workflow.
    """
    logger.info("Starting New York Radar Workflow")
    
    # 1. Initialize dependencies
    state_manager = StateManager()
    await state_manager.load()
    entity_resolver = EntityResolution()
    
    # Pre-load seen addresses from existing state into entity resolver
    for record in state_manager.state.values():
        if "full_address" in record:
            entity_resolver.record_address(record["full_address"])
            
    # Statistics
    stats = {
        "total_source_records": 0,
        "retail_candidates": 0,
        "excluded_records": 0,
        "unknown_license_types": 0,
        "new_applications": 0,
        "existing_locations": 0,
        "transfers": 0,
        "renewals": 0,
        "status_changes": 0,
        "newly_active": 0,
        "errors": 0,
        "runtime_start": datetime.utcnow().isoformat()
    }

    try:
        # 2. Fetch raw data
        raw_records = await fetch_ny_sla_pending_licenses()
        stats["total_source_records"] = len(raw_records)
        
        # Open Dataset for saving GTM leads
        dataset = await Actor.open_dataset()
        
        # 3. Process records
        for raw_record in raw_records:
            try:
                license_id = raw_record.get("serial_number", "UNKNOWN")
                if license_id == "UNKNOWN":
                    continue
                
                # License Normalization
                license_class = raw_record.get("license_class", "")
                license_type_str = raw_record.get("license_type_name", "") # NY API provides type
                
                category = classify_license(license_class)
                
                if category == LicenseCategory.UNKNOWN:
                    stats["unknown_license_types"] += 1
                    
                is_off_premise = (category == LicenseCategory.OFF_PREMISE_RETAIL)
                
                if not is_off_premise:
                    stats["excluded_records"] += 1
                    # In a full system we might still process other types for different ICPs, 
                    # but for this specific "New Liquor Store Radar" ICP, we skip non-retail.
                    continue
                    
                stats["retail_candidates"] += 1

                # Normalization
                street = raw_record.get("premise_address", "")
                city = raw_record.get("premise_city", "")
                state = raw_record.get("premise_state", "NY")
                zip_code = raw_record.get("premise_zip", "")
                
                normalized_address = normalize_address(street, city, state, zip_code)
                normalized_legal_name = normalize_company_name(raw_record.get("applicant_name", ""))
                normalized_dba = normalize_company_name(raw_record.get("dba_name", ""))
                
                # Change Detection & Status
                # Check if we've seen this license before
                previous_record = state_manager.get_record(license_id)
                current_status = "PENDING"  # Default since this is the pending dataset
                signal_type = "NEW_APPLICATION"
                
                if previous_record:
                    # We've seen it. Has the status changed?
                    if previous_record.get("status") != current_status:
                        signal_type = "STATUS_CHANGED"
                        stats["status_changes"] += 1
                    else:
                        signal_type = "NO_CHANGE"
                else:
                    stats["new_applications"] += 1
                
                # If no change, we might skip outputting to the dataset, but we'll save state.
                if signal_type == "NO_CHANGE":
                    state_manager.update_record(license_id, {"status": current_status, "full_address": normalized_address})
                    continue

                # Entity Resolution (New location vs Transfer etc)
                location_status = entity_resolver.determine_location_status(
                    is_new_application=(signal_type == "NEW_APPLICATION"),
                    normalized_address=normalized_address,
                    license_type=license_type_str
                )
                
                if location_status == "EXISTING_LOCATION":
                    stats["existing_locations"] += 1
                elif location_status == "TRANSFER":
                    stats["transfers"] += 1
                elif location_status == "RENEWAL":
                    stats["renewals"] += 1

                # Record the address as seen for future records in this run
                entity_resolver.record_address(normalized_address)

                # Scoring
                score, reasons = calculate_signal_score(
                    is_off_premise_retail=is_off_premise,
                    location_status=location_status,
                    license_category=category.value,
                    status=current_status
                )
                
                # Update State
                first_seen = previous_record.get("first_seen") if previous_record else datetime.utcnow().strftime("%Y-%m-%d")
                
                state_record = {
                    "status": current_status,
                    "full_address": normalized_address,
                    "first_seen": first_seen
                }
                state_manager.update_record(license_id, state_record)
                
                # Output to Apify Dataset
                gtm_record = {
                    "state": "NY",
                    "signal_type": signal_type,
                    "signal_date": datetime.utcnow().strftime("%Y-%m-%d"),
                    
                    "first_seen": first_seen,
                    "last_seen": datetime.utcnow().strftime("%Y-%m-%d"),
                    
                    "license_id": license_id,
                    "license_type": license_type_str,
                    "license_class": license_class,
                    "license_status": current_status,
                    
                    "legal_name": normalized_legal_name,
                    "dba": normalized_dba,
                    
                    "street": street,
                    "city": city,
                    "county": raw_record.get("county", ""),
                    "state_addr": state,
                    "zip": zip_code,
                    "full_address": normalized_address,
                    
                    "is_off_premise_retail": is_off_premise,
                    "is_likely_new_location": (location_status == "NEW_LOCATION"),
                    
                    "signal_score": score,
                    "score_reasons": reasons,
                    
                    "source_name": "New York State Liquor Authority",
                    "source_url": "https://data.ny.gov/Economic-Development/Current-SLA-Pending-Licenses/f8i8-k2gm",
                    
                    "retrieved_at": datetime.utcnow().isoformat(),
                    
                    "raw_record": raw_record
                }
                
                await dataset.push_data(gtm_record)
                
            except Exception as e:
                logger.error(f"Error processing record {license_id}: {e}")
                stats["errors"] += 1
                
        # 4. Save State
        await state_manager.save()
        
    except Exception as e:
        logger.error(f"Critical error in New York Radar: {e}")
        stats["errors"] += 1
    finally:
        stats["runtime_end"] = datetime.utcnow().isoformat()
        
    return stats
