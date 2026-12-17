"""
ClearEMI 2.0 - API Router
Provides Finance Company Intelligence, Credit Card Offer Intelligence,
Additional Charge Investigation, Offer Comparison, Transparency Reports,
and Token-Protected Admin Management endpoints.
"""

import json
import uuid
from datetime import date
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Header, Response, UploadFile, File, Form
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models import (
    ProductCategory, FinanceCompany, FinanceScheme, LenderFeeRule,
    CreditCardIssuer, CreditCardVariant, CreditCardOffer,
    VerificationHistory, CustomerAnalysis, AdditionalCharge, ComparisonResult,
    ComplaintRecord,
)
from calculator_engine import calculate_minimum_down_payment, classify_additional_charge
from intelligence_engine import (
    analyze_finance_company_scheme,
    analyze_all_finance_companies_for_comparison,
    analyze_credit_card_for_purchase,
    build_offer_comparison,
    build_transparency_report_v2,
    build_purchase_invoice,
    build_complaint_draft,
    _is_offer_expired,
)
from report_generator import (
    generate_transparency_report_v2_pdf,
    generate_complaint_pdf,
    generate_purchase_invoice_pdf,
)
from security import sanitize_prompt_input, validate_uploaded_file, redact_sensitive_pii

router = APIRouter(prefix="/api/v2", tags=["ClearEMI 2.0 Intelligence"])


# -------------------------------------------------------------------
# Pydantic Request Schemas (Strict Input Validation)
# -------------------------------------------------------------------

class FinanceAnalyzeRequest(BaseModel):
    company_id: int
    category_slug: str = "mobile_phones"
    product_name: str = Field(..., min_length=1, max_length=200)
    product_price: float = Field(..., gt=0)
    down_payment: Optional[float] = None
    scheme_id: Optional[int] = None
    tenure_months: Optional[int] = None
    additional_dealer_charges: float = Field(0.0, ge=0)


class SelectedCardInput(BaseModel):
    bank_name: str
    variant_category: str = "Regular credit card"
    card_name: str = ""


class CreditCardAnalyzeRequest(BaseModel):
    cards: List[SelectedCardInput]
    category_slug: str = "mobile_phones"
    product_price: float = Field(..., gt=0)
    tenure_months: int = Field(6, ge=1, le=60)
    merchant_name: str = ""
    additional_dealer_charges: float = Field(0.0, ge=0)


class AdditionalChargeInput(BaseModel):
    charge_name: str = Field(..., min_length=1, max_length=200)
    amount: float = Field(..., ge=0)
    collector: str = "Dealer / Shop"
    is_compulsory: bool = False
    is_optional: bool = False
    included_in_lender_quote: bool = False
    supporting_receipt: str = ""
    description: str = ""


class ClassifyChargesRequest(BaseModel):
    charges: List[AdditionalChargeInput]


class ComparePurchaseRequest(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=200)
    product_model: str = ""
    category_slug: str = "mobile_phones"
    product_price: float = Field(..., gt=0)
    down_payment: Optional[float] = None
    finance_company_id: Optional[int] = None
    scheme_id: Optional[int] = None
    tenure_months: int = Field(12, ge=1, le=60)
    has_credit_card: bool = False
    cards: List[SelectedCardInput] = []
    merchant_name: str = ""
    additional_charges: List[AdditionalChargeInput] = []


class AdminCategoryCreate(BaseModel):
    slug: str = Field(..., min_length=2, max_length=80)
    name: str = Field(..., min_length=2, max_length=150)
    description: str = ""
    typical_tenure_range: str = "3 - 24 months"


class ComplaintExportPdfRequest(BaseModel):
    draft_text: str = Field(..., min_length=10)
    company_or_bank: str = "Financial Institution"


class AdminLoginRequest(BaseModel):
    access_key: str


class AdminCompanyCreate(BaseModel):
    name: str
    verified_entity_name: str
    rbi_category: str
    official_website: str
    customer_care: str = ""
    grievance_email: str = ""
    grievance_portal: str = ""
    verification_status: str = "Verified"


class AdminSchemeCreate(BaseModel):
    company_id: int
    category_slug: str = "all"
    scheme_name: str
    interest_method: str = "reducing_balance"
    interest_rate_annual: Optional[float] = None
    min_down_payment_pct: float = 0.0
    min_down_payment_flat: float = 0.0
    tenures: List[int] = [6, 12]
    special_offers: str = ""
    offer_validity: str = "Ongoing"
    eligibility_conditions: str = ""
    official_source_url: str
    source_document_ref: str
    verification_status: str = "Verified"
    processing_fee_pct: float = 0.0
    processing_fee_flat: float = 0.0
    documentation_fee: float = 0.0
    other_disclosed_charges: float = 0.0


class AdminSchemeUpdate(BaseModel):
    interest_rate_annual: Optional[float] = None
    min_down_payment_pct: Optional[float] = None
    min_down_payment_flat: Optional[float] = None
    processing_fee_pct: Optional[float] = None
    processing_fee_flat: Optional[float] = None
    documentation_fee: Optional[float] = None
    official_source_url: Optional[str] = None
    verification_status: Optional[str] = None


class AdminCardIssuerCreate(BaseModel):
    name: str
    official_offers_url: str
    default_emi_interest_rate: float = 15.0
    default_processing_fee: float = 199.0


