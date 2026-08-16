import re

def normalize_address(street: str, city: str, state: str, zip_code: str) -> str:
    """
    Normalizes the address components into a single standard string.
    Removes common variations (Street -> ST, Suite -> STE).
    """
    if not street:
        return ""
        
    # Combine components
    components = [str(street)]
    if city:
        components.append(str(city))
    if state:
        components.append(str(state))
    if zip_code:
        components.append(str(zip_code))
        
    address = ", ".join(components).upper()
    
    # Common abbreviations
    replacements = {
        r'\bSTREET\b': 'ST',
        r'\bAVENUE\b': 'AVE',
        r'\bBOULEVARD\b': 'BLVD',
        r'\bROAD\b': 'RD',
        r'\bDRIVE\b': 'DR',
        r'\bLANE\b': 'LN',
        r'\bCOURT\b': 'CT',
        r'\bSUITE\b': 'STE',
        r'\bUNIT\b': '#',
        r'\bAPARTMENT\b': 'APT',
        r'\bROOM\b': 'RM',
        r'\bBUILDING\b': 'BLDG',
        r'[.,]': '', # Remove punctuation
    }
    
    for pattern, replacement in replacements.items():
        address = re.sub(pattern, replacement, address)
        
    # Reduce multiple spaces to single space
    address = re.sub(r'\s+', ' ', address).strip()
    
    return address
