from src.normalization.license import LicenseCategory

# Mapping of NY SLA License Classes to Category, Description, Source, and Confidence.
# Source reference: NY SLA API data description field for Current Pending Licenses.
NY_LICENSE_TYPES = {
    # Off-Premise Retail
    "100": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Liquor Store",
        "source": "NY SLA Class 100",
        "confidence": 1.0
    },
    "91": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Wine Store",
        "source": "NY SLA Class 91",
        "confidence": 1.0
    },
    "71": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Grocery Store (Beer)",
        "source": "NY SLA Class 71",
        "confidence": 0.90
    },
    "81": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Grocery Store (Beer)",
        "source": "NY SLA Class 81",
        "confidence": 0.90
    },
    "82": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Drug Store (Beer)",
        "source": "NY SLA Class 82",
        "confidence": 0.80
    },
    "92": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Roadside Farm Market",
        "source": "NY SLA Class 92",
        "confidence": 0.70
    },
    "1": {
        "category": LicenseCategory.OFF_PREMISE_RETAIL,
        "description": "Wholesale Beer (Retail)",
        "source": "NY SLA Class 1",
        "confidence": 0.70
    },

    # On-Premise Retail
    "340": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Restaurant",
        "source": "NY SLA Class 340",
        "confidence": 1.0
    },
    "111": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Restaurant",
        "source": "NY SLA Class 111",
        "confidence": 1.0
    },
    "240": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Restaurant",
        "source": "NY SLA Class 240",
        "confidence": 1.0
    },
    "341": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Restaurant",
        "source": "NY SLA Class 341",
        "confidence": 1.0
    },
    "241": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Restaurant",
        "source": "NY SLA Class 241",
        "confidence": 1.0
    },
    "349": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Club",
        "source": "NY SLA Class 349",
        "confidence": 1.0
    },
    "249": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Club",
        "source": "NY SLA Class 249",
        "confidence": 1.0
    },
    "350": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Club",
        "source": "NY SLA Class 350",
        "confidence": 1.0
    },
    "425": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "For-profit Club",
        "source": "NY SLA Class 425",
        "confidence": 1.0
    },
    "343": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Hotel",
        "source": "NY SLA Class 343",
        "confidence": 1.0
    },
    "243": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Hotel",
        "source": "NY SLA Class 243",
        "confidence": 1.0
    },
    "344": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Hotel Liquor",
        "source": "NY SLA Class 344",
        "confidence": 1.0
    },
    "417": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Cabaret",
        "source": "NY SLA Class 417",
        "confidence": 1.0
    },
    "388": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Night Club",
        "source": "NY SLA Class 388",
        "confidence": 1.0
    },
    "382": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Bowling Establishment",
        "source": "NY SLA Class 382",
        "confidence": 1.0
    },
    "361": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Vessel",
        "source": "NY SLA Class 361",
        "confidence": 1.0
    },
    "362": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Vessel",
        "source": "NY SLA Class 362",
        "confidence": 1.0
    },
    "373": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Legitimate theatre",
        "source": "NY SLA Class 373",
        "confidence": 1.0
    },
    "427": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Corporate Dining",
        "source": "NY SLA Class 427",
        "confidence": 1.0
    },
    "409": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Athletic/Sporting Event Large Gathering Venue",
        "source": "NY SLA Class 409",
        "confidence": 1.0
    },
    "138": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Food & Beverage Business",
        "source": "NY SLA Class 138",
        "confidence": 1.0
    },
    "267": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Food & Beverage Business",
        "source": "NY SLA Class 267",
        "confidence": 1.0
    },
    "370": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Food & Beverage Business",
        "source": "NY SLA Class 370",
        "confidence": 1.0
    },
    "139": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Food & Beverage Business",
        "source": "NY SLA Class 139",
        "confidence": 1.0
    },
    "268": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Food & Beverage Business",
        "source": "NY SLA Class 268",
        "confidence": 1.0
    },
    "371": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Food & Beverage Business",
        "source": "NY SLA Class 371",
        "confidence": 1.0
    },
    "246": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Catering Establishment",
        "source": "NY SLA Class 246",
        "confidence": 1.0
    },
    "346": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Catering Establishment",
        "source": "NY SLA Class 346",
        "confidence": 1.0
    },
    "347": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Summer Catering Establishment",
        "source": "NY SLA Class 347",
        "confidence": 1.0
    },
    "415": {
        "category": LicenseCategory.ON_PREMISE,
        "description": "Bottle Club",
        "source": "NY SLA Class 415",
        "confidence": 1.0
    },

    # Wholesale / Distribution
    "9": {
        "category": LicenseCategory.WHOLESALE,
        "description": "Wholesale Liquor",
        "source": "NY SLA Class 9",
        "confidence": 1.0
    },
    "7": {
        "category": LicenseCategory.WHOLESALE,
        "description": "Wholesale Wine",
        "source": "NY SLA Class 7",
        "confidence": 1.0
    },
    "2": {
        "category": LicenseCategory.WHOLESALE,
        "description": "Wholesale Beer",
        "source": "NY SLA Class 2",
        "confidence": 1.0
    },
    "11": {
        "category": LicenseCategory.WHOLESALE,
        "description": "Importer",
        "source": "NY SLA Class 11",
        "confidence": 1.0
    },

    # Manufacturing
    "14": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Micro-Brewer",
        "source": "NY SLA Class 14",
        "confidence": 1.0
    },
    "18": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Micro-Brewer 3 Year",
        "source": "NY SLA Class 18",
        "confidence": 1.0
    },
    "15": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Farm Brewer",
        "source": "NY SLA Class 15",
        "confidence": 1.0
    },
    "25": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Farm Cidery",
        "source": "NY SLA Class 25",
        "confidence": 1.0
    },
    "31": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Winery",
        "source": "NY SLA Class 31",
        "confidence": 1.0
    },
    "32": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Farm Winery",
        "source": "NY SLA Class 32",
        "confidence": 1.0
    },
    "37": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "MicroFarm Winery",
        "source": "NY SLA Class 37",
        "confidence": 1.0
    },
    "52": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Distiller Class A-1 (Micro-distiller)",
        "source": "NY SLA Class 52",
        "confidence": 1.0
    },
    "54": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Distiller Class B-1 (Micro-rectifier)",
        "source": "NY SLA Class 54",
        "confidence": 1.0
    },
    "56": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Distiller Class D (Farm Distiller)",
        "source": "NY SLA Class 56",
        "confidence": 1.0
    },
    "416": {
        "category": LicenseCategory.MANUFACTURING,
        "description": "Restaurant Brewer",
        "source": "NY SLA Class 416",
        "confidence": 1.0
    },

    # Other
    "57": {
        "category": LicenseCategory.OTHER,
        "description": "Brand Owner",
        "source": "NY SLA Class 57",
        "confidence": 1.0
    },
    "36": {
        "category": LicenseCategory.OTHER,
        "description": "Direct Shipper Wine",
        "source": "NY SLA Class 36",
        "confidence": 1.0
    },
    "101": {
        "category": LicenseCategory.OTHER,
        "description": "Off Premises Caterer Establishment",
        "source": "NY SLA Class 101",
        "confidence": 1.0
    }
}
