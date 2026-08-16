from typing import List, Tuple

def calculate_signal_score(
    is_off_premise_retail: bool,
    location_status: str,
    license_category: str,
    status: str
) -> Tuple[int, List[str]]:
    """
    Calculates the confidence score that this is a NEW STORE.
    Returns (score, list_of_reasons).
    """
    score = 0
    reasons = []

    # Positive scoring
    if is_off_premise_retail:
        score += 50
        reasons.append("New off-premise retail application")
        
    if "PENDING" in str(status).upper():
        score += 20
        reasons.append("Application is pending")
        
    if location_status == "NEW_LOCATION":
        score += 15
        reasons.append("Previously unseen physical location")
        
    # We could add more checks here like "Previously unseen license" (+10) 
    # if it's the first time we see this license_id. We'll assume the state manager handles that.

    # Negative scoring
    if location_status == "RENEWAL":
        score -= 40
        reasons.append("Renewal")
    elif location_status == "TRANSFER":
        score -= 30
        reasons.append("Transfer")
    elif location_status == "EXISTING_LOCATION":
        score -= 30
        reasons.append("Existing active retailer at same address")

    if license_category == "ON_PREMISE":
        score -= 30
        reasons.append("Restaurant/bar")
    elif license_category in ["MANUFACTURING", "DISTRIBUTION", "WHOLESALE"]:
        score -= 20
        reasons.append("Manufacturer/distributor")

    return max(0, min(score, 100)), reasons  # Cap score between 0 and 100
