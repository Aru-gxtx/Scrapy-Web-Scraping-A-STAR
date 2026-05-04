import json
import openpyxl
from openpyxl.utils import get_column_letter
from pathlib import Path
from typing import Dict, List, Tuple

def load_json_data(json_path: str) -> List[Dict]:
    """Load data from a JSON file"""
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_base_products(xlsx_path: str) -> Dict[str, int]:
    """
    Read the base Excel file and extract product identifiers with their row numbers.
    Uses 'Mfr Catalog No.' column (column B, index 1).
    Returns a dict mapping product code to row number.
    """
    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb.active
    
    products = {}
    # Assuming first row is headers, start from row 2
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
        # Column B (index 1) contains 'Mfr Catalog No.'
        if len(row) > 1 and row[1].value:
            product_code = str(row[1].value).strip()
            if product_code:
                # Store the code with its row index (row_idx is already 1-indexed from row 2)
                products[product_code] = row_idx
    
    wb.close()
    return products

def get_product_identifier(product: Dict) -> str:
    """Extract the product identifier from a product dict"""
    # For siahuat products: use 'code' field
    if 'code' in product and product['code']:
        return str(product['code']).strip()
    # For starreda products: use 'product_id' field
    elif 'product_id' in product:
        return str(product['product_id']).strip()
    return None

def create_or_get_sheet(wb: openpyxl.Workbook, sheet_name: str) -> openpyxl.worksheet.worksheet.Worksheet:
    """Create a new sheet if it doesn't exist, otherwise return existing sheet"""
    if sheet_name in wb.sheetnames:
        return wb[sheet_name]
    else:
        return wb.create_sheet(sheet_name)

def populate_excel(base_xlsx_path: str, siahuat_json_path: str, starreda_json_path: str) -> None:
    """
    Populate the Excel file with data from JSON files, creating separate sheets
    for image_links, overview, and specs.
    """
    
    # Load base products from Excel
    base_products = get_base_products(base_xlsx_path)
    print(f"Found {len(base_products)} products in base Excel file")
    
    # Load JSON data
    siahuat_data = load_json_data(siahuat_json_path)
    starreda_data = load_json_data(starreda_json_path)
    print(f"Loaded {len(siahuat_data)} products from siahuat.json")
    print(f"Loaded {len(starreda_data)} products from starreda.json")
    
    # Combine all product data with source identifier
    all_products = {}
    
    for product in siahuat_data:
        product_id = get_product_identifier(product)
        if product_id:
            all_products[product_id] = {**product, 'source': 'siahuat'}
    
    for product in starreda_data:
        product_id = get_product_identifier(product)
        if product_id:
            all_products[product_id] = {**product, 'source': 'starreda'}
    
    print(f"Combined {len(all_products)} unique products from both sources")
    
    # Open workbook for writing
    wb = openpyxl.load_workbook(base_xlsx_path)
    
    # Get or create sheets for each data category
    image_links_sheet = create_or_get_sheet(wb, 'Image Links')
    overview_sheet = create_or_get_sheet(wb, 'Overview')
    specs_sheet = create_or_get_sheet(wb, 'Specs')
    
    # Initialize sheets with headers
    image_links_sheet['A1'] = 'Product Code'
    image_links_sheet['B1'] = 'Image Links'
    
    overview_sheet['A1'] = 'Product Code'
    overview_sheet['B1'] = 'Overview'
    
    specs_sheet['A1'] = 'Product Code'
    specs_sheet['B1'] = 'Specifications'
    
    # Counters for tracking populated data
    matched_count = 0
    populated_image_count = 0
    populated_overview_count = 0
    populated_specs_count = 0
    
    # Populate data for products found in base Excel
    for product_code, base_row_idx in sorted(base_products.items()):
        if product_code in all_products:
            matched_count += 1
            product = all_products[product_code]
            sheet_row = matched_count + 1  # +1 for header row
            
            # Add to appropriate sheets
            # Image Links
            if 'image_links' in product and product['image_links']:
                image_links_str = '\n'.join(product['image_links'])
                image_links_sheet[f'A{sheet_row}'] = product_code
                image_links_sheet[f'B{sheet_row}'] = image_links_str
                populated_image_count += 1
            elif 'image_url' in product and product['image_url']:
                image_links_sheet[f'A{sheet_row}'] = product_code
                image_links_sheet[f'B{sheet_row}'] = product['image_url']
                populated_image_count += 1
            else:
                # Add row even if no image data
                image_links_sheet[f'A{sheet_row}'] = product_code
            
            # Overview
            if 'overview' in product and product['overview']:
                overview_sheet[f'A{sheet_row}'] = product_code
                overview_sheet[f'B{sheet_row}'] = product['overview']
                populated_overview_count += 1
            else:
                overview_sheet[f'A{sheet_row}'] = product_code
            
            # Specs
            if 'specs' in product and product['specs']:
                specs_dict = product['specs']
                if isinstance(specs_dict, dict) and specs_dict:
                    specs_str = '\n'.join([f"{k}: {v}" for k, v in specs_dict.items()])
                    specs_sheet[f'A{sheet_row}'] = product_code
                    specs_sheet[f'B{sheet_row}'] = specs_str
                    populated_specs_count += 1
                else:
                    specs_sheet[f'A{sheet_row}'] = product_code
            else:
                specs_sheet[f'A{sheet_row}'] = product_code
    
    # Adjust column widths for readability
    for sheet in [image_links_sheet, overview_sheet, specs_sheet]:
        sheet.column_dimensions['A'].width = 20
        sheet.column_dimensions['B'].width = 80
    
    # Save workbook
    wb.save(base_xlsx_path)
    wb.close()
    
    # Print summary
    print("\n" + "="*60)
    print("Population Summary:")
    print("="*60)
    print(f"Matched products: {matched_count}/{len(base_products)}")
    print(f"Populated Image Links: {populated_image_count}")
    print(f"Populated Overview: {populated_overview_count}")
    print(f"Populated Specs: {populated_specs_count}")
    print("="*60)
    print(f"Excel file updated: {base_xlsx_path}")

if __name__ == "__main__":
    # Define paths
    base_dir = Path(__file__).parent
    base_xlsx = base_dir / "sources" / "A-STAR.xlsx"
    siahuat_json = base_dir / "astar" / "siahuat.json"
    starreda_json = base_dir / "astar" / "starreda.json"
    
    # Verify files exist
    if not base_xlsx.exists():
        print(f"Error: Base Excel file not found: {base_xlsx}")
        exit(1)
    
    if not siahuat_json.exists():
        print(f"Error: Siahuat JSON file not found: {siahuat_json}")
        exit(1)
    
    if not starreda_json.exists():
        print(f"Error: Star Reda JSON file not found: {starreda_json}")
        exit(1)
    
    # Populate the Excel file
    populate_excel(str(base_xlsx), str(siahuat_json), str(starreda_json))
