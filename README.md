# Translate My Letter 📄

A simple AI tool that translates official letters from English to French or Arabic, and explains what you need to do.

## Features
- Upload a letter as a PDF or photo
- Translate into French or Arabic
- Get a simple explanation of what the letter means
- Clear action steps and deadlines

## How to Run
1. Clone this repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Add your API key to `.env`
4. Run: `streamlit run app.py`

## Tech Stack
- Streamlit (Web UI)
- DeepSeek API (Translation)
- Tesseract OCR (Image text extraction)
- pdfplumber (PDF text extraction)
