import re

def normalize_company_name(name: str) -> str:
    """
    Normalizes a company's legal name or DBA to a standard format.
    Removes punctuation and standardizes common corporate suffixes.
    """
    if not name:
        return ""
        
    name = str(name).upper()
    
    # Remove punctuation
    name = re.sub(r'[.,\'"]', '', name)
    
    # Standardize suffixes (naive implementation for V1)
    replacements = {
        r'\bL L C\b': 'LLC',
        r'\bINCORPORATED\b': 'INC',
        r'\bCORPORATION\b': 'CORP',
        r'\bCOMPANY\b': 'CO',
        r'\bLIMITED\b': 'LTD',
    }
    
    for pattern, replacement in replacements.items():
        name = re.sub(pattern, replacement, name)
        
    # Reduce multiple spaces to single space
    name = re.sub(r'\s+', ' ', name).strip()
    
    return name
