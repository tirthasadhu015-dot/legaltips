# NyayaAI Legal Assistant

A lightweight web application for Indian legal information workflows using:

- `Python` with `Flask` for the backend
- `HTML`, `CSS`, and `JavaScript` for the frontend
- Optional `OpenAI` integration for richer legal and document responses
- Optional OCR support for scanned PDFs

## Features

- Search a starter legal dataset by article, section, code, or keywords
- Ask an AI-style legal assistant about a scenario
- Upload a PDF and generate a plain-language summary
- Upload a scanned or text PDF and identify the likely legal document type

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`

For PDF upload and analysis, open the app from the Flask server URL above. If you open the HTML through Live Server or as a static file, `/api/analyze` will not exist and uploads will fail.

## Rebuild the legal dataset

The repository now includes an importer for a larger search index:

```powershell
python scripts\build_legal_dataset.py
```

Current sources used by the importer:

- IPC section index from India Code
- Constitution article index from Constitution of India

## Optional environment variables

```powershell
$env:OPENAI_API_KEY="your_key_here"
$env:OPENAI_MODEL="gpt-4.1-mini"
$env:GEMINI_API_KEY="your_gemini_key_here"
$env:GEMINI_MODEL="gemini-2.5-flash"
$env:TESSERACT_CMD="C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Notes

- `data/laws.json` currently contains a starter dataset. For production, replace it with a verified and regularly updated legal database.
- The generated search dataset is useful for lookup and navigation, but you should still verify current authoritative text before relying on it in a legal setting.
- Text PDFs work with `pypdf`.
- PDF uploads are limited to 16 MB.
- If `GEMINI_API_KEY` is set, document analysis will try Gemini PDF understanding first, which is especially helpful for scanned or visually complex legal documents.
- Scanned PDFs now try this order: local text extraction, local OCR, then OpenAI vision OCR if `OPENAI_API_KEY` is set.
- For best local scanned-PDF support on Windows, install Tesseract OCR and set `TESSERACT_CMD` if needed.
- `PyMuPDF` is included so most scanned PDFs can be rendered without needing Poppler.
- This app is for legal information support and should not be treated as formal legal advice.
