import google.generativeai as genai
import os
import io
from pypdf import PdfReader
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini
GENAI_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GENAI_KEY)

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Reads bytes from an uploaded PDF and returns plain text.
    """
    try:
        pdf_stream = io.BytesIO(file_bytes)
        reader = PdfReader(pdf_stream)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        raise ValueError(f"Error parsing PDF: {str(e)}")

async def generate_summary(text: str) -> str:
    """
    Sends text to Gemini API asynchronously and returns a summary.
    """
    model = genai.GenerativeModel('gemini-3-flash-preview') # Flash is faster/cheaper
    
    # We use a specific prompt to ensure consistency
    prompt = f"Please provide a concise, professional summary of the following document:\n\n{text}"
    
    # The SDK's generate_content_async is non-blocking
    response = await model.generate_content_async(prompt)
    return response.text