class AdminCardVariantCreate(BaseModel):
    issuer_id: int
    variant_category: str
    card_name: str


class AdminCardOfferCreate(BaseModel):
    issuer_id: int
    variant_category: str = "all"
    category_slug: str = "all"
    offer_title: str
    offer_type: str = "instant_discount"
    instant_discount_pct: float = 0.0
    max_discount_amount: float = 0.0
    cashback_pct: float = 0.0
    cashback_limit: float = 0.0
    min_transaction_value: float = 0.0
    emi_interest_rate: float = 15.0
    no_cost_emi_eligible: bool = False
    processing_fee: float = 199.0
    offer_start_date: str = "2026-01-01"
    offer_expiry_date: str = "2027-03-31"
    eligible_products_merchants: str = "Partner merchants"
    excluded_card_types: str = "Corporate cards"
    official_offer_url: str
    source_document: str
    verification_status: str = "Verified"


class AdminCardOfferUpdate(BaseModel):
    offer_expiry_date: Optional[str] = None
    instant_discount_pct: Optional[float] = None
    max_discount_amount: Optional[float] = None
    cashback_pct: Optional[float] = None
    verification_status: Optional[str] = None
    official_offer_url: Optional[str] = None
    is_active: Optional[bool] = None


# -------------------------------------------------------------------
# Helper: Admin Auth Dependency
# -------------------------------------------------------------------

def require_admin(x_admin_token: Optional[str] = Header(None)):
    if not x_admin_token or x_admin_token != settings.ADMIN_ACCESS_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized: Valid X-Admin-Token required.")
    return "admin"


def _log_verification(db: Session, entity_type: str, entity_id: int, action: str, prev_state: dict, new_state: dict, notes: str = ""):
    db.add(VerificationHistory(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        changed_by="admin",
        previous_state=json.dumps(prev_state),
        new_state=json.dumps(new_state),
        notes=notes,
    ))


# -------------------------------------------------------------------
# 1. Product Categories & Finance Company Intelligence
# -------------------------------------------------------------------

@router.get("/categories")
def list_product_categories(db: Session = Depends(get_db)):
    cats = db.query(ProductCategory).filter(ProductCategory.is_active == True).all()
    return [
        {
            "id": c.id,
            "slug": c.slug,
            "name": c.name,
            "description": c.description,
            "typical_tenure_range": c.typical_tenure_range,
        }
        for c in cats
    ]


@router.get("/finance-companies")
def list_finance_companies_v2(
    search: Optional[str] = None,
    category_slug: Optional[str] = None,
    product_price: Optional[float] = None,
    db: Session = Depends(get_db),
):
    query = db.query(FinanceCompany).filter(FinanceCompany.is_active == True)
    if search:
        s = f"%{search.strip().lower()}%"
        query = query.filter(
            (FinanceCompany.name.ilike(s)) |
            (FinanceCompany.verified_entity_name.ilike(s)) |
            (FinanceCompany.rbi_category.ilike(s))
        )
    companies = query.order_by(FinanceCompany.name.asc()).all()
    today_iso = date.today().isoformat()
    results = []

    for fc in companies:
        all_schemes = db.query(FinanceScheme).filter(FinanceScheme.company_id == fc.id).all()
        active_schemes = [s for s in all_schemes if not _is_offer_expired(s.expiry_date, today_iso)]
        if category_slug:
            cat_matches = [s for s in active_schemes if s.category_slug == category_slug]
            general_matches = [s for s in active_schemes if s.category_slug == "all"]
            other_matches = [s for s in active_schemes if s.category_slug not in (category_slug, "all")]
            filtered_schemes = cat_matches + general_matches + other_matches
        else:
            filtered_schemes = active_schemes

        scheme_list = []
        for s in filtered_schemes:
            fee = db.query(LenderFeeRule).filter(LenderFeeRule.scheme_id == s.id).first()
            min_dp_avail = (
                s.min_down_payment_pct is not None or s.min_down_payment_flat is not None
            ) and s.verification_status == "Verified"
            min_dp = (
                calculate_minimum_down_payment(
                    product_price or 0.0, s.min_down_payment_pct or 0.0, s.min_down_payment_flat or 0.0
                )
                if (product_price and min_dp_avail)
                else (0.0 if min_dp_avail else None)
            )
            matches_cat = (s.category_slug in (category_slug, "all")) if category_slug else True
            scheme_list.append({
                "id": s.id,
                "scheme_name": s.scheme_name,
                "category_slug": s.category_slug,
                "matches_selected_category": matches_cat,
                "interest_method": s.interest_method,
                "interest_rate_annual": s.interest_rate_annual,
                "min_down_payment_pct": s.min_down_payment_pct,
                "min_down_payment_flat": s.min_down_payment_flat,
                "min_down_payment_available": min_dp_avail,
                "min_down_payment": min_dp,
                "effective_date": s.effective_date,
                "expiry_date": s.expiry_date,
                "available_tenures": s.get_tenures(),
                "special_offers": s.special_offers,
                "offer_validity": s.offer_validity,
                "eligibility_conditions": s.eligibility_conditions,
                "official_source_url": s.official_source_url,
                "source_document_ref": s.source_document_ref,
                "last_verified_date": s.last_verified_date,
                "verification_status": s.verification_status,
                "fee_rule": {
                    "processing_fee_pct": fee.processing_fee_pct if fee else 0.0,
                    "processing_fee_flat": fee.processing_fee_flat if fee else 0.0,
                    "gst_rate_pct": fee.gst_rate_pct if fee else 18.0,
                    "documentation_fee": fee.documentation_fee if fee else 0.0,
                    "other_disclosed_charges": fee.other_disclosed_charges if fee else 0.0,
                    "other_charges_label": fee.other_charges_label if fee else "None",
                },
            })

        results.append({
            "id": fc.id,
            "name": fc.name,
            "code": fc.code,
            "verified_entity_name": fc.verified_entity_name,
            "rbi_category": fc.rbi_category,
            "official_website": fc.official_website,
            "customer_care": fc.customer_care,
            "grievance_email": fc.grievance_email,
            "grievance_portal": fc.grievance_portal,
            "verification_status": fc.verification_status,
            "last_verified_date": fc.last_verified_date,
            "schemes": scheme_list,
        })

    return results


