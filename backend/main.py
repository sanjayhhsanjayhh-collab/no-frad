"""
ClearEMI - FastAPI Backend Application
Indian Finance Transparency Platform API.
Provides Smart EMI Calculator, Document Reading & Analysis, Verified Company Policies & RBI Rules,
PDF Report Generation, and Five-Language Support.
"""

import os
import uuid
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from config import settings
from database import engine, get_db, Base
from models import CompanyPolicy, RBIRule, CalculationRecord, BillAnalysisRecord
from seed_data import seed_database
from calculator_engine import calculate_smart_emi
from ai_research_engine import generate_ai_emi_explanation, research_external_company_policy
from document_reader import (
    extract_text_from_pdf,
    extract_text_from_image,
    identify_lender,
    extract_financial_patterns,
    build_comprehensive_analysis
)
from report_generator import generate_bill_analysis_pdf
from security import validate_uploaded_file, sanitize_prompt_input, redact_sensitive_pii
from translations import TRANSLATIONS, get_text

# Initialize Database Schema & Seed Data
Base.metadata.create_all(bind=engine)
seed_database()

app = FastAPI(
    title="ClearEMI API",
    description="Indian Financial Transparency & EMI Audit Platform",
    version=settings.APP_VERSION
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routes_v2 import router as v2_router
app.include_router(v2_router)

@app.middleware("http")
async def no_cache_html_middleware(request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.endswith(".html"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


# -------------------------------------------------------------
# 1. Healthcheck & System Status
# -------------------------------------------------------------
@app.get("/api/health")
def healthcheck(db: Session = Depends(get_db)):
    try:
        company_count = db.query(CompanyPolicy).count()
        rules_count = db.query(RBIRule).count()
        return {
            "status": "online",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "database": "connected",
            "verified_lenders_count": company_count,
            "rbi_rules_count": rules_count
        }
    except Exception as e:
        return {"status": "degraded", "error": str(e)}

# -------------------------------------------------------------
# 2. Translations API (English, Kannada, Hindi, Tamil, Telugu)
# -------------------------------------------------------------
@app.get("/api/translations/{lang}")
def get_translations_by_lang(lang: str = "en"):
    selected_lang = lang.lower()
    if selected_lang not in TRANSLATIONS:
        selected_lang = "en"
    return {
        "lang": selected_lang,
        "strings": TRANSLATIONS[selected_lang]
    }

# -------------------------------------------------------------
# 3. Finance Companies & Policies API (Feature 3A)
# -------------------------------------------------------------
@app.get("/api/companies")
def list_companies(search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(CompanyPolicy)
    if search:
        s = f"%{search.strip().lower()}%"
        query = query.filter(
            (CompanyPolicy.company_name.ilike(s)) |
            (CompanyPolicy.alias_keywords.ilike(s)) |
            (CompanyPolicy.entity_type.ilike(s))
        )
    companies = query.all()
    results = []
    for c in companies:
        results.append({
            "id": c.id,
            "company_name": c.company_name,
            "entity_type": c.entity_type,
            "official_website": c.official_website,
            "customer_care": c.customer_care,
            "grievance_portal": c.grievance_portal,
            "grievance_officer_email": c.grievance_officer_email,
            "supported_schemes": c.get_supported_schemes(),
            "interest_rate_range": c.interest_rate_range,
            "processing_fee_policy": c.processing_fee_policy,
            "processing_fee_flat": c.processing_fee_flat,
            "processing_fee_pct": c.processing_fee_pct,
            "documentation_charges": c.documentation_charges,
            "convenience_fee": c.convenience_fee,
            "gst_treatment": c.gst_treatment,
            "down_payment_policy": c.down_payment_policy,
            "no_cost_emi_conditions": c.no_cost_emi_conditions,
            "foreclosure_policy": c.foreclosure_policy,
            "late_payment_charges": c.late_payment_charges,
            "refund_cancellation_policy": c.refund_cancellation_policy,
            "key_terms": c.get_key_terms(),
            "source_url": c.source_url,
            "source_doc_name": c.source_doc_name,
            "publication_date": c.publication_date,
            "last_checked_date": c.last_checked_date,
            "verification_status": c.verification_status
        })
    return results

@app.get("/api/companies/{company_name}")
def get_company_details(company_name: str, db: Session = Depends(get_db)):
    c = db.query(CompanyPolicy).filter(CompanyPolicy.company_name.ilike(company_name.strip())).first()
    if not c:
        # Search aliases
        c = db.query(CompanyPolicy).filter(CompanyPolicy.alias_keywords.ilike(f"%{company_name.strip()}%")).first()
    
    if not c:
        raise HTTPException(status_code=404, detail="Company not found in verified database.")
        
    return {
        "id": c.id,
        "company_name": c.company_name,
        "entity_type": c.entity_type,
        "official_website": c.official_website,
        "customer_care": c.customer_care,
        "grievance_portal": c.grievance_portal,
        "grievance_officer_email": c.grievance_officer_email,
        "supported_schemes": c.get_supported_schemes(),
        "interest_rate_range": c.interest_rate_range,
        "processing_fee_policy": c.processing_fee_policy,
        "processing_fee_flat": c.processing_fee_flat,
        "processing_fee_pct": c.processing_fee_pct,
        "documentation_charges": c.documentation_charges,
        "convenience_fee": c.convenience_fee,
        "gst_treatment": c.gst_treatment,
        "down_payment_policy": c.down_payment_policy,
        "no_cost_emi_conditions": c.no_cost_emi_conditions,
        "foreclosure_policy": c.foreclosure_policy,
        "late_payment_charges": c.late_payment_charges,
        "refund_cancellation_policy": c.refund_cancellation_policy,
        "key_terms": c.get_key_terms(),
        "source_url": c.source_url,
        "source_doc_name": c.source_doc_name,
        "publication_date": c.publication_date,
        "last_checked_date": c.last_checked_date,
        "verification_status": c.verification_status
    }

# -------------------------------------------------------------
# 4. RBI Rules & Regulations API (Feature 3B)
# -------------------------------------------------------------
@app.get("/api/rbi-rules")
def list_rbi_rules(topic: Optional[str] = None, search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(RBIRule)
    if topic:
        query = query.filter(RBIRule.topic.ilike(f"%{topic.strip()}%"))
    if search:
        s = f"%{search.strip().lower()}%"
        query = query.filter(
            (RBIRule.rule_title.ilike(s)) |
            (RBIRule.simple_explanation.ilike(s)) |
            (RBIRule.circular_id.ilike(s)) |
            (RBIRule.topic.ilike(s))
        )
    rules = query.all()
    results = []
    for r in rules:
        results.append({
            "id": r.id,
            "topic": r.topic,
            "rule_title": r.rule_title,
            "circular_id": r.circular_id,
            "official_url": r.official_url,
            "original_publication_date": r.original_publication_date,
            "latest_amendment_date": r.latest_amendment_date,
            "applicable_institutions": r.applicable_institutions,
            "applicable_loan_categories": r.applicable_loan_categories,
            "simple_explanation": r.simple_explanation,
            "important_conditions": r.get_conditions(),
            "what_it_protects_against": r.what_it_protects_against,
            "applicability_warning": r.applicability_warning
        })
    return results

# -------------------------------------------------------------
# 5. Smart EMI Auto Calculator API (Feature 1)
# -------------------------------------------------------------
@app.post("/api/calculator/calculate")
def calculate_emi(
    product_name: str = Form(...),
    product_price: float = Form(...),
    down_payment: float = Form(0.0),
    tenure: int = Form(...),
    tenure_unit: str = Form("months"),  # "months" or "years"
    company_name: str = Form(...),
    scheme_type: str = Form("reducing_balance"),
    custom_interest_rate: Optional[float] = Form(None),
    language: str = Form("en"),
    db: Session = Depends(get_db)
):
    # 1. Sanitize & convert tenure
    months = tenure * 12 if tenure_unit.lower() == "years" else tenure
    months = max(1, months)
    clean_product = sanitize_prompt_input(product_name)
    clean_company = sanitize_prompt_input(company_name)

    # 2. Look up company policy in database
    comp = db.query(CompanyPolicy).filter(CompanyPolicy.company_name.ilike(clean_company.strip())).first()
    if not comp:
        comp = db.query(CompanyPolicy).filter(CompanyPolicy.alias_keywords.ilike(f"%{clean_company.strip()}%")).first()

    comp_dict = None
    rate = custom_interest_rate
    pf_flat = 0.0
    pf_pct = 0.0
    doc_fee = 0.0
    conv_fee = 0.0

    if comp:
        comp_dict = {
            "source_url": comp.source_url,
            "source_doc_name": comp.source_doc_name,
            "last_checked_date": comp.last_checked_date,
            "company_name": comp.company_name
        }
        schemes = comp.get_supported_schemes()
        matched_scheme = next((s for s in schemes if s.get("type") == scheme_type or s.get("id") == scheme_type), None)
        if matched_scheme:
            if rate is None:
                rate = float(matched_scheme.get("rate", comp.default_reducing_rate))
            pf_flat = float(matched_scheme.get("pf_flat", comp.processing_fee_flat))
            pf_pct = float(matched_scheme.get("pf_pct", comp.processing_fee_pct))
            doc_fee = float(matched_scheme.get("doc_fee", comp.documentation_charges))
        else:
            if rate is None:
                rate = comp.default_flat_rate if scheme_type == "flat" else comp.default_reducing_rate
            pf_flat = comp.processing_fee_flat
            pf_pct = comp.processing_fee_pct
            doc_fee = comp.documentation_charges
            conv_fee = comp.convenience_fee
    else:
        # Fallback rates if lender not yet in database
        if rate is None:
            if scheme_type == "flat":
                rate = 9.0
            elif scheme_type == "no_cost_emi":
                rate = 14.5
            elif scheme_type == "zero_interest_promotional":
                rate = 0.0
            else:
                rate = 14.0

    # 3. Deterministic calculation
    calc_result = calculate_smart_emi(
        product_name=clean_product,
        product_price=product_price,
        down_payment=down_payment,
        tenure_months=months,
        scheme_type=scheme_type,
        interest_rate=rate,
        processing_fee_flat=pf_flat,
        processing_fee_pct=pf_pct,
        documentation_charges=doc_fee,
        convenience_fee=conv_fee,
        company_name=clean_company
    )

    # 4. Generate AI Explains Your EMI
    ai_explanation = generate_ai_emi_explanation(
        calc_result=calc_result,
        company_policy=comp_dict,
        language=language
    )

    # 5. Record calculation in database for audit trail
    record = CalculationRecord(
        product_name=clean_product,
        product_price=product_price,
        down_payment=down_payment,
        financed_principal=calc_result["financed_amount"],
        company_name=clean_company,
        scheme_type=scheme_type,
        duration_months=months,
        interest_rate_pa=calc_result["interest_rate"],
        monthly_emi=calc_result["monthly_emi"],
        total_interest=calc_result["total_interest"],
        processing_fee=calc_result["processing_fee"],
        gst_charges=calc_result["gst_amount"],
        other_charges=calc_result["other_charges"],
        total_repayment=calc_result["total_repayment"],
        total_customer_payment=calc_result["total_customer_payment"],
        additional_amount=calc_result["additional_amount"]
    )
    db.add(record)
    db.commit()

    return {
        "calculation": calc_result,
        "ai_explains_your_emi": ai_explanation,
        "verified_lender": comp.company_name if comp else None,
        "record_id": record.id
    }

# -------------------------------------------------------------
# 6. Read Bill & Tell Facts API (Feature 2)
# -------------------------------------------------------------
@app.post("/api/bill/upload")
async def upload_and_analyze_bill(
    file: UploadFile = File(...),
    language: str = Form("en"),
    db: Session = Depends(get_db)
):
    file_bytes = await file.read()
    filename = file.filename or "uploaded_bill.pdf"

    # Security validation
    valid, err_msg = validate_uploaded_file(filename, file_bytes)
    if not valid:
        raise HTTPException(status_code=400, detail=err_msg)

    # Multi-page PDF text extraction or Image OCR
    if filename.lower().endswith(".pdf"):
        extracted_doc = extract_text_from_pdf(file_bytes)
        raw_text = extracted_doc.get("full_text", "")
        unreadable = extracted_doc.get("unreadable_pages", [])
    else:
        raw_text = extract_text_from_image(file_bytes)
        unreadable = [] if raw_text.strip() else [1]

    # Identify lender from document text
    lender = identify_lender(raw_text)

    # Extract financial figures
    extracted_figures = extract_financial_patterns(raw_text)

    # Build 5 analysis sections (A, B, C, D, E)
    analysis = build_comprehensive_analysis(extracted_figures, lender, raw_text)

    # Inform user if certain pages were blurry / unreadable
    if unreadable:
        analysis["page_warning"] = f"Pages {unreadable} could not be fully read. Consider re-uploading high-resolution pages for those specific sheets."
    elif (
        analysis["actual_summary"]["product_price"] == 0
        and analysis["actual_summary"]["financed_amount"] == 0
        and len(analysis["charge_analysis"]) == 0
    ):
        analysis["page_warning"] = (
            "Text was scanned from your file, but structured rupee amounts or lender labels could not be automatically matched. "
            "View 'View Extracted Bill' to inspect the extracted OCR text, or upload a higher-resolution / uncropped invoice."
        )

    # Store analysis record in database
    analysis_record = BillAnalysisRecord(
        file_name=filename,
        file_size_kb=round(len(file_bytes) / 1024, 2),
        detected_company=lender or "Unknown",
        product_name=analysis["actual_summary"]["product_name"]
    )
    db.add(analysis_record)
    db.commit()

    analysis["record_id"] = analysis_record.id
    analysis["filename"] = filename

    return analysis

# -------------------------------------------------------------
# 7. Sample Bills for Instant 1-Click Testing
# -------------------------------------------------------------
SAMPLE_BILLS = {
    "sample_bajaj": {
        "text": """
        BAJAJ FINANCE LIMITED - CONSUMER DURABLES LOAN STATEMENT
        Borrower Name: Rahul Sharma
        Product Description: Apple iPhone 15 Pro Max (256 GB, Natural Titanium)
        Product Cash Price: ₹1,34,900.00
        Down Payment Paid at Store: ₹24,900.00
        Net Loan Amount Financed: ₹1,10,000.00
        Tenure: 12 Months
        Monthly Installment (EMI): ₹10,210.00
        Rate of Interest: 14.5% p.a. Reducing Balance
        Loan Processing Fee: ₹1,499.00
        Mandatory Goods & Services Tax (GST 18%): ₹269.82
        Documentation Surcharge: ₹250.00
        Device Protection & Credit Shield Care Plan: ₹2,499.00
        Total Repayment Amount: ₹1,22,520.00
        Key Fact Statement ID: BFL-KFS-2024-984321
        Note: Insurance enrolled automatically at POS counter.
        """,
        "lender": "Bajaj Finance"
    },
    "sample_hdfc": {
        "text": """
        HDFC BANK LIMITED - CREDIT CARD EasyEMI TRANSACTION RECEIPT
        Cardholder: Priya Sundaram
        Card Number: XXXX-XXXX-XXXX-4589
        Merchant Partner: Amazon Seller Services India Pvt Ltd
        Asset Description: Sony Bravia 55-inch 4K Google TV
        Invoice Value: ₹59,990.00
        Down Payment: ₹0.00
        Financed Amount: ₹59,990.00
        Selected Scheme: 6 Months No Cost EasyEMI
        Monthly EMI Amount: ₹9,998.33
        Merchant Instant Subvention Discount: ₹2,340.00
        Bank Nominal Interest Rate: 15.0% p.a.
        One-Time Convenience Fee: ₹199.00
        GST on Processing Fee: ₹35.82
        GST on Monthly Interest (billed monthly): ₹421.20
        Total Payable: ₹62,786.35
        Reference Circular: RBI/2013-14/292 (Zero % EMI Transparency)
        """,
        "lender": "HDFC Bank"
    },
    "sample_home_credit": {
        "text": """
        HOME CREDIT INDIA FINANCE PVT LTD - RETAIL FINANCING CONTRACT
        Customer: Vikram Patil
        Device: Samsung Double Door Inverter Refrigerator
        Product Price: ₹38,000.00
        Cash Down Payment at Store: ₹8,000.00
        Loan Principal Disbursed: ₹30,000.00
        Tenure: 12 Months
        Scheme Type: Flat Rate 12.0% p.a.
        Monthly EMI Amount: ₹2,800.00
        Total Repayment Payable: ₹33,600.00
        Processing Fee: ₹750.00
        Documentation Surcharge: ₹300.00
        GST 18%: ₹189.00
        Mandatory Device Extended Warranty: ₹1,299.00
        Advance EMI Collected: 1 Month (₹2,800.00)
        Warning: Flat rate of 12% is equivalent to ~22.5% reducing balance APR.
        """,
        "lender": "Home Credit"
    }
}

@app.get("/api/bill/sample/{sample_id}")
def get_sample_bill_analysis(sample_id: str, language: str = "en", db: Session = Depends(get_db)):
    if sample_id not in SAMPLE_BILLS:
        raise HTTPException(status_code=404, detail="Sample bill not found.")
        
    sample = SAMPLE_BILLS[sample_id]
    raw_text = sample["text"]
    lender = sample["lender"]
    
    extracted_figures = extract_financial_patterns(raw_text)
    analysis = build_comprehensive_analysis(extracted_figures, lender, raw_text)
    analysis["filename"] = f"{sample_id}.pdf (Official Verified Test Case)"
    
    return analysis

# -------------------------------------------------------------
# 8. PDF Audit Report Export API (Action 1)
# -------------------------------------------------------------
@app.post("/api/bill/export-pdf")
def export_bill_pdf(analysis_data: Dict[str, Any]):
    try:
        pdf_bytes = generate_bill_analysis_pdf(analysis_data)
        filename = f"ClearEMI_Audit_Report_{uuid.uuid4().hex[:8]}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

# -------------------------------------------------------------
# 9. Serve Built Full-Stack Frontend Static Files
# -------------------------------------------------------------
_FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "dist"))
if os.path.isdir(_FRONTEND_DIST):
    app.mount("/", StaticFiles(directory=_FRONTEND_DIST, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
