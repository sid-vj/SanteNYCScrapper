import logging
import httpx
from datetime import datetime
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

NY_SLA_PENDING_URL = "https://data.ny.gov/resource/f8i8-k2gm.json"

async def fetch_pending_licenses(
    app_token: Optional[str] = None, 
    page_size: int = 1000, 
    max_records: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Fetches pending liquor licenses from the New York State Liquor Authority.
    Uses the Socrata Open Data API (SODA) with pagination.
    
    Args:
        app_token: Optional Socrata App Token (X-App-Token header) to prevent rate limits.
        page_size: Number of records to fetch per page.
        max_records: Optional limit to stop fetching after a certain number of records.
        
    Returns:
        List of normalized raw records.
    """
    logger.info("Initializing NY SLA Pending Licenses data fetch")
    
    headers = {}
    if app_token:
        headers["X-App-Token"] = app_token
        logger.info("Using Socrata App Token for authentication")
        
    all_records = []
    offset = 0
    page_count = 0
    start_time = datetime.utcnow()
    
    # Define clients and timeout
    timeout = httpx.Timeout(30.0, connect=10.0)
    
    async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
        while True:
            params = {
                "$limit": page_size,
                "$offset": offset,
                "$order": "application_id"  # Order by unique application_id for consistent paging
            }
            
            logger.info(f"Fetching page {page_count + 1} (offset: {offset}, limit: {page_size})")
            
            try:
                response = await client.get(NY_SLA_PENDING_URL, params=params)
                response.raise_for_status()
                
                records = response.json()
                if not records:
                    logger.info("No more records returned. Fetching completed.")
                    break
                
                # Log schema of the first page to help development
                if page_count == 0 and len(records) > 0:
                    sample_keys = list(records[0].keys())
                    logger.info(f"Discovered SLA API Schema. Available keys: {sample_keys}")
                    logger.debug(f"Sample raw record: {records[0]}")
                
                all_records.extend(records)
                logger.info(f"Retrieved {len(records)} records. Total so far: {len(all_records)}")
                
                page_count += 1
                offset += page_size
                
                if max_records and len(all_records) >= max_records:
                    logger.info(f"Reached user-specified max records limit of {max_records}. Stopping.")
                    all_records = all_records[:max_records]
                    break
                    
            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP Status Error on page {page_count + 1}: {e.response.status_code} - {e.response.text}")
                raise
            except httpx.RequestError as e:
                logger.error(f"HTTP Request Error on page {page_count + 1}: {e}")
                raise
            except Exception as e:
                logger.error(f"Unexpected error parsing page {page_count + 1}: {e}")
                raise
                
    duration = (datetime.utcnow() - start_time).total_seconds()
    logger.info(f"Successfully retrieved {len(all_records)} total records across {page_count} pages in {duration:.2f} seconds.")
    
    # Normalize records
    normalized_records = []
    retrieved_at = datetime.utcnow().isoformat() + "Z"
    
    for r in all_records:
        normalized = normalize_sla_record(r, retrieved_at)
        normalized_records.append(normalized)
        
    return normalized_records

def normalize_sla_record(raw: Dict[str, Any], retrieved_at: str) -> Dict[str, Any]:
    """
    Maps raw NY SLA fields to our standardized raw data format.
    Ensures missing values are mapped to None rather than raising KeyErrors.
    """
    # Standardize state name where possible to 'NY'
    raw_state = raw.get("state_name")
    normalized_state = "NY"
    if raw_state:
        state_str = str(raw_state).strip().upper()
        if state_str in ["NEW YORK", "NY"]:
            normalized_state = "NY"
        else:
            normalized_state = state_str
            
    return {
        "source_license_id": raw.get("application_id"),
        "license_type": raw.get("type"),
        "license_class": raw.get("class"),
        "license_class_description": raw.get("description"),
        "status": raw.get("status"),
        "legal_name": raw.get("legalname"),
        "dba": raw.get("dba"),
        "street_address": raw.get("actual_address_of_premises"),
        "additional_address_info": raw.get("additional_address_information"),
        "aka_address": raw.get("aka_address"),
        "city": raw.get("city"),
        "county": raw.get("premises_county"),
        "state": normalized_state,
        "zip": raw.get("zip_code"),
        "received_date": raw.get("received_date"),
        "effective_date": None,  # Not present in raw pending schema
        "original_date": None,   # Not present in raw pending schema
        "action_type": None,     # Not present in raw pending schema
        "retrieved_at": retrieved_at,
        "raw_record": raw
    }
