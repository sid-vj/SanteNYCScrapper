from typing import List, Dict, Any, Tuple
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def detect_changes(
    current_records: List[Dict[str, Any]],
    previous_state: Dict[str, Any],
    today: str
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Compares current run's records against previous state.
    Returns:
        Tuple of (new_state: dict, events: list)
    """
    new_state = {}
    events = []
    
    # Track which previous IDs were processed to find disappeared ones later
    processed_prev_ids = set()
    
    # Build secondary index for previous state: (legal_name, full_address) -> record
    # Skip records with empty legal_name or full_address to avoid false collisions
    secondary_index = {}
    for prev_id, prev_rec in previous_state.items():
        legal = str(prev_rec.get("legal_name", "")).strip().upper()
        addr = str(prev_rec.get("full_address", "")).strip().upper()
        if legal and addr:
            secondary_index[(legal, addr)] = prev_rec
            
    # Track secondary matches to avoid double processing
    processed_secondary_keys = set()
    
    for cur in current_records:
        license_id = cur.get("source_license_id")
        if not license_id:
            continue
            
        cur_legal = str(cur.get("legal_name", "")).strip().upper()
        cur_addr = str(cur.get("full_address", "")).strip().upper()
        sec_key = (cur_legal, cur_addr)
        
        # 1. Primary match by license ID
        prev_rec = previous_state.get(license_id)
        matched_by = "primary"
        
        # 2. Secondary match if primary fails
        if not prev_rec and sec_key in secondary_index:
            prev_rec = secondary_index[sec_key]
            matched_by = "secondary"
            logger.info(f"Secondary match found for {license_id} via {sec_key}")
            
        if not prev_rec:
            # Case A: Brand New Record
            event = {
                "state": cur.get("state", "NY"),
                "license_id": license_id,
                "event_type": "NEW_APPLICATION",
                "event_date": today,
                "first_seen": today,
                "last_seen": today,
                "details": {
                    "previous_value": None,
                    "current_value": "Pending",
                    "change_date": today
                },
                "record_snapshot": cur
            }
            events.append(event)
            
            new_state[license_id] = {
                "legal_name": cur.get("legal_name"),
                "dba": cur.get("dba"),
                "license_type": cur.get("license_type"),
                "license_class": cur.get("license_class"),
                "status": cur.get("status"),
                "full_address": cur.get("full_address"),
                "first_seen": today,
                "last_seen": today
            }
        else:
            prev_id = prev_rec.get("license_id") or license_id
            processed_prev_ids.add(prev_id)
            
            # Extract historical values
            prev_status = prev_rec.get("status")
            prev_address = prev_rec.get("full_address")
            prev_legal = prev_rec.get("legal_name")
            prev_dba = prev_rec.get("dba")
            prev_class = prev_rec.get("license_class")
            prev_type = prev_rec.get("license_type")
            first_seen = prev_rec.get("first_seen", today)
            
            # Detect changes
            cur_status = cur.get("status")
            cur_address = cur.get("full_address")
            cur_legal = cur.get("legal_name")
            cur_dba = cur.get("dba")
            cur_class = cur.get("license_class")
            cur_type = cur.get("license_type")
            
            change_detected = False
            event_type = None
            details = {}
            
            # Heuristic for Newly Active status changes in NY SLA
            is_newly_active = (
                prev_status != cur_status and 
                cur_status in ["Conditionally Approved", "Approved", "Active"]
            )
            
            if is_newly_active:
                event_type = "NEWLY_ACTIVE"
                details = {
                    "previous_value": prev_status,
                    "current_value": cur_status,
                    "change_date": today
                }
                change_detected = True
            elif prev_status != cur_status:
                event_type = "STATUS_CHANGED"
                details = {
                    "previous_value": prev_status,
                    "current_value": cur_status,
                    "change_date": today
                }
                change_detected = True
            elif prev_address != cur_address:
                event_type = "ADDRESS_CHANGED"
                details = {
                    "previous_value": prev_address,
                    "current_value": cur_address,
                    "change_date": today
                }
                change_detected = True
            elif prev_legal != cur_legal or prev_dba != cur_dba:
                event_type = "OWNER_CHANGED"
                details = {
                    "previous_value": f"{prev_legal} (DBA: {prev_dba})",
                    "current_value": f"{cur_legal} (DBA: {cur_dba})",
                    "change_date": today
                }
                change_detected = True
            elif prev_class != cur_class or prev_type != cur_type:
                event_type = "LICENSE_TYPE_CHANGED"
                details = {
                    "previous_value": f"{prev_type} / {prev_class}",
                    "current_value": f"{cur_type} / {cur_class}",
                    "change_date": today
                }
                change_detected = True
                
            if change_detected:
                event = {
                    "state": cur.get("state", "NY"),
                    "license_id": license_id,
                    "event_type": event_type,
                    "event_date": today,
                    "first_seen": first_seen,
                    "last_seen": today,
                    "details": details,
                    "record_snapshot": cur
                }
                events.append(event)
                
            # Update state entry
            new_state[license_id] = {
                "legal_name": cur_legal if change_detected else prev_legal,
                "dba": cur_dba if change_detected else prev_dba,
                "license_type": cur_type if change_detected else prev_type,
                "license_class": cur_class if change_detected else prev_class,
                "status": cur_status if change_detected else prev_status,
                "full_address": cur_address if change_detected else prev_address,
                "classification": cur.get("classification"),
                "first_seen": first_seen,
                "last_seen": today
            }
            
    # 4. Check for disappeared records (REMOVED_FROM_PENDING)
    for prev_id, prev_rec in previous_state.items():
        if prev_id not in processed_prev_ids and prev_id not in new_state:
            # Record disappeared from source pending dataset
            event = {
                "state": prev_rec.get("state", "NY"),
                "license_id": prev_id,
                "event_type": "REMOVED_FROM_PENDING",
                "event_date": today,
                "first_seen": prev_rec.get("first_seen", today),
                "last_seen": today,
                "details": {
                    "previous_value": prev_rec.get("status"),
                    "current_value": "REMOVED",
                    "change_date": today
                },
                "record_snapshot": {
                    "license_id": prev_id,
                    "legal_name": prev_rec.get("legal_name"),
                    "dba": prev_rec.get("dba"),
                    "license_type": prev_rec.get("license_type"),
                    "license_class": prev_rec.get("license_class"),
                    "license_status": prev_rec.get("status"),
                    "full_address": prev_rec.get("full_address"),
                    "classification": prev_rec.get("classification"),
                }
            }
            events.append(event)
            # We do NOT add this record to new_state since it has been removed from pending.
            
    return new_state, events
