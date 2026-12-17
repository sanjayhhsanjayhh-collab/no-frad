import datetime
import json
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

# =====================================================================
# EXISTING CLEAREMI 1.0 TABLES (PRESERVED FOR BACKWARD COMPATIBILITY)
# =====================================================================

class CompanyPolicy(Base):
    __tablename__ = "company_policies"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(100), unique=True, index=True, nullable=False)
    alias_keywords = Column(Text, default="")
    entity_type = Column(String(150), nullable=False)
    official_website = Column(String(255), nullable=False)
    customer_care = Column(String(100), default="")
    grievance_portal = Column(String(255), default="")
    grievance_officer_email = Column(String(150), default="")

    supported_schemes_json = Column(Text, default="[]")
    interest_rate_range = Column(String(100), default="11% - 24% p.a.")
    default_reducing_rate = Column(Float, default=14.0)
    default_flat_rate = Column(Float, default=8.5)
    processing_fee_policy = Column(String(255), default="₹750 to ₹1,499 flat or 1.5% - 2.5% + 18% GST")
    processing_fee_flat = Column(Float, default=750.0)
    processing_fee_pct = Column(Float, default=0.0)
    documentation_charges = Column(Float, default=199.0)
    convenience_fee = Column(Float, default=99.0)
    advance_emi_months = Column(Integer, default=0)

    gst_treatment = Column(Text, default="18% GST applicable on processing fees, documentation charges, and upfront monthly interest under No-Cost EMI.")
    down_payment_policy = Column(Text, default="0% to 33% depending on merchant scheme, credit score, and product category.")
    no_cost_emi_conditions = Column(Text, default="Merchant provides upfront discount equal to the interest. Bank charges regular interest; GST of 18% is levied on interest component.")
    foreclosure_policy = Column(Text, default="Nil foreclosure fee on floating-rate retail loans as per RBI mandate; up to 3% + GST on fixed rate terms.")
    late_payment_charges = Column(Text, default="Penal charge of ₹400-₹750 + GST per bounce. No compounding as penal interest per RBI 2024 regulations.")
    refund_cancellation_policy = Column(Text, default="Cooling-off / look-up period of 3 days. Loan cancellation allowed before dispatch or within window.")
    key_terms_json = Column(Text, default="[]")

    source_url = Column(String(500), nullable=False)
    source_doc_name = Column(String(255), default="Schedule of Charges & Product T&C")
    publication_date = Column(String(50), default="2024")
    last_checked_date = Column(String(50), default="2025-01-15")
    verification_status = Column(String(50), default="Verified Official")

    def get_supported_schemes(self):
        try:
            return json.loads(self.supported_schemes_json)
        except Exception:
            return []

    def get_key_terms(self):
        try:
            return json.loads(self.key_terms_json)
        except Exception:
            return []


class RBIRule(Base):
    __tablename__ = "rbi_rules"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(100), index=True, nullable=False)
    rule_title = Column(String(255), nullable=False)
    circular_id = Column(String(150), nullable=False)
    official_url = Column(String(500), nullable=False)
    original_publication_date = Column(String(50), nullable=False)
    latest_amendment_date = Column(String(50), default="Current")
    applicable_institutions = Column(Text, nullable=False)
    applicable_loan_categories = Column(Text, nullable=False)
    simple_explanation = Column(Text, nullable=False)
    important_conditions_json = Column(Text, default="[]")
    what_it_protects_against = Column(Text, default="")
    applicability_warning = Column(Text, default="")

    def get_conditions(self):
        try:
            return json.loads(self.important_conditions_json)
        except Exception:
            return []


class CalculationRecord(Base):
    __tablename__ = "calculation_records"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(200), nullable=False)
    product_price = Column(Float, nullable=False)
    down_payment = Column(Float, default=0.0)
    financed_principal = Column(Float, nullable=False)
    company_name = Column(String(100), nullable=False)
    scheme_type = Column(String(100), nullable=False)
    duration_months = Column(Integer, nullable=False)
    interest_rate_pa = Column(Float, nullable=False)
    monthly_emi = Column(Float, nullable=False)
    total_interest = Column(Float, nullable=False)
    processing_fee = Column(Float, default=0.0)
    gst_charges = Column(Float, default=0.0)
    other_charges = Column(Float, default=0.0)
    total_repayment = Column(Float, nullable=False)
    total_customer_payment = Column(Float, nullable=False)
    additional_amount = Column(Float, nullable=False)
    calculation_breakdown_json = Column(Text, default="{}")
    ai_explanation_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class BillAnalysisRecord(Base):
    __tablename__ = "bill_analysis_records"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String(255), nullable=False)
    file_size_kb = Column(Float, default=0.0)
    detected_company = Column(String(150), default="Unknown")
    product_name = Column(String(255), default="Financed Item")
    actual_summary_json = Column(Text, default="{}")
    charge_analysis_json = Column(Text, default="[]")
    extra_charges_json = Column(Text, default="[]")
    fraud_risk_check_json = Column(Text, default="{}")
    ai_final_explanation_json = Column(Text, default="{}")
    sources_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# =====================================================================