@router.post("/finance-companies/analyze")
def analyze_finance_company_endpoint(req: FinanceAnalyzeRequest, db: Session = Depends(get_db)):
    clean_name = sanitize_prompt_input(req.product_name)
    res = analyze_finance_company_scheme(
        db=db,
        company_id=req.company_id,
        category_slug=req.category_slug,
        product_name=clean_name,
        product_price=req.product_price,
        down_payment=req.down_payment,
        scheme_id=req.scheme_id,
        tenure_months=req.tenure_months,
        additional_dealer_charges=req.additional_dealer_charges,
    )
    if "error" in res:
        raise HTTPException(status_code=400, detail=res["error"])
    return res


# -------------------------------------------------------------------
# 2. Credit Card Intelligence & Eligibility
# -------------------------------------------------------------------

@router.get("/credit-cards/issuers")
def list_credit_card_issuers(db: Session = Depends(get_db)):
    issuers = db.query(CreditCardIssuer).all()
    today_iso = date.today().isoformat()
    out = []
    for iss in issuers:
        variants = db.query(CreditCardVariant).filter(
            CreditCardVariant.issuer_id == iss.id,
            CreditCardVariant.is_active == True,
        ).all()
        active_offers = db.query(CreditCardOffer).filter(
            CreditCardOffer.issuer_id == iss.id,
            CreditCardOffer.is_active == True,
        ).all()
        non_expired_count = sum(1 for o in active_offers if not _is_offer_expired(o.offer_expiry_date, today_iso))
        out.append({
            "id": iss.id,
            "name": iss.name,
            "code": iss.code,
            "official_offers_url": iss.official_offers_url,
            "default_emi_interest_rate": iss.default_emi_interest_rate,
            "default_processing_fee": iss.default_processing_fee,
            "verification_status": iss.verification_status,
            "last_verified_date": iss.last_verified_date,
            "active_offers_count": non_expired_count,
            "variants": [
                {
                    "id": v.id,
                    "variant_category": v.variant_category,
                    "card_name": v.card_name,
                    "network": v.network,
                }
                for v in variants
            ],
        })
    return out


@router.post("/credit-cards/analyze")
def analyze_credit_cards_endpoint(req: CreditCardAnalyzeRequest, db: Session = Depends(get_db)):
    cards_payload = [
        {
            "bank_name": sanitize_prompt_input(c.bank_name),
            "variant_category": sanitize_prompt_input(c.variant_category),
            "card_name": sanitize_prompt_input(c.card_name),
        }
        for c in req.cards
    ]
    return analyze_credit_card_for_purchase(
        db=db,
        cards=cards_payload,
        category_slug=req.category_slug,
        product_price=req.product_price,
        tenure_months=req.tenure_months,
        merchant_name=sanitize_prompt_input(req.merchant_name),
        additional_dealer_charges=req.additional_dealer_charges,
    )


# -------------------------------------------------------------------
# 3. Additional Charges Investigation
# -------------------------------------------------------------------

@router.post("/charges/classify")
def classify_charges_endpoint(req: ClassifyChargesRequest):
    classified = []
    for ch in req.charges:
        classified.append(classify_additional_charge(
            charge_name=sanitize_prompt_input(ch.charge_name),
            amount=ch.amount,
            collector=sanitize_prompt_input(ch.collector),
            is_compulsory=ch.is_compulsory,
            is_optional=ch.is_optional,
            included_in_lender_quote=ch.included_in_lender_quote,
            supporting_receipt=sanitize_prompt_input(ch.supporting_receipt),
            description=sanitize_prompt_input(ch.description),
        ))
    total = sum(c["amount"] for c in classified)
    return {
        "classified_charges": classified,
        "total_additional_charges": round(total, 2),
        "requires_clarification_count": sum(1 for c in classified if c["flagged_for_clarification"]),
    }


# -------------------------------------------------------------------
# 4. Smart Offer Comparison & Full Transparency Report Persistence
# -------------------------------------------------------------------

