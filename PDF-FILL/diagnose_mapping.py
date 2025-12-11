"""
Diagnostic Script: Check PDF Field Mapping
This script helps diagnose why PDF fields are not being filled with data
"""

import sys
import json
from pathlib import Path


def diagnose_mapping_issue(json_path: str, enriched_json_path: str = None):
    """
    Diagnose field mapping issues by analyzing the JSON files.
    
    Args:
        json_path: Path to extracted PDF fields JSON
        enriched_json_path: Optional path to enriched JSON
    """
    print(f"\n{'='*70}")
    print("PDF FIELD MAPPING DIAGNOSTIC")
    print(f"{'='*70}\n")
    
    # Load original JSON
    print(f"[1] Loading extracted PDF fields from: {json_path}")
    with open(json_path, 'r', encoding='utf-8') as f:
        original_data = json.load(f)
    
    # Analyze fields
    print(f"\n[2] Analyzing PDF fields...")
    all_fields = []
    for page in original_data.get('pages', []):
        for field in page.get('fields', []):
            field_info = {
                'key': field.get('key'),
                'child': field.get('child'),
                'field_label': field.get('field_label'),
                'type': field.get('type'),
                'page': page.get('page_number')
            }
            all_fields.append(field_info)
    
    print(f"\n  Total fields found: {len(all_fields)}")
    print(f"\n  Field details:")
    for i, field in enumerate(all_fields[:20], 1):  # Show first 20
        print(f"    {i}. Key: '{field['key']}', Child: '{field['child']}', Label: '{field['field_label']}', Type: {field['type']}")
    
    if len(all_fields) > 20:
        print(f"    ... and {len(all_fields) - 20} more fields")
    
    # Load enriched JSON if provided
    if enriched_json_path and Path(enriched_json_path).exists():
        print(f"\n[3] Loading enriched JSON from: {enriched_json_path}")
        with open(enriched_json_path, 'r', encoding='utf-8') as f:
            enriched_data = json.load(f)
        
        # Check which fields have extracted values
        fields_with_data = []
        fields_without_data = []
        
        for page in enriched_data.get('pages', []):
            for field in page.get('fields', []):
                field_key = field.get('key') or field.get('child')
                if 'extracted_value' in field and field['extracted_value']:
                    fields_with_data.append({
                        'key': field_key,
                        'value': field['extracted_value'],
                        'source': field.get('data_source', 'unknown')
                    })
                else:
                    fields_without_data.append(field_key)
        
        print(f"\n  Fields WITH extracted values: {len(fields_with_data)}")
        for field in fields_with_data:
            print(f"    OK {field['key']} = '{field['value']}' (source: {field['source']})")
        
        print(f"\n  Fields WITHOUT extracted values: {len(fields_without_data)}")
        for field_key in fields_without_data[:10]:
            print(f"    NO {field_key}")
        
        if len(fields_without_data) > 10:
            print(f"    ... and {len(fields_without_data) - 10} more")
        
        # Check enrichment metadata
        metadata = enriched_data.get('enrichment_metadata', {})
        print(f"\n  Enrichment metadata:")
        print(f"    - Person data found: {metadata.get('person_data_found', False)}")
        print(f"    - Fields enriched: {metadata.get('fields_enriched', 0)}")
        print(f"    - Timestamp: {metadata.get('timestamp', 'N/A')}")
    else:
        print(f"\n[3] No enriched JSON provided or file not found")
    
    # Provide recommendations
    print(f"\n{'='*70}")
    print("RECOMMENDATIONS")
    print(f"{'='*70}\n")
    
    if enriched_json_path and Path(enriched_json_path).exists():
        if len(fields_with_data) == 0:
            print("  WARNING: NO FIELDS HAVE DATA!")
            print("  Possible causes:")
            print("    1. Person data was not retrieved from Neo4j")
            print("    2. Field name mapping failed (PDF field names don't match person data keys)")
            print("    3. Mock mode is not working correctly")
            print("\n  Solutions:")
            print("    - Check if mock_mode=True is set")
            print("    - Verify person name matches mock data (e.g., 'Sumathi' or 'Janani')")
            print("    - Check the auto_map_field function in pipeline_utils.py")
        elif len(fields_with_data) < len(all_fields) / 2:
            print("  WARNING: ONLY SOME FIELDS HAVE DATA")
            print("  This suggests partial mapping success.")
            print("  Review the field names above to improve mapping logic.")
        else:
            print("  OK: Most fields have data - mapping seems to be working!")
    else:
        print("  INFO: Provide enriched JSON path to see detailed mapping analysis")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python diagnose_mapping.py <extracted_json_path> [enriched_json_path]")
        print("\nExample:")
        print("  python diagnose_mapping.py output/run_*/template_fields.json output/run_*/template_fields_enriched.json")
        sys.exit(1)
    
    json_path = sys.argv[1]
    enriched_json_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not Path(json_path).exists():
        print(f"Error: File not found: {json_path}")
        sys.exit(1)
    
    diagnose_mapping_issue(json_path, enriched_json_path)
