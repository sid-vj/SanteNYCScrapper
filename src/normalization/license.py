from enum import Enum
from typing import Tuple

class LicenseCategory(Enum):
    OFF_PREMISE_RETAIL = "OFF_PREMISE_RETAIL"
    ON_PREMISE = "ON_PREMISE"
    MANUFACTURING = "MANUFACTURING"
    DISTRIBUTION = "DISTRIBUTION"
    WHOLESALE = "WHOLESALE"
    TEMPORARY = "TEMPORARY"
    OTHER = "OTHER"
    UNKNOWN = "UNKNOWN"

def classify_license_record(license_class: str) -> Tuple[LicenseCategory, float, str]:
    """
    Classifies a raw NY SLA license class into our standardized categories
    using the configuration mapping in src.config.ny_license_types.
    
    Returns:
        Tuple of (LicenseCategory, confidence, reason_string)
    """
    # Import inside to prevent circular dependencies if they ever arise
    from src.config.ny_license_types import NY_LICENSE_TYPES
    
    if not license_class:
        return LicenseCategory.UNKNOWN, 0.0, "Missing or empty license class"
        
    class_key = str(license_class).strip()
    
    if class_key in NY_LICENSE_TYPES:
        info = NY_LICENSE_TYPES[class_key]
        category = info["category"]
        confidence = info["confidence"]
        description = info["description"]
        reason = f"Mapped to {category.value} based on Class {class_key} ({description})"
        return category, confidence, reason
        
    return LicenseCategory.UNKNOWN, 0.0, f"Unmapped license class: {class_key}"
