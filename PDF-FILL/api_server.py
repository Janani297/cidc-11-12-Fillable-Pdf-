import os
import shutil
import uvicorn
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from integrated_pipeline import IntegratedPipeline

app = FastAPI(title="DocuMind PDF Filler API")

# Initialize pipeline
# Ensure we are in the correct directory for relative config paths to work
if os.path.exists("pipeline_config.yaml"):
    pipeline = IntegratedPipeline()
else:
    # Use absolute path if needed or warn
    print("Warning: pipeline_config.yaml not found in current directory. Pipeline may fail to init.")
    try:
        pipeline = IntegratedPipeline()
    except Exception as e:
        print(f"Failed to initialize pipeline: {e}")
        pipeline = None

@app.get("/")
def read_root():
    return {"message": "Welcome to DocuMind API. Use POST /fill-pdf to process forms."}

@app.post("/fill-pdf")
async def fill_pdf(
    file: UploadFile = File(...),
    person: str = Form(...),
    mock: bool = Form(False)
):
    if pipeline is None:
        return JSONResponse(content={"error": "Pipeline not initialized"}, status_code=500)

    # Save uploaded file temporarily
    temp_pdf = f"temp_{file.filename}"
    try:
        with open(temp_pdf, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"Processing {temp_pdf} for person: {person} (Mock: {mock})")

        # Run pipeline
        result = pipeline.run(
            pdf_path=temp_pdf,
            person_name=person,
            auto_mode=True,
            mock_mode=mock
        )
        
        if result and 'filled_pdf' in result and result['filled_pdf']:
            return FileResponse(
                result['filled_pdf'], 
                media_type='application/pdf', 
                filename=f"filled_{file.filename}"
            )
        else:
             return JSONResponse(
                 content={
                     "error": "Pipeline failed to generate filled PDF", 
                     "details": str(result)
                 }, 
                 status_code=500
            )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"error": str(e)}, status_code=500)
    finally:
        # Clean up input file
        if os.path.exists(temp_pdf):
            try:
                os.remove(temp_pdf)
            except:
                pass

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
