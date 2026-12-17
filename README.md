# ClearEMI – AI Financial Transparency Platform

> **"Every Rupee Explained. No Financial Surprises."**  
> *ClearEMI – Understand Before You Pay.*

**ClearEMI** is a production-oriented, AI-powered consumer finance transparency website designed for the Indian lending ecosystem. It empowers consumers to audit loan sanction letters, credit card statements, and EMI bills, exposes hidden bundled insurance charges, decodes "No-Cost EMI" tax implications, and calculates borrowing costs using deterministic mathematical formulas grounded in official lender schedules and Reserve Bank of India (RBI) regulations.

---

## 🎯 Built Features

As specified, ClearEMI includes **only the four requested modules** without unnecessary third-party marketing, news feeds, or payment gateways:

### 1. Main Navigation & Five-Language Support
- **Single Clean Navigation Bar**:
  - Home
  - Smart EMI Calculator
  - Read Bill & Tell Facts
  - Company Policies & RBI Rules
  - Persistent Language Selector:
    - **English** (`en`)
    - **Kannada** (`kn` - ಕನ್ನಡ)
    - **Hindi** (`hi` - हिन्दी)
    - **Tamil** (`ta` - தமிழ்)
    - **Telugu** (`te` - తెలుగు)
- Centralized translation dictionary translating navigation, inputs, calculation breakdowns, AI explanations, risk classifications, and policy summaries while preserving legal citations and regulatory circular IDs.

---

### 2. Feature One: Smart EMI Auto Calculator
- **User Workflow**:
  - Enter Product Name (e.g. *iPhone 16 Pro*, *Samsung S24*, *Whirlpool Refrigerator*).
  - Enter Product Price.
  - Enter Down Payment (optional).
  - Enter EMI Duration (in Months or Years).
  - Select a Finance Company from a searchable database (*Bajaj Finance, HDFC Bank, ICICI Bank, SBI, Axis Bank, Tata Capital, IDFC FIRST Bank, Home Credit*).
  - Select Product Financing Scheme.
  - Click **Calculate My EMI**.
- **Financial Calculation Engine**:
  - **Reducing-Balance Interest**: Standard monthly amortization with dynamic principal/interest curve.
  - **Flat Interest**: Computes exact upfront interest across initial principal, exposing the inflated effective APR.
  - **No-Cost EMI (Subvention & Discount)**: Implements RBI Circular `RBI/2013-14/292` by computing the upfront merchant discount matching bank interest, while calculating the mandatory **18% GST** levied on the monthly interest component that merchants rarely disclose!
  - **Zero-Interest Promotional EMI**: True 0% promotional structures with file processing fees and taxes.
  - **Merchant-Subsidised EMI**: Partial subvention rate structures.
- **Results & "AI Explains Your EMI"**:
  - Attractive, color-coded breakdown cards:
    - Product Price
    - Down Payment
    - Financed Principal
    - Monthly EMI
    - Total Interest
    - Processing Fee
    - GST (18%)
    - Other Disclosed Charges
    - Total Customer Payment
    - Additional Amount Over Cash Price
    - Estimated Annual Percentage Rate (APR)
  - Full 12-Month Amortization Schedule table (Month, Opening Balance, EMI, Principal, Interest, Closing Balance).
  - **"AI EXPLAINS YOUR EMI" Section**:
    - Why this EMI amount was calculated.
    - What interest you are paying.
    - Which additional charges apply.
    - Mandatory vs Optional charges under the selected scheme.
    - Whether a promotional offer changes the actual cost.
    - What the user should verify before accepting the offer.
    - Official source links, document dates, last verification date, and calculation assumptions.

---

### 3. Feature Two: Read Bill & Tell Facts
- **Upload Interface**:
  - Large drag-and-drop zone supporting **PDF, JPG, JPEG, and PNG** (including multi-page PDF documents).
  - Includes **1-Click Official Sample Test Cases** for instant verification:
    1. *Bajaj Finserv Consumer EMI Bill*: Detects unsolicited bundled device insurance of ₹2,499.
    2. *HDFC Bank No-Cost EasyEMI Statement*: Exposes hidden 18% GST on monthly interest and convenience fee.
    3. *Home Credit POS Contract*: Highlights flat interest rate resulting in ~22.5% effective APR.
