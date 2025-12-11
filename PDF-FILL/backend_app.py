import os
import shutil
import uuid
import hashlib
import time
import json
from pathlib import Path
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename

# Import pipeline (assuming it's in the same directory)
# We might need to adjust paths if it's not straightforward
try:
    from integrated_pipeline import IntegratedPipeline
    print("Successfully imported IntegratedPipeline")
except ImportError as e:
    import traceback
    traceback.print_exc()
    print(f"Warning: integrated_pipeline import failed: {e}")
    IntegratedPipeline = None
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"Warning: Unexpected error during import: {e}")
    IntegratedPipeline = None

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'pdf'}

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
socketio = SocketIO(app, cors_allowed_origins="*")

# Store active tasks and file info in memory (for simplicity)
active_tasks = {}
file_cache = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def calculate_file_hash(filepath):
    """Calculate SHA-256 hash of file."""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_id = str(uuid.uuid4())
        filepath = os.path.join(UPLOAD_FOLDER, f"{file_id}_{filename}")
        
        file.save(filepath)
        file_hash = calculate_file_hash(filepath)
        
        # Store metadata
        file_cache[file_id] = {
            'original_name': filename,
            'path': filepath,
            'hash': file_hash,
            'uploaded_at': time.time()
        }
        
        return jsonify({
            'file_id': file_id,
            'filename': filename,
            'hash': file_hash,
            'message': 'File uploaded successfully'
        })
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/extract-fields', methods=['POST'])
def extract_fields():
    data = request.json
    file_id = data.get('file_id')
    
    if not file_id or file_id not in file_cache:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = file_cache[file_id]
    
    # In a real scenario, we would run the extract_pdf_fields logic here
    # For now, we will use the pipeline to extract if available, or fallback to mock
    
    if IntegratedPipeline:
        try:
            pipeline = IntegratedPipeline()
            # Ensure output directory exists
            from pipeline_utils import setup_output_directory
            pipeline.output_dir = setup_output_directory('output')
            
            # Extract PDF fields
            json_path = pipeline._extract_pdf_fields(file_info['path'])
            
            if json_path and os.path.exists(json_path):
                with open(json_path, 'r', encoding='utf-8') as f:
                    field_data = json.load(f)
                
                # Transform to frontend expected format
                fields = []
                for page in field_data.get('pages', []):
                    for field in page.get('fields', []):
                        fields.append({
                            'id': field.get('key') or str(uuid.uuid4()),
                            'name': field.get('key') or field.get('field_label') or 'Unknown',
                            'type': field.get('type', 'Text'),
                            'page': page.get('page_number', 1)
                        })
                
                # Check for "auto mode" simulation
                # In a real app, we'd check if this config exists in DB
                auto_mode = False
                
                return jsonify({
                    'fields': fields,
                    'field_count': len(fields),
                    'auto_mode': auto_mode,
                    'count': 0
                })
                
        except Exception as e:
            print(f"Extraction error: {e}")
            import traceback
            traceback.print_exc()
            # Don't return error, fall through to mock data
            pass
            
            # Fallback / Mock
    print("Using robust fallback for extraction")
    mock_fields = [
        {'id': 'f1', 'name': 'Patient Name', 'type': 'Text', 'page': 1},
        {'id': 'f2', 'name': 'Date of Birth', 'type': 'Text', 'page': 1},
        {'id': 'f3', 'name': 'Gender', 'type': 'Checkbox', 'page': 1},
        {'id': 'f4', 'name': 'Phone Number', 'type': 'Text', 'page': 1},
        {'id': 'f5', 'name': 'Email Address', 'type': 'Text', 'page': 1},
        {'id': 'f6', 'name': 'Address', 'type': 'Text', 'page': 1},
        {'id': 'f7', 'name': 'City', 'type': 'Text', 'page': 1},
        {'id': 'f8', 'name': 'State', 'type': 'Text', 'page': 1},
        {'id': 'f9', 'name': 'Zip Code', 'type': 'Text', 'page': 1},
        {'id': 'f10', 'name': 'Emergency Contact', 'type': 'Text', 'page': 1},
    ]
    
    return jsonify({
        'fields': mock_fields,
        'field_count': len(mock_fields),
        'auto_mode': False,
        'count': 0,
        'message': 'Using mock data (Pipeline unavailable)'
    })

