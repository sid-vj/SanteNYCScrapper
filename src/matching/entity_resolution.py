from typing import Tuple, Dict, Any, Optional
import logging
from src.storage.state import StateManager

logger = logging.getLogger(__name__)

def evaluate_new_location(
    record: Dict[str, Any], 
    state_manager: StateManager
) -> Tuple[str, float, str]:
    """
    Evaluates whether an application is for a new physical off-premise retail location.
    
    Returns:
        Tuple of (is_likely_new_location: str ["TRUE", "FALSE", "UNKNOWN"], confidence: float, reason: str)
    """
    license_id = str(record.get("source_license_id", ""))
    normalized_address = record.get("full_address", "")
    legal_name = record.get("legal_name", "")
    dba = record.get("dba", "")
    
    # 1. Keyword check in DBA or Legal Name for transfer/renewal signals
    import re
    name_check_str = f"{legal_name} {dba}".upper()
    transfer_keywords = [r"\bTRANSFER\b", r"\bCORP CHANGE\b", r"\bOFFICER CHANGE\b"]
    if any(re.search(pattern, name_check_str) for pattern in transfer_keywords):
        return "FALSE", 0.90, "Name contains transfer/change keywords"
        
    # 2. Check history via StateManager
    # Scan previous run states to find matches by address or license ID
    address_matches = []
    id_matches = []
    
    for prev_id, prev_rec in state_manager.state.items():
        if prev_id == license_id:
            id_matches.append(prev_rec)
        if prev_rec.get("full_address") == normalized_address:
            address_matches.append(prev_rec)
            
    # Heuristics based on state comparison:
    
    # Scenario A: Exact same license ID already seen
    if id_matches:
        prev_rec = id_matches[0]
        # Same ID, same address -> duplicate or status update
        if prev_rec.get("full_address") == normalized_address:
            return "FALSE", 0.95, f"Duplicate record or status update for existing application {license_id}"
        else:
            # Same ID, different address -> address changed
            return "UNKNOWN", 0.50, f"Application {license_id} moved from {prev_rec.get('full_address')} to {normalized_address}"

    # Scenario B: Address has been seen before under a different license ID
    if address_matches:
        # Check if the applicant name is the same
        for prev_rec in address_matches:
            prev_legal = prev_rec.get("legal_name", "")
            prev_dba = prev_rec.get("dba", "")
            
            # Simple check if legal name or DBA is similar/same
            if (legal_name and legal_name == prev_legal) or (dba and dba == prev_dba):
                # Same address, same applicant, different license ID -> Renewal or class change
                return "FALSE", 0.85, f"Existing active/pending license for the same business at this address (likely renewal)"
            
        # Same address, different applicant -> Transfer of ownership
        return "FALSE", 0.80, "Address already exists with a different application or business name (likely transfer)"

    # Scenario C: Brand new premises address and brand new license ID
    if normalized_address:
        # Check if we have active license database context (in V1 we only have state_manager)
        return "TRUE", 0.90, "Previously unseen premises address and license application ID"

    return "UNKNOWN", 0.0, "Insufficient historical or address data to determine location status"