- **AI Document Reading Engine**:
  - Multi-page PDF text extraction and table analysis using `pypdf`.
  - PII masking and prompt injection sanitization.
  - Page clarity verification (alerts user if specific pages need a clearer re-upload).
  - Identifies lender and cross-verifies charges against official fee schedules and RBI directives.
- **5-Section Analysis Report**:
  - **A. ACTUAL BILL SUMMARY**: Product price, down payment, financed amount, tenure, monthly EMI, interest, total payable.
  - **B. CHARGE-BY-CHARGE ANALYSIS**: Charge name, amount, reason added, agreement disclosure, official policy match, policy reference, status badge.
  - **C. EXTRA CHARGES**: Highlights unexpected fees, bundled insurance, math variances, and excessive processing fees with factual evidence.
  - **D. FRAUD AND REGULATORY RISK CHECK**: Classifies findings into:
    - `Verified` (Green)
    - `Needs attention` (Amber)
    - `Potentially unauthorized` (Red)
    - `Cannot verify` (Gray)
    - Backed by explicit evidentiary reasoning (never automatically declares fraud).
  - **E. AI FINAL EXPLANATION**: Simple-language summary:
    - What you were expected to pay.
    - What you actually paid.
    - Which charges are extra.
    - Which charges need clarification.
    - What you should ask the company.
    - Official complaint channels (**RBI Integrated Ombudsman Scheme `cms.rbi.org.in`**, NCH 1915).
- **Report Actions**:
  - **Download Official PDF Audit Report**: Generates an audit-grade PDF using Python `reportlab` with tables, status badges, and official regulatory citations.
  - **View Extracted Bill Details**: Raw structured JSON viewer.
  - **View Official Source References**: Links to lender schedules and RBI circulars.

---

### 4. Feature Three: Company Policies & RBI Rules
One dedicated navigation page with two prominent sections:
- **Section A: Finance Company Policies**:
  - Searchable lender database: *Bajaj Finance, HDFC Bank, ICICI Bank, SBI, Axis Bank, Tata Capital, IDFC FIRST Bank, Home Credit*.
  - Comprehensive attributes: Verified lending entity, official website, EMI schemes, interest rate policies, processing fees, GST info, late payment charges, foreclosure rules, prepayment conditions, refund policies, cancellation conditions, key T&Cs, and customer grievance process (Nodal officer details, escalation matrix, portal).
  - Metadata on every policy: Title, explanation, official source URL, document title, publication date, last checked date, verification status.
- **Section B: RBI Rules & Regulations**:
  - Authoritative RBI circulars organized into **10 topics**:
    1. Key Fact Statement (KFS) – Circular `RBI/2023-24/130`
    2. Annual Percentage Rate (APR) – Circular `RBI/2023-24/130`
    3. Loan Transparency – Circular `RBI/2013-14/292`
    4. Digital Lending Guidelines – Circular `RBI/2022-23/111`
    5. Fair Lending Practices: Penal Charges (No Penal Interest) – Circular `RBI/2023-24/53`
    6. Loan Repayment & Recovery Calling Hours (8 AM - 7 PM) – Circular `RBI/2022-23/108`
    7. Prepayment and Foreclosure (0% penalty on floating retail loans) – Circular `RBI/2014-15/60`
    8. Customer Grievance Redressal (RBI Integrated Ombudsman) – Notification `RB-IOS 2021`
    9. Customer Data Privacy (No access to contacts/gallery) – Circular `RBI/2022-23/111`
    10. Floating Rate Resets & EMI Changes – Circular `RBI/2023-24/55`
  - Explicit **Applicability Checks** warning users when a rule applies to NBFCs vs Scheduled Commercial Banks vs Co-operative banks. Direct links to `rbi.org.in` publications.

---

## 🏗️ Technology Architecture