# CLEAREMI 2.0 INTELLIGENT PLATFORM TABLES
# =====================================================================

class ProductCategory(Base):
    __tablename__ = "product_categories"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(120), unique=True, nullable=False)
    description = Column(Text, default="")
    typical_tenure_range = Column(String(80), default="3 - 24 Months")
    is_active = Column(Boolean, default=True)


class FinanceCompany(Base):
    __tablename__ = "finance_companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    code = Column(String(60), unique=True, nullable=False, index=True)
    verified_entity_name = Column(String(200), nullable=False)
    rbi_category = Column(String(120), nullable=False)
    official_website = Column(String(300), nullable=False)
    customer_care = Column(String(100), default="")
    grievance_email = Column(String(150), default="")
    grievance_portal = Column(String(300), default="")
    verification_status = Column(String(50), default="Verified", index=True)  # Verified, Unverified, Needs Review
    last_verified_date = Column(String(50), default="2026-11-15")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    schemes = relationship("FinanceScheme", back_populates="company", cascade="all, delete-orphan")
    fee_rules = relationship("LenderFeeRule", back_populates="company", cascade="all, delete-orphan")


class FinanceScheme(Base):
    __tablename__ = "finance_schemes"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("finance_companies.id"), nullable=False, index=True)
    category_slug = Column(String(80), default="all", index=True)  # "all" or specific ProductCategory.slug
    scheme_name = Column(String(180), nullable=False)
    interest_method = Column(String(60), nullable=False)  # reducing_balance, flat, no_cost_emi, zero_interest_promotional, merchant_subsidised
    interest_rate_annual = Column(Float, nullable=True)  # None means unverified -> show lender warning
    min_down_payment_pct = Column(Float, nullable=True)
    min_down_payment_flat = Column(Float, nullable=True)
    available_tenures_json = Column(Text, default="[3, 6, 9, 12, 18, 24]")
    special_offers = Column(Text, default="")
    offer_validity = Column(String(100), default="Ongoing / Standard Terms")
    eligibility_conditions = Column(Text, default="Standard KYC, PAN, and credit appraisal.")
    effective_date = Column(String(50), default="2026-01-01")
    expiry_date = Column(String(50), nullable=True)  # YYYY-MM-DD or None
    official_source_url = Column(String(500), nullable=False)
    source_document_ref = Column(String(255), nullable=False)
    last_verified_date = Column(String(50), default="2026-11-15")
    verification_status = Column(String(50), default="Verified", index=True)  # Verified, Unverified, Conflicting

    company = relationship("FinanceCompany", back_populates="schemes")

    def get_tenures(self):
        try:
            return json.loads(self.available_tenures_json)
        except Exception:
            return [6, 12]


class LenderFeeRule(Base):
    __tablename__ = "lender_fee_rules"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("finance_companies.id"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("finance_schemes.id"), nullable=True, index=True)
    category_slug = Column(String(80), default="all")
    processing_fee_pct = Column(Float, default=0.0)
    processing_fee_flat = Column(Float, default=0.0)
    processing_fee_min = Column(Float, default=0.0)
    processing_fee_max = Column(Float, default=0.0)
    gst_rate_pct = Column(Float, default=18.0)
    documentation_fee = Column(Float, default=0.0)
    other_disclosed_charges = Column(Float, default=0.0)
    other_charges_label = Column(String(200), default="Convenience / File Charges")
    is_verified = Column(Boolean, default=True)
    official_source_url = Column(String(500), nullable=False)
    last_verified_date = Column(String(50), default="2026-11-15")

    company = relationship("FinanceCompany", back_populates="fee_rules")