@router.post("/compare")
def compare_payment_options_endpoint(req: ComparePurchaseRequest, db: Session = Depends(get_db)):
    clean_prod = sanitize_prompt_input(req.product_name)
    cat = db.query(ProductCategory).filter(ProductCategory.slug == req.category_slug).first()
    category_name = cat.name if cat else req.category_slug.replace("_", " ").title()

    # 1. Classify additional charges
    classified_charges = [
        classify_additional_charge(
            charge_name=sanitize_prompt_input(ch.charge_name),
            amount=ch.amount,
            collector=sanitize_prompt_input(ch.collector),
            is_compulsory=ch.is_compulsory,
            is_optional=ch.is_optional,
            included_in_lender_quote=ch.included_in_lender_quote,
            supporting_receipt=sanitize_prompt_input(ch.supporting_receipt),
            description=sanitize_prompt_input(ch.description),
        )
        for ch in req.additional_charges
    ]
    extra_total = sum(c["amount"] for c in classified_charges)

    # 2. Analyze Finance Company (if selected)
    finance_analysis = None
    if req.finance_company_id:
        finance_analysis = analyze_finance_company_scheme(
            db=db,
            company_id=req.finance_company_id,
            category_slug=req.category_slug,
            product_name=clean_prod,
            product_price=req.product_price,
            down_payment=req.down_payment,
            scheme_id=req.scheme_id,
            tenure_months=req.tenure_months,
            additional_dealer_charges=extra_total,
        )
        if "error" in finance_analysis:
            raise HTTPException(status_code=400, detail=finance_analysis["error"])

    # 2b. Analyze ALL verified finance companies for comprehensive comparison
    all_finance_analyses = analyze_all_finance_companies_for_comparison(
        db=db,
        category_slug=req.category_slug,
        product_name=clean_prod,
        product_price=req.product_price,
        customer_down_payment=req.down_payment if req.down_payment is not None else 0.0,
        tenure_months=req.tenure_months,
        selected_company_id=req.finance_company_id,
        selected_scheme_id=req.scheme_id,
        additional_dealer_charges=extra_total,
    )

    # 3. Analyze Credit Cards (if customer has credit card)
    card_analysis = None
    if req.has_credit_card and req.cards:
        card_analysis = analyze_credit_card_for_purchase(
            db=db,
            cards=[c.model_dump() for c in req.cards],
            category_slug=req.category_slug,
            product_price=req.product_price,
            tenure_months=req.tenure_months,
            merchant_name=sanitize_prompt_input(req.merchant_name),
            additional_dealer_charges=extra_total,
        )

    # 4. Build Comparison Matrix across ALL banks, finance companies & credit card options
    comparison = build_offer_comparison(
        product_price=req.product_price,
        finance_analysis=finance_analysis,
        card_analysis=card_analysis,
        additional_charges=classified_charges,
        all_finance_analyses=all_finance_analyses,
    )

    # 5. Build Sections A-H Final Transparency Report & 6-Section Purchase Invoice
    report = build_transparency_report_v2(
        product_name=clean_prod,
        category_name=category_name,
        category_slug=req.category_slug,
        product_price=req.product_price,
        finance_analysis=finance_analysis,
        card_analysis=card_analysis,
        additional_charges=classified_charges,
        comparison=comparison,
    )
    purchase_invoice = build_purchase_invoice(
        product_name=clean_prod,
        category_name=category_name,
        product_price=req.product_price,
        finance_analysis=finance_analysis,
        card_analysis=card_analysis,
        comparison=comparison,
        has_credit_card=req.has_credit_card,
        selected_cards=[c.model_dump() for c in req.cards] if req.has_credit_card else [],
    )
    report["purchase_invoice"] = purchase_invoice
    if "section_a_product" in report:
        report["section_a_product"]["product_model"] = sanitize_prompt_input(req.product_model)
        report["section_a_product"]["merchant_name"] = sanitize_prompt_input(req.merchant_name)

    # 6. Persist analysis, additional charges, and comparison results in DB
    applied_dp = 0.0
    if finance_analysis and finance_analysis.get("calculation"):
        applied_dp = finance_analysis["calculation"]["down_payment"]
    elif req.down_payment is not None:
        applied_dp = req.down_payment

    analysis_row = CustomerAnalysis(
        product_name=clean_prod,
        category_slug=req.category_slug,
        product_price=req.product_price,
        down_payment=applied_dp,
        finance_company_id=req.finance_company_id,
        scheme_id=(finance_analysis.get("selected_scheme") or {}).get("id") if finance_analysis else req.scheme_id,
        tenure_months=req.tenure_months,
        has_credit_card=req.has_credit_card,
        selected_cards_json=json.dumps([c.model_dump() for c in req.cards]),
        additional_charges_json=json.dumps(classified_charges),
        report_json=json.dumps(report),
        overall_recommendation=comparison["summary"]["recommendation"],
        is_provisional=comparison["summary"]["is_provisional"],
    )
    db.add(analysis_row)
    db.flush()

    for ch in classified_charges:
        db.add(AdditionalCharge(
            analysis_id=analysis_row.id,
            charge_name=ch["charge_name"],
            amount=ch["amount"],
            collector=ch["collector"],
            is_compulsory=ch["is_compulsory"],
            is_optional=ch["is_optional"],
            included_in_lender_quote=ch["included_in_lender_quote"],
            supporting_receipt=ch["supporting_receipt"],
            description=ch["description"],
            classification_category=ch["classification_category"],
            verification_status=ch["verification_status"],
            flagged_for_clarification=ch["flagged_for_clarification"],
            evidence_note=ch["evidence_note"],
        ))

    for opt in comparison["options"]:
        db.add(ComparisonResult(
            analysis_id=analysis_row.id,
            option_key=opt["option_key"],
            option_label=opt["option_label"],
            product_price=opt["product_price"],
            instant_discount=opt["discount"],
            down_payment=opt["down_payment"],
            financed_amount=opt["financed_amount"],
            interest_amount=opt["interest"],
            processing_fee=opt["processing_fee"],
            gst_amount=opt["gst"],
            agent_dealer_charges=opt["agent_dealer_charges"],
            cashback_amount=opt["cashback"],
            monthly_emi=opt["monthly_emi"],
            tenure_months=opt["tenure_months"],
            total_customer_payment=opt["total_payment"],
            net_effective_cost=opt["net_effective_cost"],
            is_eligible=opt["is_eligible"],
            is_provisional=opt["is_provisional"],
            notes=opt["notes"],
        ))

    db.commit()

    return {
        "analysis_id": analysis_row.id,
        "finance_analysis": finance_analysis,
        "all_finance_analyses": all_finance_analyses,
        "card_analysis": card_analysis,
        "classified_charges": classified_charges,
        "comparison": comparison,
        "purchase_invoice": purchase_invoice,
        "transparency_report": report,
    }