- **Frontend**:
  - React 19 + TypeScript
  - Tailwind CSS (Fintech palette: Dark Navy `#0B192C`, Deep Blue `#1E3E62`, Accent Blue `#2563EB`, Verified Green `#10B981`, Amber `#F59E0B`, Red `#EF4444`)
  - Lucide Icons
  - Vite Bundler
- **Backend**:
  - Python 3.13 + FastAPI
  - Uvicorn ASGI Server
  - SQLAlchemy ORM
  - SQLite (out-of-the-box local development) & PostgreSQL (production database URL support)
- **Document & PDF Processing**:
  - `pypdf` for multi-page document parsing & table extraction
  - `reportlab` for server-side generation of audit PDF reports
  - Sensitive PII masking (16-digit cards, 12-digit Aadhaar, CVVs, passwords)
  - Prompt injection protection against malicious document text
- **AI & Research Engine**:
  - Configurable provider (`gemini`, `openai`, or deterministic offline engine)
  - Official search engine routing to lender schedules & RBI circulars.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+
- Node.js 18+ and npm

### 2. Backend Setup
1. Open a terminal in the project directory:
   ```bash
   cd backend
   ```
2. Install Python dependencies:
   ```bash
   pip install fastapi uvicorn pydantic pydantic-settings sqlalchemy reportlab pypdf pillow requests
   ```
3. Initialize the database and seed verified lender data:
   ```bash
   python seed_data.py
   ```
4. Start the FastAPI backend server:
   ```bash
   uvicorn main:app --host 127.0.0.1 --port 8000 --reload
   ```
   - Backend API: `http://127.0.0.1:8000`
   - Interactive Swagger API Documentation: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup
1. In another terminal, navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. Install frontend packages:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   - Open your browser at `http://localhost:5173`

---

## 🧪 Automated Test Suite

A complete test suite covering all 16 testing requirements from Section 11 is provided:

```bash
python backend/test_suite.py
```

### Verified Test Cases:
- [x] Database connectivity & verified seed lenders (8 companies)
- [x] All 10 RBI regulatory topics, circular IDs, and applicability warnings
- [x] Mathematical determinism across all 5 EMI methods (Reducing, Flat, No-Cost, Zero-Interest, Merchant Subsidized)
- [x] "AI Explains Your EMI" narrative, mandatory vs optional fee breakdown, and citations
- [x] Multi-page PDF text extraction and unsolicited bundled insurance detection
- [x] ReportLab official PDF report generator produces valid PDF binaries
- [x] Security validations, 16-digit card / 12-digit Aadhaar PII masking, and prompt injection defenses
- [x] Complete translation coverage across all 5 languages (EN, KN, HI, TA, TE)

---

## 🔒 Security & Financial Privacy

- **No Sensitive Credential Storage**: ClearEMI does not request or store passwords, PINs, OTPs, or full bank account details.
- **Client-Side & Server-Side Redaction**: Automatically masks 16-digit card numbers into `XXXX-XXXX-XXXX-1234` and Aadhaar numbers into `XXXXXXXX1234`.
- **Upload Validation**: File extension verification, 15MB size ceiling, and file magic bytes inspection.
- **Anti-Prompt-Injection**: Strips manipulative prompt override patterns embedded in uploaded documents.

---

## 📜 Regulatory Citations

All policies and calculations cite authoritative sources:
- **Goods and Services Tax Act, 2017**: Section 15 on banking and financial ancillary services.
- **RBI Circular RBI/2023-24/130**: Key Fact Statement (KFS) Harmonisation & APR Disclosure.
- **RBI Circular RBI/2013-14/292**: Guidelines on Credit Card Operations & 0% EMI Schemes.
- **RBI Circular RBI/2023-24/53**: Fair Lending Practices – Penal Charges in Loan Accounts.
- **RBI Circular RBI/2014-15/60**: Levy of Foreclosure Charges / Prepayment Penalties on Floating Rate Loans.
- **RBI Integrated Ombudsman Scheme (RB-IOS, 2021)**: Customer Dispute Adjudication.
