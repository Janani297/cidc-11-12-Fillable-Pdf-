# DocuMind - Intelligent Document Management System

AI-powered PDF form filling system that extracts form fields, maps data from Neo4j database, and generates filled PDFs.

## Features

- 🔍 **Automatic PDF Field Extraction** - Extracts all form fields from PDF documents
- 🗺️ **Intelligent Data Mapping** - Maps person data from Neo4j to PDF fields using fuzzy matching
- 📝 **Form Filling** - Fills PDF forms with extracted data using reliable pdfrw library
- 🎨 **Modern UI** - Beautiful React-based interface with real-time progress tracking
- 🔄 **WebSocket Support** - Real-time updates during processing
- 📊 **Field Visualization** - Visual representation of extracted PDF fields

## Quick Start

### Prerequisites

- Python 3.11+
- Neo4j Database (optional - works with mock data)
- Modern web browser

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/ConcertIDC/documind.git
   cd documind/PDF-FILL
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the backend server**
   ```bash
   python backend_app.py
   ```
   Server will start on http://localhost:5000

4. **Open the UI**
   - Open `UI/documind-ui.html` in your web browser
   - Or navigate to http://localhost:5000 (if serving static files)

## Usage

### Step-by-Step Guide

1. **Upload PDF**
   - Click the upload area or drag & drop a PDF file
   - Supported: Fillable PDF forms

2. **Extract Fields**
   - Click "Extract Fields" button
   - System will analyze the PDF and extract all form fields
   - You'll see a list of all detected fields (e.g., Name, DOB, Address, etc.)

3. **Select Fields**
   - Choose which fields you want to fill
   - Use "Select All" to select all fields
   - Or manually select specific fields

4. **Choose Person**
   - Type a person's name in the search box
   - Select from the list (e.g., "Sumathi Selvan", "Janani R")
   - System supports mock data for testing

5. **Map & Fill PDF**
   - Click "Map & Fill PDF" button
   - Wait for processing to complete
   - Filled PDF will be displayed in the viewer

6. **Download**
   - Click "Download Filled PDF" to save the filled form
   - Click "Download Report" for a summary of the operation

## Architecture

### Components

```
documind/
├── PDF-FILL/
│   ├── backend_app.py          # Flask + SocketIO backend server
│   ├── integrated_pipeline.py  # Main processing pipeline
│   ├── pipeline_utils.py       # Utility functions
│   ├── cidc/                   # PDF extraction modules
│   └── cidc-8/                 # Domain RAG pipeline
├── UI/
│   └── documind-ui.html        # React-based frontend
└── README.md
```

### Data Flow

1. **Upload** → PDF stored in `uploads/`
2. **Extract** → Fields extracted to JSON in `output/run_*/`
3. **Map** → Person data mapped to fields (enriched JSON)
4. **Fill** → PDF filled using pdfrw library
5. **Download** → Filled PDF served from `output/run_*/`

## Configuration

### Mock Data

The system includes mock data for testing:

- **Sumathi Selvan**: Female, Bangalore, Karnataka
- **Janani R**: Female, Chennai, Tamil Nadu
- **John Doe**: Male, New York, NY
- **Jane Smith**: Female, Los Angeles, CA

### Neo4j Connection

Edit `pipeline_config.yaml` to configure Neo4j:

```yaml
neo4j:
  enabled: true
  uri: "bolt://localhost:7687"
  user: "neo4j"
  password: "your_password"
```

## API Endpoints

### REST API

- `POST /api/upload` - Upload PDF file
- `POST /api/extract-fields` - Extract fields from PDF
- `POST /api/search-persons` - Search for persons in database
- `POST /api/map-and-fill` - Map data and fill PDF
- `GET /api/download/pdf/{task_id}` - Download filled PDF
- `GET /api/download/report/{task_id}` - Download summary report

### WebSocket Events

- `pipeline_progress` - Real-time progress updates
- `pdf_filled` - Notification when PDF is ready

## Troubleshooting

### Only 10 Fields Showing

**Issue**: UI shows only 10 fields instead of all fields
**Solution**: Ensure `output_dir` is initialized in backend. This is fixed in the latest version.

### Empty PDF Downloads

**Issue**: Downloaded PDF has no visible values
**Solution**: The system now uses `pdfrw` library which properly saves form values. Ensure `pdfrw` is installed:
```bash
pip install pdfrw
```

### Wrong Data in PDF

**Issue**: Person data doesn't match selected person
**Solution**: Verify the person name contains the expected substring (e.g., "Sumathi" for Sumathi Selvan)

## Development

### Running Tests

```bash
# Test PDF extraction
python test_extraction.py

# Test PDF filling
python fill_with_pdfrw.py

# Diagnose mapping issues
python diagnose_mapping.py <json_file> <enriched_json_file>
```

### Debug Mode

Start server in debug mode:
```bash
python backend_app.py
```

Check server logs in the console for detailed error messages.

## Recent Fixes

### Version 1.1 (December 2024)

✅ **Fixed**: Extraction now returns all fields (was limited to 10)
✅ **Fixed**: PDF form values now visible in all PDF viewers
✅ **Fixed**: Name matching supports full names like "Sumathi Selvan"
✅ **Added**: Comprehensive error logging and diagnostics
✅ **Added**: Helper scripts for troubleshooting

See [FINAL_FIX_SUMMARY.md](PDF-FILL/FINAL_FIX_SUMMARY.md) for detailed information.

## Contributing

1. Create a new branch: `git checkout -b feature/your-feature`
2. Make your changes
3. Commit: `git commit -m "Add your feature"`
4. Push: `git push origin feature/your-feature`
5. Create a Pull Request

## License

Copyright © 2024 ConcertIDC. All rights reserved.

## Support

For issues and questions:
- Create an issue on GitHub
- Contact: support@concertidc.com

## Acknowledgments

- PyMuPDF for PDF field extraction
- pdfrw for reliable PDF form filling
- React for the beautiful UI
- Flask + SocketIO for real-time backend