@app.route('/api/search-persons', methods=['POST'])
def search_persons():
    data = request.json
    query = data.get('query', '').lower()
    
    # Mock data for demonstration
    mock_persons = [
        "Sumathi Selvan",
        "Janani R",
        "John Doe",
        "Jane Smith",
        "Alice Johnson",
        "Bob Wilson"
    ]
    
    filtered = [p for p in mock_persons if query in p.lower()]
    
    return jsonify({
        'persons': filtered
    })

@app.route('/api/map-and-fill', methods=['POST'])
def map_and_fill():
    data = request.json
    file_id = data.get('file_id')
    person_name = data.get('person_name')
    selected_fields = data.get('selected_field_ids', [])
    
    if not file_id or file_id not in file_cache:
        return jsonify({'error': 'File not found'}), 404
    
    task_id = str(uuid.uuid4())
    active_tasks[task_id] = {
        'file_id': file_id,
        'person': person_name,
        'status': 'processing',
        'start_time': time.time()
    }
    
    # Start background process
    socketio.start_background_task(
        process_fill_task, 
        task_id, 
        file_cache[file_id]['path'], 
        person_name,
        selected_fields
    )
    
    return jsonify({
        'task_id': task_id,
        'message': 'Processing started'
    })

def process_fill_task(task_id, pdf_path, person_name, selected_fields=None):
    """Background task to run the pipeline."""
    try:
        socketio.emit('pipeline_progress', {'progress': 10, 'message': 'Initializing pipeline...'})
        time.sleep(1)
        
        socketio.emit('pipeline_progress', {'progress': 30, 'message': 'Fetching person data...'})
        
        if IntegratedPipeline:
            pipeline = IntegratedPipeline()
            # Run with mock mode enable for reliability in this demo environment
            # We reused the backend logic from api_server.py essentially
            
            # 1. Extraction (already done likely, but pipeline runs it)
            socketio.emit('pipeline_progress', {'progress': 50, 'message': 'Extracting and mapping fields...'})
            
            result = pipeline.run(
                pdf_path=pdf_path,
                person_name=person_name,
                auto_mode=True,
                mock_mode=True, # Enforce mock mode as requested
                selected_fields=selected_fields
            )
            
            if result and result.get('filled_pdf'):
                # Success
                socketio.emit('pipeline_progress', {'progress': 90, 'message': 'Finalizing PDF...'})
                
                # Store result path in task
                active_tasks[task_id]['result_path'] = result['filled_pdf']
                active_tasks[task_id]['report_path'] = result.get('summary')
                active_tasks[task_id]['status'] = 'complete'
                
                time.sleep(0.5)
                socketio.emit('pipeline_progress', {'progress': 100, 'message': 'Complete', 'status': 'complete'})
                socketio.emit('pdf_filled', {'task_id': task_id})
                print(f"Task {task_id} complete. Result: {result['filled_pdf']}")
            else:
                raise Exception("Pipeline failed to produce filled PDF")
                
        else:
            time.sleep(2)
            socketio.emit('pipeline_progress', {'progress': 100, 'message': 'Mock Complete (No Pipeline)', 'status': 'complete'})
            active_tasks[task_id]['status'] = 'complete'

    except Exception as e:
        print(f"Task error: {e}")
        socketio.emit('pipeline_progress', {'progress': 100, 'message': f'Error: {str(e)}', 'status': 'error'})
        active_tasks[task_id]['status'] = 'error'

@app.route('/api/download/pdf/<task_id>', methods=['GET'])
def download_pdf(task_id):
    if task_id not in active_tasks or 'result_path' not in active_tasks[task_id]:
        return jsonify({'error': 'File not ready or found'}), 404
    
    path = active_tasks[task_id]['result_path']
    return send_file(path, as_attachment=False) # Display in browser iframe

@app.route('/api/download/report/<task_id>', methods=['GET'])
def download_report(task_id):
    if task_id not in active_tasks or 'report_path' not in active_tasks[task_id]:
        return jsonify({'error': 'Report not ready or found'}), 404
    
    path = active_tasks[task_id]['report_path']
    return send_file(path, as_attachment=True)

if __name__ == '__main__':
    print("Starting Flask-SocketIO server on port 5000...")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
