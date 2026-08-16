import asyncio
import random
import json
import os
import time
from typing import Dict, Any, List
import logging

from src.sources.ny_sla import fetch_pending_licenses
from src.normalization.license import classify_license_record, LicenseCategory
from src.normalization.address import normalize_address
from src.normalization.company import normalize_company_name
from src.matching.entity_resolution import evaluate_new_location
from src.storage.state import StateManager
from src.scoring.signal_score import calculate_signal_score

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

async def run_validation():
    logger.info("Starting NY Radar Validation Data Generation")
    
    # Initialize state manager with mock/clean state for evaluation
    state_manager = StateManager()
    await state_manager.load()
    
    # Fetch full dataset
    raw_records = await fetch_pending_licenses(page_size=1000)
    
    candidates = []
    
    for record in raw_records:
        license_class = record.get("license_class")
        license_type = record.get("license_type")
        license_id = record.get("source_license_id")
        legal_name = record.get("legal_name")
        dba = record.get("dba")
        street = record.get("street_address")
        city = record.get("city")
        state = record.get("state")
        zip_code = record.get("zip")
        status = record.get("status")
        
        # Normalization
        norm_address = normalize_address(street, city, state, zip_code)
        norm_legal = normalize_company_name(legal_name)
        norm_dba = normalize_company_name(dba)
        
        # Classification
        category, class_conf, class_reason = classify_license_record(license_class)
        
        # New location evaluation
        eval_record = {
            "source_license_id": license_id,
            "full_address": norm_address,
            "legal_name": norm_legal,
            "dba": norm_dba
        }
        is_new, new_conf, new_reason = evaluate_new_location(eval_record, state_manager)
        
        # Scoring
        is_retail = (category == LicenseCategory.OFF_PREMISE_RETAIL)
        score, score_reasons = calculate_signal_score(
            is_off_premise_retail=is_retail,
            location_status="NEW_LOCATION" if is_new == "TRUE" else ("TRANSFER" if "transfer" in new_reason.lower() else "EXISTING_LOCATION"),
            license_category=category.value,
            status=status
        )
        
        candidate = {
            "license_id": license_id,
            "legal_name": norm_legal,
            "dba": norm_dba,
            "address": norm_address,
            "license_type": license_type,
            "license_class": license_class,
            "license_class_description": record.get("license_class_description"),
            "status": status,
            "classification": category.value,
            "classification_confidence": class_conf,
            "classification_reason": class_reason,
            "new_location_classification": is_new,
            "new_location_confidence": new_conf,
            "new_location_reason": new_reason,
            "signal_score": score,
            "score_reasons": score_reasons,
            "source_url": "https://data.ny.gov/Economic-Development/Current-SLA-Pending-Licenses/f8i8-k2gm",
            "raw_record": record.get("raw_record")
        }
        
        candidates.append(candidate)
        
    # Group candidates
    high_conf = []
    med_conf = []
    excluded = []
    unknown = []
    
    for c in candidates:
        if c["classification"] == "UNKNOWN":
            unknown.append(c)
        elif c["classification"] != "OFF_PREMISE_RETAIL":
            excluded.append(c)
        else:
            # Off-premise retail candidates
            if c["signal_score"] >= 70:
                high_conf.append(c)
            else:
                med_conf.append(c)
                
    logger.info(f"Total candidates processed: {len(candidates)}")
    logger.info(f"High-Confidence retail: {len(high_conf)}")
    logger.info(f"Medium-Confidence retail: {len(med_conf)}")
    logger.info(f"Excluded non-retail: {len(excluded)}")
    logger.info(f"Unknown classes: {len(unknown)}")
    
    # Save the complete validation dataset
    os.makedirs("storage", exist_ok=True)
    with open("storage/validation_dataset.json", "w") as f:
        json.dump(candidates, f, indent=2)
    logger.info("Saved full validation dataset to storage/validation_dataset.json")
    
    # Randomly select 25 from each category (or maximum available)
    random.seed(42)  # For reproducibility
    samples = {
        "high_confidence_samples": random.sample(high_conf, min(25, len(high_conf))),
        "medium_confidence_samples": random.sample(med_conf, min(25, len(med_conf))),
        "excluded_samples": random.sample(excluded, min(25, len(excluded))),
        "unknown_samples": random.sample(unknown, min(25, len(unknown)))
    }
    
    # Save validation samples
    with open("storage/validation_samples.json", "w") as f:
        json.dump(samples, f, indent=2)
    logger.info("Saved validation samples to storage/validation_samples.json")
    
if __name__ == "__main__":
    asyncio.run(run_validation())
