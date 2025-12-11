"""
Alternative PDF filling using pdfrw library
This is more reliable for form filling than PyMuPDF
"""

import sys
try:
    from pdfrw import PdfReader, PdfWriter, PdfDict, PdfName
    print("[OK] pdfrw is installed")
except ImportError:
    print("[ERROR] pdfrw not installed. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfrw"])
    from pdfrw import PdfReader, PdfWriter, PdfDict, PdfName
    print("[OK] pdfrw installed successfully")

import json
from pathlib import Path

def fill_pdf_with_pdfrw(pdf_path, enriched_json_path, output_pdf_path, selected_fields=None):
    """Fill PDF using pdfrw library"""
    
    # Load enriched data
    with open(enriched_json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Collect fields to fill
    fields_to_fill = {}
    if 'pages' in data:
        for page_data in data['pages']:
            if 'fields' in page_data:
                for field in page_data['fields']:
                    field_key = field.get('key') or field.get('child')
                    if 'extracted_value' in field and field['extracted_value']:
                        fields_to_fill[field_key] = field['extracted_value']
    
    print(f"\n[INFO] Fields to fill: {len(fields_to_fill)}")
    for k, v in list(fields_to_fill.items())[:5]:
        print(f"  - {k} = {v}")
    
    # Read PDF
    template_pdf = PdfReader(pdf_path)
    
    # Fill form fields
    filled_count = 0
    for page in template_pdf.pages:
        annotations = page[PdfName.Annots]
        if annotations is None:
            continue
            
        for annotation in annotations:
            if annotation[PdfName.Subtype] == PdfName.Widget:
                if annotation[PdfName.T]:
                    field_name = annotation[PdfName.T][1:-1]  # Remove parentheses
                    
                    # Filter by selected fields if provided
                    if selected_fields and field_name not in selected_fields:
                        continue
                    
                    if field_name in fields_to_fill:
                        value = str(fields_to_fill[field_name])
                        annotation.update(PdfDict(V=f'({value})'))
                        annotation.update(PdfDict(AP=''))  # Clear appearance to force regeneration
                        filled_count += 1
                        print(f"  [FILLED] {field_name} = {value}")
    
    # Write output
    PdfWriter().write(output_pdf_path, template_pdf)
    print(f"\n[SUCCESS] Filled {filled_count} fields")
    print(f"[OUTPUT] {output_pdf_path}")
    
    return filled_count

if __name__ == "__main__":
    # Test with latest files
    import os
    
    # Find latest enriched JSON
    output_dir = Path('output')
    enriched_files = list(output_dir.glob('run_*/*_enriched.json'))
    if not enriched_files:
        print("No enriched JSON files found")
        sys.exit(1)
    
    latest_enriched = max(enriched_files, key=os.path.getmtime)
    print(f"Using: {latest_enriched}")
    
    # Get corresponding PDF
    pdf_name = latest_enriched.stem.replace('_fields_enriched', '')
    pdf_path = Path('uploads') / f"{pdf_name}.pdf"
    
    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}")
        sys.exit(1)
    
    output_pdf = "test_pdfrw_filled.pdf"
    
    fill_pdf_with_pdfrw(str(pdf_path), str(latest_enriched), output_pdf)
