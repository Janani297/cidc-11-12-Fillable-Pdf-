import requests
import json
import time
import os

BASE_URL = 'http://localhost:5000/api'
PDF_PATH = r'e:\JANANI\ConcertIDC\cidc-9(clone)\documind\PDF-FILL\cidc-8\Patient_Intake_form-Fillable.pdf'

def run_debug_flow():
    # 1. Upload
    print(f"Uploading {PDF_PATH}...")
    with open(PDF_PATH, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{BASE_URL}/upload", files=files)
    
    if response.status_code != 200:
        print(f"Upload failed: {response.text}")
        return
    
    upload_data = response.json()
    file_id = upload_data['file_id']
    print(f"File uploaded. ID: {file_id}")
    
    # 2. Extract
    print("Extracting fields...")
    response = requests.post(f"{BASE_URL}/extract-fields", json={'file_id': file_id})
    extract_data = response.json()
    fields = extract_data['fields']
    print(f"Extracted {len(fields)} fields.")
    
    # Select first few fields
    selected_fields = [f['id'] for f in fields[:5]]
    # Ensure a known field is selected if possible (e.g. searching for 'name' or 'gender')
    for f in fields:
        name_lower = f['name'].lower()
        if 'name' in name_lower or 'gender' in name_lower:
            selected_fields.append(f['id'])
    
    # Deduplicate
    selected_fields = list(set(selected_fields))
    print(f"Selected fields: {selected_fields}")
    
    # 3. Map and Fill
    print("Mapping and filling...")
    payload = {
        'file_id': file_id,
        'person_name': 'Sumathi',
        'selected_field_ids': selected_fields
    }
    
    response = requests.post(f"{BASE_URL}/map-and-fill", json=payload)
    print(f"Map response: {response.text}")
    task_data = response.json()
    task_id = task_data.get('task_id')
    
    if not task_id:
        print("No task ID returned")
        return
        
    print(f"Task started: {task_id}. Waiting for logs on server...")
    time.sleep(5)

if __name__ == "__main__":
    run_debug_flow()
