"""
Santé Pre-Opening Liquor Store Radar
Main entry point for Apify Actor - Change Detection and Historical State V1.
"""
import asyncio
import logging
import time
from datetime import datetime
from apify import Actor

from src.sources.ny_sla import fetch_pending_licenses
from src.normalization.license import classify_license_record, LicenseCategory
from src.normalization.address import normalize_address
from src.normalization.company import normalize_company_name
from src.matching.entity_resolution import evaluate_new_location
from src.matching.change_detector import detect_changes
from src.storage.state import StateManager

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

async def main() -> None:
    """
    Main execution block for the Apify Actor.
    """
    async with Actor:
        Actor.log.info("Starting Santé Pre-Opening Liquor Store Radar - Change Detection V1")
        
        # Get input
        actor_input = await Actor.get_input() or {}
        app_token = actor_input.get("app_token")
        max_records = actor_input.get("max_records")
        page_size = actor_input.get("page_size", 1000)
        
        # Initialize state manager
        state_manager = StateManager()
        await state_manager.load()
        
        start_time = time.time()
        
        # 1. Fetch records
        try:
            raw_records = await fetch_pending_licenses(
                app_token=app_token,
                page_size=page_size,
                max_records=max_records
            )
        except Exception as e:
            Actor.log.error(f"Error fetching pending licenses: {e}")
            await Actor.fail(status_message=f"Fetching failed: {e}")
            return
            
        duration = time.time() - start_time
        total_retrieved = len(raw_records)
        Actor.log.info(f"Retrieved {total_retrieved} records in {duration:.2f} seconds.")
        
        # 2. Normalize and classify incoming records
        normalized_records = []
        for record in raw_records:
            raw_rec = record.get("raw_record", {})
            license_id = record.get("source_license_id")
            
            # Normalize names and address
            normalized_address = normalize_address(
                record.get("street_address"), 
                record.get("city"), 
                record.get("state"), 
                record.get("zip")
            )
            normalized_legal_name = normalize_company_name(record.get("legal_name"))
            normalized_dba = normalize_company_name(record.get("dba"))
            
            # Classify license class
            license_class = record.get("license_class")
            category, class_confidence, class_reason = classify_license_record(license_class)
            
            # Form standardized temporary dict for comparison and evaluation
            cur_record = {
                "source_license_id": license_id,
                "legal_name": normalized_legal_name,
                "dba": normalized_dba,
                "license_type": record.get("license_type"),
                "license_class": license_class,
                "status": record.get("status"),
                "full_address": normalized_address,
                "state": record.get("state"),
                "classification": category.value,
                "classification_confidence": class_confidence,
                "classification_reason": class_reason,
                "raw_record": raw_rec,
                
                # Default empty/uncalculated new location fields (calculated below if retail)
                "is_likely_new_location": "UNKNOWN",
                "new_location_confidence": 0.0,
                "new_location_reason": "Not evaluated (non off-premise retail)"
            }
            
            # Calculate likely new location indicators for retail records
            if category == LicenseCategory.OFF_PREMISE_RETAIL:
                is_new, new_conf, new_reason = evaluate_new_location(cur_record, state_manager)
                cur_record["is_likely_new_location"] = is_new
                cur_record["new_location_confidence"] = new_conf
                cur_record["new_location_reason"] = new_reason
                
            normalized_records.append(cur_record)
            
        # 3. Perform historical change detection
        today_str = datetime.utcnow().strftime("%Y-%m-%d")
        new_state, detected_events = detect_changes(normalized_records, state_manager.state, today_str)
        
        # 4. Open dataset and output events for OFF_PREMISE_RETAIL records
        dataset = await Actor.open_dataset()
        event_count = 0
        
        for ev in detected_events:
            snap = ev["record_snapshot"]
            classification = snap.get("classification")
            
            # Filter: GTM team only cares about Off-Premise Retail events
            if classification == LicenseCategory.OFF_PREMISE_RETAIL.value:
                # Merge into output event schema
                output_event = {
                    "state": ev["state"],
                    "signal_type": ev["event_type"],
                    "signal_date": ev["event_date"],
                    "first_seen": ev["first_seen"],
                    "last_seen": ev["last_seen"],
                    
                    "license_id": ev["license_id"],
                    "license_type": snap.get("license_type"),
                    "license_class": snap.get("license_class"),
                    "license_status": snap.get("status") or snap.get("license_status"),
                    
                    "legal_name": snap.get("legal_name"),
                    "dba": snap.get("dba"),
                    "full_address": snap.get("full_address"),
                    
                    "classification": classification,
                    "classification_confidence": snap.get("classification_confidence", 1.0 if ev["event_type"] == "REMOVED_FROM_PENDING" else 0.0),
                    "classification_reason": snap.get("classification_reason", "Removed from pending"),
                    
                    "is_likely_new_location": snap.get("is_likely_new_location", "FALSE" if ev["event_type"] == "REMOVED_FROM_PENDING" else "UNKNOWN"),
                    "new_location_confidence": snap.get("new_location_confidence", 0.0),
                    "new_location_reason": snap.get("new_location_reason", ""),
                    
                    "details": ev["details"],
                    
                    "source_name": "New York State Liquor Authority",
                    "source_url": "https://data.ny.gov/Economic-Development/Current-SLA-Pending-Licenses/f8i8-k2gm",
                    "retrieved_at": datetime.utcnow().isoformat() + "Z",
                    
                    "raw_record": snap.get("raw_record", {})
                }
                
                await dataset.push_data(output_event)
                event_count += 1
                
        # 5. Save the updated state to the Key-Value store
        state_manager.state = new_state
        await state_manager.save()
        
        # Log final statistics
        Actor.log.info("=== Run Statistics ===")
        Actor.log.info(f"Total processed: {total_retrieved}")
        Actor.log.info(f"Total events detected (all categories): {len(detected_events)}")
        Actor.log.info(f"GTM Retail events written to dataset: {event_count}")
        
        status_message = f"Processed {total_retrieved} records. Retail events: {event_count}."
        await Actor.set_status_message(status_message)

if __name__ == "__main__":
    asyncio.run(main())
