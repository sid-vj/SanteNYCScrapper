import pytest
from src.normalization.license import classify_license_record, LicenseCategory
from src.normalization.address import normalize_address
from src.normalization.company import normalize_company_name

def test_license_classification():
    assert classify_license_record("100")[0] == LicenseCategory.OFF_PREMISE_RETAIL
    assert classify_license_record("91")[0] == LicenseCategory.OFF_PREMISE_RETAIL
    assert classify_license_record("340")[0] == LicenseCategory.ON_PREMISE
    assert classify_license_record("UNKNOWN")[0] == LicenseCategory.UNKNOWN

def test_normalize_address():
    assert normalize_address("123 Main Street", "New York", "NY", "10001") == "123 MAIN ST NEW YORK NY 10001"
    assert normalize_address("456 Broad Way, Suite 200", "Brooklyn", "NY", "11201") == "456 BROAD WAY STE 200 BROOKLYN NY 11201"

def test_normalize_company_name():
    assert normalize_company_name("Sante LLC") == "SANTE LLC"
    assert normalize_company_name("Sante, L.L.C.") == "SANTE LLC"
    assert normalize_company_name("Sante Inc.") == "SANTE INC"
