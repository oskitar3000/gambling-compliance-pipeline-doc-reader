# Gambling Compliance Pipeline Doc Reader

An AI-powered tool that extracts structured data from gambling industry compliance documents using OCR and the Claude API.

Upload a PDF or image, select the document type, and the pipeline returns clean, structured JSON — ready to review in the browser or export to JSON / Excel.

## Preview

### Home Page
![Home Page](assets/Home%20Page.png)

### KYC Document Example
![KYC Document Example](assets/KYC%20Doc%20Example.png)

### Analysing Document
![Analysing Document](assets/Analizing%20Doc.png)

### Data Extracted
![Data Extracted](assets/Data%20Extracted.png)

### Excel Downloaded
![Excel Downloaded](assets/Excel%20Downloaded.png)
## Document Types Supported

| Type | Key Extracted Fields |
|------|---------------------|
| **KYC** (Know Your Customer) | Name, DOB, nationality, document number, address, expiry |
| **Source of Funds** | Name, income type, amount, employer, bank |
| **Risk Assessment Report** | Player ID, risk level, flags, recommended action |
| **Affiliate Contract** | Parties, start date, value, commission rate, key clauses |
| **Suspicious Activity Report (SAR)** | Subject, date, activity type, amount, description |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| AI extraction | [Claude API](https://www.anthropic.com) (`claude-sonnet-4-20250514`) with prompt caching |
| PDF parsing | [PyMuPDF](https://pymupdf.readthedocs.io/) |
| Image OCR | [Tesseract](https://github.com/tesseract-ocr/tesseract) via `pytesseract` |
| Backend API | [FastAPI](https://fastapi.tiangolo.com/) + Uvicorn |
| Frontend | [React](https://react.dev/) + [Vite](https://vitejs.dev/) |
| Excel export | [openpyxl](https://openpyxl.readthedocs.io/) |

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- [Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Installation.html) installed on your system
  - macOS: `brew install tesseract`
  - Ubuntu: `sudo apt install tesseract-ocr`
  - Windows: Download the installer from the Tesseract GitHub releases page

### 1. Clone and configure

```bash
git clone <repo-url>
cd gambling-data-pipeline

cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Start the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
# API running at http://localhost:8000
```

### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
# UI running at http://localhost:5173
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## Sample Documents

The `sample_docs/` directory contains three fictional documents for testing:

- `kyc_sample.txt` — KYC verification form
- `risk_report_sample.txt` — Player risk assessment
- `source_of_funds_sample.txt` — Source of funds declaration

These contain entirely fictional names, dates, and identifiers. They are clearly marked **FICTIONAL DATA FOR TESTING**.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/extract` | Upload a file (`multipart/form-data`) with `file` and `doc_type` fields. Returns extracted JSON. |
| `POST` | `/api/export/excel` | Accept `{ data, doc_type }` JSON body. Returns an `.xlsx` file download. |
| `GET`  | `/health` | Health check. |

Interactive API docs are available at [http://localhost:8000/docs](http://localhost:8000/docs) when the backend is running.

---

## How It Works

1. **Upload** — The frontend sends the file to `/api/extract` along with the selected document type.
2. **Extract** — The backend reads the file with PyMuPDF (PDFs) or Tesseract OCR (images) to produce plain text.
3. **Analyse** — The text is sent to Claude with a structured prompt describing the expected fields. The system prompt is cached using the Anthropic prompt caching feature, keeping repeat-request costs low.
4. **Return** — Claude returns a JSON object with the extracted fields, which is validated and sent back to the browser.
5. **Export** — The user can download the data as JSON (client-side) or Excel (server-side via openpyxl).

---

## Production Considerations

> In a production deployment this pipeline should run within the organisation's **private cloud or on-premise infrastructure** so that sensitive compliance documents — which may contain personal data subject to GDPR, AML regulations, and gambling-licence conditions — never leave the organisation's security boundary.
>
> Additional hardening steps for production use:
> - Authenticate all API requests (e.g. API keys or SSO)
> - Enforce file-size and file-type limits at the load-balancer level
> - Log all extraction requests for audit purposes (without storing the documents themselves)
> - Encrypt data in transit (TLS) and at rest
> - Run regular penetration tests and dependency audits
> - Obtain a Data Processing Agreement (DPA) with your AI provider if processing real personal data