class CreditCardIssuer(Base):
    __tablename__ = "credit_card_issuers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    code = Column(String(60), unique=True, nullable=False)
    official_offers_url = Column(String(500), nullable=False)
    default_emi_interest_rate = Column(Float, default=15.0)
    default_processing_fee = Column(Float, default=199.0)
    gst_rate_pct = Column(Float, default=18.0)
    verification_status = Column(String(50), default="Verified")
    last_verified_date = Column(String(50), default="2026-11-15")

    variants = relationship("CreditCardVariant", back_populates="issuer", cascade="all, delete-orphan")
    offers = relationship("CreditCardOffer", back_populates="issuer", cascade="all, delete-orphan")


class CreditCardVariant(Base):
    __tablename__ = "credit_card_variants"

    id = Column(Integer, primary_key=True, index=True)
    issuer_id = Column(Integer, ForeignKey("credit_card_issuers.id"), nullable=False, index=True)
    variant_category = Column(String(80), nullable=False)  # Regular credit card, Premium credit card, Shopping or co-branded card, Other / Unknown
    card_name = Column(String(150), nullable=False)
    network = Column(String(50), default="Visa / Mastercard / RuPay")
    is_active = Column(Boolean, default=True)

    issuer = relationship("CreditCardIssuer", back_populates="variants")


class CreditCardOffer(Base):
    __tablename__ = "credit_card_offers"

    id = Column(Integer, primary_key=True, index=True)
    issuer_id = Column(Integer, ForeignKey("credit_card_issuers.id"), nullable=False, index=True)
    variant_category = Column(String(80), default="all")  # "all" or exact variant_category
    card_name_pattern = Column(String(150), default="")
    category_slug = Column(String(80), default="all", index=True)  # "all" or ProductCategory.slug
    offer_title = Column(String(255), nullable=False)
    offer_type = Column(String(60), default="instant_discount")  # instant_discount, cashback, no_cost_emi, card_emi, benefit
    instant_discount_pct = Column(Float, default=0.0)
    max_discount_amount = Column(Float, default=0.0)
    cashback_pct = Column(Float, default=0.0)
    cashback_limit = Column(Float, default=0.0)
    min_transaction_value = Column(Float, default=0.0)
    max_transaction_value = Column(Float, nullable=True)
    emi_interest_rate = Column(Float, default=15.0)
    no_cost_emi_eligible = Column(Boolean, default=False)
    processing_fee = Column(Float, default=199.0)
    gst_rate_pct = Column(Float, default=18.0)
    available_tenures_json = Column(Text, default="[3, 6, 9, 12]")
    offer_start_date = Column(String(50), default="2026-01-01")
    offer_expiry_date = Column(String(50), default="2027-03-31", index=True)
    eligible_products_merchants = Column(Text, default="Verified partner merchants and brand stores")
    excluded_card_types = Column(Text, default="Corporate, Commercial, and Add-on Business Cards")
    other_conditions = Column(Text, default="Valid once per card per month during offer period.")
    requires_merchant_confirmation = Column(Boolean, default=False)
    official_offer_url = Column(String(500), nullable=False)
    source_document = Column(String(255), nullable=False)
    last_verified_date = Column(String(50), default="2026-11-15")
    verification_status = Column(String(50), default="Verified", index=True)  # Verified, Unverified
    is_active = Column(Boolean, default=True)

    issuer = relationship("CreditCardIssuer", back_populates="offers")
    eligibility_rules = relationship("OfferEligibilityRule", back_populates="offer", cascade="all, delete-orphan")

    def get_tenures(self):
        try:
            return json.loads(self.available_tenures_json)
        except Exception:
            return [3, 6, 9, 12]


class OfferEligibilityRule(Base):
    __tablename__ = "offer_eligibility_rules"

    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("credit_card_offers.id"), nullable=False, index=True)
    rule_type = Column(String(80), nullable=False)  # min_amount, max_amount, excluded_variant, merchant_specific, emi_only
    rule_value = Column(String(255), nullable=False)
    description = Column(Text, default="")

    offer = relationship("CreditCardOffer", back_populates="eligibility_rules")


