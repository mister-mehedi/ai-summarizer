from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware # <--- IMPORT THIS
from app.services import extract_text_from_pdf, generate_summary
from fastapi.staticfiles import StaticFiles # Import this

# app = FastAPI(title="AI Document Summarizer")
app = FastAPI()

# <--- ADD THIS BLOCK --->
# Allow the frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact domain (e.g., ["http://localhost:3000"])
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# <--- END BLOCK --->

# Mount the current directory to serve index.html
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
def health_check():
    return {"status": "active", "service": "AI Summarizer"}

@app.post("/summarize")
async def summarize_document(file: UploadFile = File(...)):
    # 1. Validation: specific extension check
    if file.filename.split(".")[-1].lower() != "pdf":
        raise HTTPException(status_code=400, detail="Only .pdf files are supported")

    try:
        # 2. Read file (Async IO)
        contents = await file.read()

        # 3. Process: Extract Text (CPU bound, but fast for small files)
        text_content = extract_text_from_pdf(contents)

        if not text_content:
             raise HTTPException(status_code=400, detail="Could not extract text from PDF.")

        # 4. Process: AI Summary (Network bound - Long running)
        summary = await generate_summary(text_content)

        return {
            "filename": file.filename,
            "summary": summary
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))