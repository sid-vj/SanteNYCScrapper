import json
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import os

def generate_leads_excel():
    input_path = "storage/validation_dataset.json"
    output_path = "storage/ny_sla_gtm_leads.xlsx"
    
    if not os.path.exists(input_path):
        print(f"Error: Input file {input_path} does not exist. Run validation first.")
        return
        
    with open(input_path) as f:
        candidates = json.load(f)
        
    # Filter for OFF_PREMISE_RETAIL candidates (Option 1)
    retail_candidates = [c for c in candidates if c["classification"] == "OFF_PREMISE_RETAIL"]
    
    # Sort so that dedicated Liquor/Wine Stores and high signal scores appear at the top
    retail_candidates.sort(
        key=lambda x: (
            1 if x["license_class_description"] in ["Liquor Store", "Wine Store"] else 0,
            x["signal_score"]
        ),
        reverse=True
    )
    
    rows = []
    for c in retail_candidates:
        raw = c.get("raw_record") or {}
        
        # Format reasons to a comma-separated list
        reasons_list = c.get("score_reasons", [])
        reasons_str = ", ".join(reasons_list) if reasons_list else ""
        
        row = {
            "License ID": c.get("license_id"),
            "Legal Name": c.get("legal_name"),
            "DBA": c.get("dba"),
            "Address": c.get("address"),
            "City": raw.get("city", ""),
            "County": raw.get("premises_county", ""),
            "ZIP Code": raw.get("zip_code", ""),
            "License Class": c.get("license_class"),
            "License Description": c.get("license_class_description"),
            "Application Status": c.get("status"),
            "GTM Classification": c.get("classification"),
            "New Location Status": c.get("new_location_classification"),
            "New Location Confidence": c.get("new_location_confidence"),
            "New Location Reason": c.get("new_location_reason"),
            "Signal Score": c.get("signal_score"),
            "Score Reasons": reasons_str,
            "Source URL": c.get("source_url"),
            "Retrieved At": raw.get("received_date", "") # Using received date as a proxy/timestamp reference
        }
        rows.append(row)
        
    df = pd.DataFrame(rows)
    
    # Write to Excel using openpyxl for formatting
    writer = pd.ExcelWriter(output_path, engine='openpyxl')
    df.to_excel(writer, index=False, sheet_name='GTM Retail Leads')
    
    workbook = writer.book
    worksheet = writer.sheets['GTM Retail Leads']
    
    # Enable Autofilter for all columns
    worksheet.auto_filter.ref = f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}"
    
    # Define styles
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid") # Dark navy blue
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    
    core_prospect_fill = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid") # Light soft blue
    regular_font = Font(name="Segoe UI", size=10)
    bold_font = Font(name="Segoe UI", size=10, bold=True)
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    # Format Header Row (Row 1)
    for col_idx in range(1, len(df.columns) + 1):
        cell = worksheet.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
        
    worksheet.row_dimensions[1].height = 26
    
    # Format Data Rows
    for row_idx in range(2, len(df) + 2):
        worksheet.row_dimensions[row_idx].height = 20
        
        # Check if this row is a core Liquor/Wine Store prospect
        description_val = worksheet.cell(row=row_idx, column=9).value # Column I is License Description
        is_core_prospect = description_val in ["Liquor Store", "Wine Store"]
        
        for col_idx in range(1, len(df.columns) + 1):
            cell = worksheet.cell(row=row_idx, column=col_idx)
            cell.font = regular_font
            cell.border = thin_border
            
            # Apply light background fill for core prospects to highlight them
            if is_core_prospect:
                cell.fill = core_prospect_fill
                
            # Alignment rules
            if col_idx in [1, 8, 10, 11, 12, 13, 15]: # IDs, classes, status, scores
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
                
            # Bold for Signal Score
            if col_idx == 15:
                cell.font = bold_font
                
    # Auto-adjust column widths
    for col in worksheet.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        
        for cell in col:
            val_str = str(cell.value or '')
            if cell.row == 1:
                val_str += "   " # Extra padding for filter dropdown arrow
            max_len = max(max_len, len(val_str))
            
        # Bound column width between 10 and 50 characters
        worksheet.column_dimensions[col_letter].width = max(10, min(50, max_len + 3))
        
    writer.close()
    print(f"Successfully generated styled Excel leads sheet at {output_path}")

if __name__ == "__main__":
    generate_leads_excel()
