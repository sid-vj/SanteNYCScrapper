# Santé Pre-Opening Liquor Store Radar - NY Data Connector

This module implements the **New York State Liquor Authority (SLA)** data connector to retrieve pending liquor license applications. It is designed to run as an Apify Actor.

## Data Source Information

- **Source Name:** New York State Liquor Authority (NY SLA)
- **Dataset Description:** Current SLA Pending Licenses
- **Official Portal:** [data.ny.gov Portal](https://data.ny.gov/Economic-Development/Current-SLA-Pending-Licenses/f8i8-k2gm)
- **API Endpoint:** `https://data.ny.gov/resource/f8i8-k2gm.json`

## Discovered API Schema

The Socrata Open Data API returns the following schema for pending license records:

| Field Name | Type | Description |
| --- | --- | --- |
| `application_id` | String | Unique identifier for the application (e.g., `NA-0001-25-124917`) |
| `premises_county` | String | County of the premises |
| `type` | String | Numeric type of the license (e.g., `1` for Retail Beer/Wine/Liquor) |
| `class` | String | Alpha/numeric code for the license class (e.g., `1`, `L`, `W`) |
| `description` | String | Description of the license class (e.g., `Wholesale Beer (Retail)`) |
| `legalname` | String | Registered legal name of the entity |
| `dba` | String | Doing Business As name |
| `actual_address_of_premises` | String | Street address |
| `additional_address_information` | String | Suite, unit, or floor info (if available) |
| `aka_address` | String | Alternative address (if available) |
| `city` | String | Premises city |
| `state_name` | String | Premises state (normalized to `NY`) |
| `zip_code` | String | Zip code |
| `received_date` | String (ISO-8601) | Date when the application was received by SLA |
| `status` | String | Status of the application (e.g. `Conditionally Approved`, `Under Review`, `IntakeComplete`) |
| `georeference` | Object | Geospatial point coordinates |

## Pagination & Performance

- The dataset contains thousands of active pending license records. Socrata SODA API defaults to a page size limit of 1000.
- **Pagination Strategy:** The connector uses `$limit` and `$offset` parameters to iterate through pages.
- **Consistency:** The query includes `$order=application_id` to guarantee a stable pagination order.
- **Authentication:** Accepts an optional Socrata App Token (`X-App-Token` header) to increase rate limit headroom in production environments.

## Update Behavior

- The data.ny.gov dataset is typically updated on a **daily basis**.
- Running the connector fetches the complete active pending set at that moment.

## How to Run the Connector

### Local Execution (Without Apify Platform)

1. Make sure Python 3.11+ is installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set configuration in local Apify input file: `storage/key_value_stores/default/INPUT.json`
   ```json
   {
     "max_records": 150,
     "page_size": 50,
     "sample_size": 10
   }
   ```
4. Run the main Actor script:
   ```bash
   python3 -m src.main
   ```
5. View the output JSON files inside the local dataset directory: `storage/datasets/default/`