class OfficialSource(Base):
    __tablename__ = "official_sources"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(80), nullable=False, index=True)  # finance_company, finance_scheme, credit_card_offer, rbi_rule
    entity_id = Column(Integer, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    document_ref = Column(String(255), default="")
    last_verified_date = Column(String(50), default="2026-11-15")
    verification_status = Column(String(50), default="Verified")


class VerificationHistory(Base):
    __tablename__ = "verification_history"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(80), nullable=False, index=True)
    entity_id = Column(Integer, nullable=False)
    action = Column(String(80), nullable=False)  # created, updated, verified, marked_unverified, expired_check
    changed_by = Column(String(100), default="admin")
    previous_state = Column(Text, default="{}")
    new_state = Column(Text, default="{}")
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CustomerAnalysis(Base):
    __tablename__ = "customer_analyses"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(200), nullable=False)
    category_slug = Column(String(80), nullable=False, index=True)
    product_price = Column(Float, nullable=False)
    down_payment = Column(Float, default=0.0)
    finance_company_id = Column(Integer, ForeignKey("finance_companies.id"), nullable=True)
    scheme_id = Column(Integer, ForeignKey("finance_schemes.id"), nullable=True)
    tenure_months = Column(Integer, default=12)
    has_credit_card = Column(Boolean, default=False)
    selected_cards_json = Column(Text, default="[]")
    additional_charges_json = Column(Text, default="[]")
    report_json = Column(Text, default="{}")
    overall_recommendation = Column(Text, default="")
    is_provisional = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    additional_charges = relationship("AdditionalCharge", back_populates="analysis", cascade="all, delete-orphan")
    comparison_results = relationship("ComparisonResult", back_populates="analysis", cascade="all, delete-orphan")


class AdditionalCharge(Base):
    __tablename__ = "additional_charges"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("customer_analyses.id"), nullable=True, index=True)
    charge_name = Column(String(200), nullable=False)
    amount = Column(Float, nullable=False)
    collector = Column(String(120), default="Dealer / Shop")  # Lender, Dealer, Agent, Government, Insurer
    is_compulsory = Column(Boolean, default=False)
    is_optional = Column(Boolean, default=False)
    included_in_lender_quote = Column(Boolean, default=False)
    supporting_receipt = Column(String(255), default="")
    description = Column(Text, default="")
    classification_category = Column(String(100), nullable=False)  # 1 of 8 required classifications
    verification_status = Column(String(60), default="Requires Clarification")  # Verified, Disclosed, Requires Clarification
    flagged_for_clarification = Column(Boolean, default=False)
    evidence_note = Column(Text, default="")

    analysis = relationship("CustomerAnalysis", back_populates="additional_charges")


class ComparisonResult(Base):
    __tablename__ = "comparison_results"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("customer_analyses.id"), nullable=False, index=True)
    option_key = Column(String(80), nullable=False)  # finance_company_emi, card_emi, card_instant_discount, card_no_cost_emi, regular_purchase
    option_label = Column(String(180), nullable=False)
    product_price = Column(Float, nullable=False)
    instant_discount = Column(Float, default=0.0)
    down_payment = Column(Float, default=0.0)
    financed_amount = Column(Float, default=0.0)
    interest_amount = Column(Float, default=0.0)
    processing_fee = Column(Float, default=0.0)
    gst_amount = Column(Float, default=0.0)
    agent_dealer_charges = Column(Float, default=0.0)
    cashback_amount = Column(Float, default=0.0)
    monthly_emi = Column(Float, default=0.0)
    tenure_months = Column(Integer, default=0)
    total_customer_payment = Column(Float, nullable=False)
    net_effective_cost = Column(Float, nullable=False)
    is_eligible = Column(Boolean, default=True)
    is_provisional = Column(Boolean, default=False)
    notes = Column(Text, default="")

    analysis = relationship("CustomerAnalysis", back_populates="comparison_results")


class ComplaintRecord(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(150), nullable=False)
    customer_email = Column(String(180), nullable=False)
    customer_phone = Column(String(40), default="")
    company_or_bank = Column(String(150), nullable=False)
    dealer_or_merchant = Column(String(150), default="")
    product_name = Column(String(200), nullable=False)
    purchase_date = Column(String(50), default="")
    invoice_number = Column(String(100), default="")
    transaction_amount = Column(Float, default=0.0)
    extra_charge_name = Column(String(200), nullable=False)
    extra_charge_amount = Column(Float, default=0.0)
    issue_description = Column(Text, nullable=False)
    was_informed = Column(Boolean, default=False)
    was_agreed = Column(Boolean, default=False)
    preferred_resolution = Column(String(100), default="Clarification")  # Clarification, Refund request, Correction
    supporting_files_json = Column(Text, default="[]")
    draft_text = Column(Text, nullable=False)
    grievance_channel = Column(Text, default="")
    status = Column(String(50), default="Draft Prepared")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