@router.get("/analyses")
def list_saved_analyses(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.query(CustomerAnalysis).order_by(CustomerAnalysis.created_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "product_name": r.product_name,
            "category_slug": r.category_slug,
            "product_price": r.product_price,
            "down_payment": r.down_payment,
            "tenure_months": r.tenure_months,
            "has_credit_card": r.has_credit_card,
            "overall_recommendation": r.overall_recommendation,
            "is_provisional": r.is_provisional,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]


@router.get("/analyses/{analysis_id}")
def get_saved_analysis(analysis_id: int, db: Session = Depends(get_db)):
    row = db.query(CustomerAnalysis).filter(CustomerAnalysis.id == analysis_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Analysis report not found.")
    return {
        "id": row.id,
        "product_name": row.product_name,
        "category_slug": row.category_slug,
        "product_price": row.product_price,
        "down_payment": row.down_payment,
        "tenure_months": row.tenure_months,
        "has_credit_card": row.has_credit_card,
        "transparency_report": json.loads(row.report_json),
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


@router.post("/reports/export-pdf")
def export_transparency_report_pdf(report_data: Dict[str, Any]):
    try:
        pdf_bytes = generate_transparency_report_v2_pdf(report_data)
        filename = f"ClearEMI_Transparency_Report_{uuid.uuid4().hex[:8]}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF report: {str(e)}")


@router.post("/invoice/export-pdf")
def export_purchase_invoice_pdf_endpoint(payload: Dict[str, Any]):
    try:
        inv_data = payload.get("purchase_invoice") if isinstance(payload, dict) and "purchase_invoice" in payload else payload
        comp_data = payload.get("comparison") if isinstance(payload, dict) else None
        pdf_bytes = generate_purchase_invoice_pdf(inv_data or {}, comp_data)
        inv_ref = (inv_data or {}).get("invoice_ref") or uuid.uuid4().hex[:8]
        filename = f"ClearEMI_Purchase_Invoice_{inv_ref}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate purchase invoice PDF: {str(e)}")


# -------------------------------------------------------------------
# 4b. Customer Extra-Charge Complaint Preparation & Export
# -------------------------------------------------------------------

@router.post("/complaints/prepare")
async def prepare_complaint_endpoint(
    full_name: str = Form(..., min_length=2, max_length=120),
    email: str = Form(..., min_length=4, max_length=160),
    phone: str = Form(""),
    company_or_bank: str = Form(..., min_length=2, max_length=160),
    dealer_or_merchant: str = Form(""),
    product_name: str = Form(..., min_length=1, max_length=200),
    purchase_date: str = Form(""),
    bill_or_invoice_number: str = Form(""),
    transaction_amount: float = Form(0.0),
    extra_charge_name: str = Form(..., min_length=1, max_length=200),
    extra_charge_amount: float = Form(..., ge=0.0),
    issue_description: str = Form(..., min_length=5, max_length=3000),
    was_informed: bool = Form(False),
    did_agree: bool = Form(False),
    preferred_resolution: str = Form("refund_request"),
    invoice_file: Optional[UploadFile] = File(None),
    receipt_file: Optional[UploadFile] = File(None),
    agreement_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    if "@" not in email or "." not in email:
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    if preferred_resolution not in ("clarification", "refund_request", "correction"):
        preferred_resolution = "clarification"

    evidence_list: List[str] = []
    for label, upload in [("Invoice / Bill", invoice_file), ("Payment Receipt", receipt_file), ("Loan Agreement / KFS", agreement_file)]:
        if upload and upload.filename:
            raw = await upload.read()
            ok, err = validate_uploaded_file(upload.filename, len(raw), raw[:16])
            if not ok:
                raise HTTPException(status_code=400, detail=f"{label}: {err}")
            evidence_list.append(f"{label}: {upload.filename} ({len(raw)} bytes)")

    safe_desc = redact_sensitive_pii(sanitize_prompt_input(issue_description))
    safe_phone = redact_sensitive_pii(sanitize_prompt_input(phone)) if phone else ""

    payload = {
        "full_name": sanitize_prompt_input(full_name),
        "email": sanitize_prompt_input(email),
        "phone": safe_phone,
        "company_or_bank": sanitize_prompt_input(company_or_bank),
        "dealer_or_merchant": sanitize_prompt_input(dealer_or_merchant),
        "product_name": sanitize_prompt_input(product_name),
        "purchase_date": sanitize_prompt_input(purchase_date),
        "bill_or_invoice_number": sanitize_prompt_input(bill_or_invoice_number),
        "transaction_amount": transaction_amount,
        "extra_charge_name": sanitize_prompt_input(extra_charge_name),
        "extra_charge_amount": extra_charge_amount,
        "issue_description": safe_desc,
        "was_informed": was_informed,
        "did_agree": did_agree,
        "preferred_resolution": preferred_resolution,
        "supporting_evidence": evidence_list,
    }
    draft_result = build_complaint_draft(payload)

    row = ComplaintRecord(
        customer_name=payload["full_name"],
        customer_email=payload["email"],
        customer_phone=payload["phone"],
        company_or_bank=payload["company_or_bank"],
        dealer_or_merchant=payload["dealer_or_merchant"],
        product_name=payload["product_name"],
        purchase_date=payload["purchase_date"],
        invoice_number=payload["bill_or_invoice_number"],
        transaction_amount=payload["transaction_amount"],
        extra_charge_name=payload["extra_charge_name"],
        extra_charge_amount=payload["extra_charge_amount"],
        issue_description=payload["issue_description"],
        was_informed=was_informed,
        was_agreed=did_agree,
        preferred_resolution=preferred_resolution,
        supporting_files_json=json.dumps(evidence_list),
        draft_text=draft_result["complaint_draft"],
        grievance_channel=json.dumps(draft_result["grievance_channel"]),
        status="draft_prepared",
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return {
        "complaint_id": row.id,
        "status": row.status,
        "supporting_evidence": evidence_list,
        **draft_result,
    }


@router.post("/complaints/export-pdf")
def export_complaint_pdf_endpoint(req: ComplaintExportPdfRequest):
    try:
        pdf_bytes = generate_complaint_pdf(
            draft_text=req.draft_text,
            company_or_bank=sanitize_prompt_input(req.company_or_bank),
        )
        filename = f"ClearEMI_Complaint_Draft_{uuid.uuid4().hex[:8]}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate complaint PDF: {str(e)}")


# -------------------------------------------------------------------
# 5. Admin Dashboard & Verification Management (Protected)
# -------------------------------------------------------------------

@router.post("/admin/login")
def admin_login(req: AdminLoginRequest):
    if req.access_key != settings.ADMIN_ACCESS_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin access key.")
    return {"authenticated": True, "role": "admin"}


@router.get("/admin/dashboard")
def admin_dashboard(db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    today_iso = date.today().isoformat()
    companies = db.query(FinanceCompany).all()
    schemes = db.query(FinanceScheme).all()
    issuers = db.query(CreditCardIssuer).all()
    offers = db.query(CreditCardOffer).all()
    history = db.query(VerificationHistory).order_by(VerificationHistory.created_at.desc()).limit(30).all()

    expired_offers = [o for o in offers if _is_offer_expired(o.offer_expiry_date, today_iso) or o.verification_status == "Expired"]
    unverified_schemes = [s for s in schemes if s.verification_status != "Verified" or s.interest_rate_annual is None]
    unverified_offers = [o for o in offers if o.verification_status != "Verified"]
    categories = db.query(ProductCategory).all()
    complaints_count = db.query(ComplaintRecord).count()

    return {
        "counts": {
            "finance_companies": len(companies),
            "finance_schemes": len(schemes),
            "credit_card_issuers": len(issuers),
            "credit_card_offers": len(offers),
            "expired_offers": len(expired_offers),
            "records_requiring_verification": len(unverified_schemes) + len(unverified_offers),
            "product_categories": len(categories),
            "complaints": complaints_count,
        },
        "product_categories": [
            {"id": cat.id, "slug": cat.slug, "name": cat.name, "typical_tenure_range": cat.typical_tenure_range}
            for cat in categories
        ],
        "finance_companies": [
            {
                "id": c.id, "name": c.name, "code": c.code,
                "verified_entity_name": c.verified_entity_name,
                "rbi_category": c.rbi_category, "official_website": c.official_website,
                "verification_status": c.verification_status, "last_verified_date": c.last_verified_date,
            }
            for c in companies
        ],
        "finance_schemes": [
            {
                "id": s.id, "company_id": s.company_id, "category_slug": s.category_slug,
                "scheme_name": s.scheme_name, "interest_method": s.interest_method,
                "interest_rate_annual": s.interest_rate_annual,
                "min_down_payment_pct": s.min_down_payment_pct,
                "min_down_payment_flat": s.min_down_payment_flat,
                "official_source_url": s.official_source_url,
                "last_verified_date": s.last_verified_date,
                "verification_status": s.verification_status,
            }
            for s in schemes
        ],
        "credit_card_issuers": [
            {"id": i.id, "name": i.name, "code": i.code, "official_offers_url": i.official_offers_url}
            for i in issuers
        ],
        "credit_card_offers": [
            {
                "id": o.id, "issuer_id": o.issuer_id, "variant_category": o.variant_category,
                "category_slug": o.category_slug, "offer_title": o.offer_title,
                "offer_type": o.offer_type, "instant_discount_pct": o.instant_discount_pct,
                "max_discount_amount": o.max_discount_amount, "cashback_pct": o.cashback_pct,
                "min_transaction_value": o.min_transaction_value,
                "offer_start_date": o.offer_start_date, "offer_expiry_date": o.offer_expiry_date,
                "is_expired": _is_offer_expired(o.offer_expiry_date, today_iso),
                "official_offer_url": o.official_offer_url,
                "verification_status": o.verification_status,
                "last_verified_date": o.last_verified_date,
                "is_active": o.is_active,
            }
            for o in offers
        ],
        "expired_offers": [
            {"id": o.id, "offer_title": o.offer_title, "offer_expiry_date": o.offer_expiry_date}
            for o in expired_offers
        ],
        "records_requiring_verification": {
            "schemes": [{"id": s.id, "scheme_name": s.scheme_name, "status": s.verification_status} for s in unverified_schemes],
            "offers": [{"id": o.id, "offer_title": o.offer_title, "status": o.verification_status} for o in unverified_offers],
        },
        "verification_history": [
            {
                "id": h.id, "entity_type": h.entity_type, "entity_id": h.entity_id,
                "action": h.action, "changed_by": h.changed_by,
                "notes": h.notes, "created_at": h.created_at.isoformat() if h.created_at else None,
            }
            for h in history
        ],
    }


@router.post("/admin/finance-companies")
def admin_add_company(req: AdminCompanyCreate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    code = req.name.lower().replace(" ", "_")
    fc = FinanceCompany(
        name=req.name,
        code=code,
        verified_entity_name=req.verified_entity_name,
        rbi_category=req.rbi_category,
        official_website=req.official_website,
        customer_care=req.customer_care,
        grievance_email=req.grievance_email,
        grievance_portal=req.grievance_portal,
        verification_status=req.verification_status,
        last_verified_date=date.today().isoformat(),
    )
    db.add(fc)
    db.flush()
    _log_verification(db, "finance_company", fc.id, "created", {}, {"name": fc.name}, "Added via Admin Dashboard")
    db.commit()
    return {"id": fc.id, "name": fc.name}


@router.post("/admin/finance-schemes")
def admin_add_scheme(req: AdminSchemeCreate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    sch = FinanceScheme(
        company_id=req.company_id,
        category_slug=req.category_slug,
        scheme_name=req.scheme_name,
        interest_method=req.interest_method,
        interest_rate_annual=req.interest_rate_annual,
        min_down_payment_pct=req.min_down_payment_pct,
        min_down_payment_flat=req.min_down_payment_flat,
        available_tenures_json=json.dumps(req.tenures),
        special_offers=req.special_offers,
        offer_validity=req.offer_validity,
        eligibility_conditions=req.eligibility_conditions,
        official_source_url=req.official_source_url,
        source_document_ref=req.source_document_ref,
        last_verified_date=date.today().isoformat(),
        verification_status=req.verification_status,
    )
    db.add(sch)
    db.flush()
    db.add(LenderFeeRule(
        company_id=req.company_id,
        scheme_id=sch.id,
        category_slug=req.category_slug,
        processing_fee_pct=req.processing_fee_pct,
        processing_fee_flat=req.processing_fee_flat,
        gst_rate_pct=18.0,
        documentation_fee=req.documentation_fee,
        other_disclosed_charges=req.other_disclosed_charges,
        is_verified=(req.verification_status == "Verified"),
        official_source_url=req.official_source_url,
        last_verified_date=date.today().isoformat(),
    ))
    _log_verification(db, "finance_scheme", sch.id, "created", {}, {"scheme_name": sch.scheme_name}, "Added scheme via Admin")
    db.commit()
    return {"id": sch.id, "scheme_name": sch.scheme_name}


@router.put("/admin/finance-schemes/{scheme_id}")
def admin_update_scheme(scheme_id: int, req: AdminSchemeUpdate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    sch = db.query(FinanceScheme).filter(FinanceScheme.id == scheme_id).first()
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    prev = {"rate": sch.interest_rate_annual, "status": sch.verification_status, "min_dp_pct": sch.min_down_payment_pct}
    if req.interest_rate_annual is not None:
        sch.interest_rate_annual = req.interest_rate_annual
    if req.min_down_payment_pct is not None:
        sch.min_down_payment_pct = req.min_down_payment_pct
    if req.min_down_payment_flat is not None:
        sch.min_down_payment_flat = req.min_down_payment_flat
    if req.official_source_url is not None:
        sch.official_source_url = req.official_source_url
    if req.verification_status is not None:
        sch.verification_status = req.verification_status
    sch.last_verified_date = date.today().isoformat()

    fee = db.query(LenderFeeRule).filter(LenderFeeRule.scheme_id == sch.id).first()
    if fee:
        if req.processing_fee_pct is not None:
            fee.processing_fee_pct = req.processing_fee_pct
        if req.processing_fee_flat is not None:
            fee.processing_fee_flat = req.processing_fee_flat
        if req.documentation_fee is not None:
            fee.documentation_fee = req.documentation_fee
        fee.last_verified_date = date.today().isoformat()

    _log_verification(
        db, "finance_scheme", sch.id, "updated", prev,
        {"rate": sch.interest_rate_annual, "status": sch.verification_status},
        "Updated via Admin Dashboard"
    )
    db.commit()
    return {"id": sch.id, "verification_status": sch.verification_status, "last_verified_date": sch.last_verified_date}


@router.post("/admin/credit-card-issuers")
def admin_add_card_issuer(req: AdminCardIssuerCreate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    iss = CreditCardIssuer(
        name=req.name,
        code=req.name.lower().replace(" ", "_"),
        official_offers_url=req.official_offers_url,
        default_emi_interest_rate=req.default_emi_interest_rate,
        default_processing_fee=req.default_processing_fee,
        last_verified_date=date.today().isoformat(),
    )
    db.add(iss)
    db.flush()
    _log_verification(db, "credit_card_issuer", iss.id, "created", {}, {"name": iss.name}, "Added issuer via Admin")
    db.commit()
    return {"id": iss.id, "name": iss.name}


@router.post("/admin/credit-card-variants")
def admin_add_card_variant(req: AdminCardVariantCreate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    var = CreditCardVariant(issuer_id=req.issuer_id, variant_category=req.variant_category, card_name=req.card_name)
    db.add(var)
    db.commit()
    return {"id": var.id, "card_name": var.card_name}


@router.post("/admin/credit-card-offers")
def admin_add_card_offer(req: AdminCardOfferCreate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    off = CreditCardOffer(
        issuer_id=req.issuer_id,
        variant_category=req.variant_category,
        category_slug=req.category_slug,
        offer_title=req.offer_title,
        offer_type=req.offer_type,
        instant_discount_pct=req.instant_discount_pct,
        max_discount_amount=req.max_discount_amount,
        cashback_pct=req.cashback_pct,
        cashback_limit=req.cashback_limit,
        min_transaction_value=req.min_transaction_value,
        emi_interest_rate=req.emi_interest_rate,
        no_cost_emi_eligible=req.no_cost_emi_eligible,
        processing_fee=req.processing_fee,
        offer_start_date=req.offer_start_date,
        offer_expiry_date=req.offer_expiry_date,
        eligible_products_merchants=req.eligible_products_merchants,
        excluded_card_types=req.excluded_card_types,
        official_offer_url=req.official_offer_url,
        source_document=req.source_document,
        verification_status=req.verification_status,
        last_verified_date=date.today().isoformat(),
    )
    db.add(off)
    db.flush()
    _log_verification(db, "credit_card_offer", off.id, "created", {}, {"title": off.offer_title}, "Added offer via Admin")
    db.commit()
    return {"id": off.id, "offer_title": off.offer_title}


@router.put("/admin/credit-card-offers/{offer_id}")
def admin_update_card_offer(offer_id: int, req: AdminCardOfferUpdate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    off = db.query(CreditCardOffer).filter(CreditCardOffer.id == offer_id).first()
    if not off:
        raise HTTPException(status_code=404, detail="Offer not found.")
    prev = {"expiry": off.offer_expiry_date, "status": off.verification_status}
    if req.offer_expiry_date is not None:
        off.offer_expiry_date = req.offer_expiry_date
    if req.instant_discount_pct is not None:
        off.instant_discount_pct = req.instant_discount_pct
    if req.max_discount_amount is not None:
        off.max_discount_amount = req.max_discount_amount
    if req.cashback_pct is not None:
        off.cashback_pct = req.cashback_pct
    if req.verification_status is not None:
        off.verification_status = req.verification_status
    if req.official_offer_url is not None:
        off.official_offer_url = req.official_offer_url
    if req.is_active is not None:
        off.is_active = req.is_active
    off.last_verified_date = date.today().isoformat()
    _log_verification(db, "credit_card_offer", off.id, "updated", prev, {"expiry": off.offer_expiry_date, "status": off.verification_status}, "Updated offer via Admin")
    db.commit()
    return {"id": off.id, "verification_status": off.verification_status, "offer_expiry_date": off.offer_expiry_date}


@router.post("/admin/categories")
def admin_add_category(req: AdminCategoryCreate, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    slug = req.slug.strip().lower().replace(" ", "_")
    existing = db.query(ProductCategory).filter(ProductCategory.slug == slug).first()
    if existing:
        existing.name = req.name
        existing.description = req.description
        existing.typical_tenure_range = req.typical_tenure_range
        existing.is_active = True
        db.commit()
        return {"id": existing.id, "slug": existing.slug, "name": existing.name}
    cat = ProductCategory(
        slug=slug,
        name=req.name,
        description=req.description,
        typical_tenure_range=req.typical_tenure_range,
        is_active=True,
    )
    db.add(cat)
    db.flush()
    _log_verification(db, "product_category", cat.id, "created", {}, {"slug": cat.slug, "name": cat.name}, "Added category via Admin")
    db.commit()
    return {"id": cat.id, "slug": cat.slug, "name": cat.name}


@router.get("/admin/complaints")
def admin_list_complaints(limit: int = 50, db: Session = Depends(get_db), _admin: str = Depends(require_admin)):
    rows = db.query(ComplaintRecord).order_by(ComplaintRecord.created_at.desc()).limit(limit).all()
    return [
        {
            "id": r.id,
            "customer_name": r.customer_name,
            "customer_email": r.customer_email,
            "company_or_bank": r.company_or_bank,
            "dealer_or_merchant": r.dealer_or_merchant,
            "product_name": r.product_name,
            "bill_or_invoice_number": r.invoice_number,
            "transaction_amount": r.transaction_amount,
            "extra_charge_name": r.extra_charge_name,
            "extra_charge_amount": r.extra_charge_amount,
            "preferred_resolution": r.preferred_resolution,
            "evidence_files": json.loads(r.supporting_files_json) if r.supporting_files_json else [],
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
