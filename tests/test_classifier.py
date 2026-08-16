import pytest
from src.normalization.license import classify_license_record, LicenseCategory
from src.matching.entity_resolution import evaluate_new_location
from src.storage.state import StateManager

# 1-5. Test License Type Classifications
def test_known_off_premise_retail():
    # Class "100" is Liquor Store in NY
    category, confidence, reason = classify_license_record("100")
    assert category == LicenseCategory.OFF_PREMISE_RETAIL
    assert confidence == 1.0
    assert "Liquor Store" in reason

    # Class "91" is Wine Store in NY
    category, confidence, reason = classify_license_record("91")
    assert category == LicenseCategory.OFF_PREMISE_RETAIL
    assert confidence == 1.0
    assert "Wine Store" in reason

def test_known_restaurant_bar():
    # Class "340" is Restaurant in NY
    category, confidence, reason = classify_license_record("340")
    assert category == LicenseCategory.ON_PREMISE
    assert confidence == 1.0
    assert "Restaurant" in reason

def test_known_manufacturer():
    # Class "31" is Winery in NY
    category, confidence, reason = classify_license_record("31")
    assert category == LicenseCategory.MANUFACTURING
    assert confidence == 1.0
    assert "Winery" in reason

def test_known_distributor():
    # Class "9" is Wholesale Liquor in NY
    category, confidence, reason = classify_license_record("9")
    assert category == LicenseCategory.WHOLESALE
    assert confidence == 1.0
    assert "Wholesale Liquor" in reason

def test_unknown_license_type():
    category, confidence, reason = classify_license_record("999")
    assert category == LicenseCategory.UNKNOWN
    assert confidence == 0.0
    assert "Unmapped license class" in reason


# 6-8. Test Location Heuristics (Transfer, Renewal, Duplicate)
@pytest.fixture
def state_manager():
    sm = StateManager()
    # Populate with some mock historical data
    sm.state = {
        "NA-0100-25-100001": {
            "legal_name": "OLD LIQUOR CORP",
            "dba": "OLD DBAS",
            "full_address": "123 MAIN ST NEW YORK NY 10001",
            "status": "Under Review"
        }
    }
    return sm

def test_new_location(state_manager):
    # Brand new address & ID
    record = {
        "source_license_id": "NA-0100-26-200002",
        "legal_name": "NEW LIQUOR CORP",
        "dba": "NEW DBAS",
        "full_address": "456 BROADWAY NEW YORK NY 10012"
    }
    status, confidence, reason = evaluate_new_location(record, state_manager)
    assert status == "TRUE"
    assert confidence == 0.90
    assert "Previously unseen" in reason

def test_transfer_location(state_manager):
    # Address exists, but with a different applicant
    record = {
        "source_license_id": "NA-0100-26-300003",
        "legal_name": "NEW TRANSFEREE CORP",
        "dba": "NEW DBAS",
        "full_address": "123 MAIN ST NEW YORK NY 10001"
    }
    status, confidence, reason = evaluate_new_location(record, state_manager)
    assert status == "FALSE"
    assert confidence == 0.80
    assert "likely transfer" in reason

def test_renewal_location(state_manager):
    # Address exists, and same applicant, different license ID
    record = {
        "source_license_id": "NA-0100-26-400004",
        "legal_name": "OLD LIQUOR CORP",
        "dba": "OLD DBAS",
        "full_address": "123 MAIN ST NEW YORK NY 10001"
    }
    status, confidence, reason = evaluate_new_location(record, state_manager)
    assert status == "FALSE"
    assert confidence == 0.85
    assert "likely renewal" in reason

def test_duplicate_record(state_manager):
    # Same ID and same address
    record = {
        "source_license_id": "NA-0100-25-100001",
        "legal_name": "OLD LIQUOR CORP",
        "dba": "OLD DBAS",
        "full_address": "123 MAIN ST NEW YORK NY 10001"
    }
    status, confidence, reason = evaluate_new_location(record, state_manager)
    assert status == "FALSE"
    assert confidence == 0.95
    assert "Duplicate record" in reason
