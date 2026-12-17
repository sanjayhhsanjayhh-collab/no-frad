-- =====================================================================
-- ClearEMI 2.0: Full Relational Schema (PostgreSQL & SQLite Compatible)
-- =====================================================================

-- ClearEMI 1.0 Core Tables
CREATE TABLE IF NOT EXISTS company_policies (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(100) UNIQUE NOT NULL,
    alias_keywords TEXT DEFAULT '',
    entity_type VARCHAR(150) NOT NULL,
    official_website VARCHAR(255) NOT NULL,
    customer_care VARCHAR(100) DEFAULT '',
    grievance_portal VARCHAR(255) DEFAULT '',
    grievance_officer_email VARCHAR(150) DEFAULT '',
    supported_schemes_json TEXT DEFAULT '[]',
    interest_rate_range VARCHAR(100) DEFAULT '11% - 24% p.a.',
    default_reducing_rate DOUBLE PRECISION DEFAULT 14.0,
    default_flat_rate DOUBLE PRECISION DEFAULT 8.5,
    processing_fee_policy VARCHAR(255) DEFAULT '',
    processing_fee_flat DOUBLE PRECISION DEFAULT 750.0,
    processing_fee_pct DOUBLE PRECISION DEFAULT 0.0,
    documentation_charges DOUBLE PRECISION DEFAULT 118.0,
    convenience_fee DOUBLE PRECISION DEFAULT 0.0,
    advance_emi_months INTEGER DEFAULT 0,
    gst_treatment TEXT DEFAULT '',
    down_payment_policy TEXT DEFAULT '',
    no_cost_emi_conditions TEXT DEFAULT '',
    foreclosure_policy TEXT DEFAULT '',
    late_payment_charges TEXT DEFAULT '',
    refund_cancellation_policy TEXT DEFAULT '',
    key_terms_json TEXT DEFAULT '[]',
    source_url VARCHAR(500) NOT NULL,
    source_doc_name VARCHAR(255) DEFAULT 'Schedule of Charges',
    publication_date VARCHAR(50) DEFAULT '2024',
    last_checked_date VARCHAR(50) DEFAULT '2024-11-01',
    verification_status VARCHAR(50) DEFAULT 'Verified Official'
);

CREATE TABLE IF NOT EXISTS rbi_rules (
    id SERIAL PRIMARY KEY,
    topic VARCHAR(100) NOT NULL,
    rule_title VARCHAR(255) NOT NULL,
    circular_id VARCHAR(150) NOT NULL,
    official_url VARCHAR(500) NOT NULL,
    original_publication_date VARCHAR(50) NOT NULL,
    latest_amendment_date VARCHAR(50) DEFAULT 'Current',
    applicable_institutions TEXT NOT NULL,
    applicable_loan_categories TEXT NOT NULL,
    simple_explanation TEXT NOT NULL,
    important_conditions_json TEXT DEFAULT '[]',
    what_it_protects_against TEXT DEFAULT '',
    applicability_warning TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS calculation_records (
    id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    product_price DOUBLE PRECISION NOT NULL,
    down_payment DOUBLE PRECISION DEFAULT 0.0,
    financed_principal DOUBLE PRECISION NOT NULL,
    company_name VARCHAR(100) NOT NULL,
    scheme_type VARCHAR(100) NOT NULL,
    duration_months INTEGER NOT NULL,
    interest_rate_pa DOUBLE PRECISION NOT NULL,
    monthly_emi DOUBLE PRECISION NOT NULL,
    total_interest DOUBLE PRECISION NOT NULL,
    processing_fee DOUBLE PRECISION DEFAULT 0.0,
    gst_charges DOUBLE PRECISION DEFAULT 0.0,
    other_charges DOUBLE PRECISION DEFAULT 0.0,
    total_repayment DOUBLE PRECISION NOT NULL,
    total_customer_payment DOUBLE PRECISION NOT NULL,
    additional_amount DOUBLE PRECISION NOT NULL,
    calculation_breakdown_json TEXT DEFAULT '{}',
    ai_explanation_json TEXT DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bill_analysis_records (
    id SERIAL PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_size_kb DOUBLE PRECISION DEFAULT 0.0,
    detected_company VARCHAR(150) DEFAULT 'Unknown',
    product_name VARCHAR(255) DEFAULT 'Financed Item',
    actual_summary_json TEXT DEFAULT '{}',
    charge_analysis_json TEXT DEFAULT '[]',
    extra_charges_json TEXT DEFAULT '[]',
    fraud_risk_check_json TEXT DEFAULT '{}',
    ai_final_explanation_json TEXT DEFAULT '{}',
    sources_json TEXT DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ClearEMI 2.0 Intelligent Platform Tables
CREATE TABLE IF NOT EXISTS product_categories (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(80) UNIQUE NOT NULL,
    name VARCHAR(120) UNIQUE NOT NULL,
    description TEXT DEFAULT '',
    typical_tenure_range VARCHAR(80) DEFAULT '3 - 24 Months',
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS finance_companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) UNIQUE NOT NULL,
    code VARCHAR(60) UNIQUE NOT NULL,
    verified_entity_name VARCHAR(200) NOT NULL,
    rbi_category VARCHAR(120) NOT NULL,
    official_website VARCHAR(300) NOT NULL,
    customer_care VARCHAR(100) DEFAULT '',
    grievance_email VARCHAR(150) DEFAULT '',
    grievance_portal VARCHAR(300) DEFAULT '',
    verification_status VARCHAR(50) DEFAULT 'Verified',
    last_verified_date VARCHAR(50) DEFAULT '2026-11-15',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS finance_schemes (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES finance_companies(id),
    category_slug VARCHAR(80) DEFAULT 'all',
    scheme_name VARCHAR(180) NOT NULL,
    interest_method VARCHAR(60) NOT NULL,
    interest_rate_annual DOUBLE PRECISION,
    min_down_payment_pct DOUBLE PRECISION DEFAULT 0.0,
    min_down_payment_flat DOUBLE PRECISION DEFAULT 0.0,
    available_tenures_json TEXT DEFAULT '[3, 6, 9, 12, 18, 24]',
    special_offers TEXT DEFAULT '',
    offer_validity VARCHAR(100) DEFAULT 'Ongoing / Standard Terms',
    eligibility_conditions TEXT DEFAULT '',
    effective_date VARCHAR(50) DEFAULT '2026-01-01',
    expiry_date VARCHAR(50),
    official_source_url VARCHAR(500) NOT NULL,
    source_document_ref VARCHAR(255) NOT NULL,
    last_verified_date VARCHAR(50) DEFAULT '2026-11-15',
    verification_status VARCHAR(50) DEFAULT 'Verified'
);

CREATE TABLE IF NOT EXISTS lender_fee_rules (
    id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL REFERENCES finance_companies(id),
    scheme_id INTEGER REFERENCES finance_schemes(id),
    category_slug VARCHAR(80) DEFAULT 'all',
    processing_fee_pct DOUBLE PRECISION DEFAULT 0.0,
    processing_fee_flat DOUBLE PRECISION DEFAULT 0.0,
    processing_fee_min DOUBLE PRECISION DEFAULT 0.0,
    processing_fee_max DOUBLE PRECISION DEFAULT 0.0,
    gst_rate_pct DOUBLE PRECISION DEFAULT 18.0,
    documentation_fee DOUBLE PRECISION DEFAULT 0.0,
    other_disclosed_charges DOUBLE PRECISION DEFAULT 0.0,
    other_charges_label VARCHAR(200) DEFAULT 'Convenience / File Charges',
    is_verified BOOLEAN DEFAULT TRUE,
    official_source_url VARCHAR(500) NOT NULL,
    last_verified_date VARCHAR(50) DEFAULT '2026-11-15'
);

CREATE TABLE IF NOT EXISTS credit_card_issuers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) UNIQUE NOT NULL,
    code VARCHAR(60) UNIQUE NOT NULL,
    official_offers_url VARCHAR(500) NOT NULL,
    default_emi_interest_rate DOUBLE PRECISION DEFAULT 15.0,
    default_processing_fee DOUBLE PRECISION DEFAULT 199.0,
    gst_rate_pct DOUBLE PRECISION DEFAULT 18.0,
    verification_status VARCHAR(50) DEFAULT 'Verified',
    last_verified_date VARCHAR(50) DEFAULT '2026-11-15'
);

CREATE TABLE IF NOT EXISTS credit_card_variants (
    id SERIAL PRIMARY KEY,
    issuer_id INTEGER NOT NULL REFERENCES credit_card_issuers(id),
    variant_category VARCHAR(80) NOT NULL,
    card_name VARCHAR(150) NOT NULL,
    network VARCHAR(50) DEFAULT 'Visa / Mastercard / RuPay',
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS credit_card_offers (
    id SERIAL PRIMARY KEY,
    issuer_id INTEGER NOT NULL REFERENCES credit_card_issuers(id),
    variant_category VARCHAR(80) DEFAULT 'all',
    card_name_pattern VARCHAR(150) DEFAULT '',
    category_slug VARCHAR(80) DEFAULT 'all',
    offer_title VARCHAR(255) NOT NULL,
    offer_type VARCHAR(60) DEFAULT 'instant_discount',
    instant_discount_pct DOUBLE PRECISION DEFAULT 0.0,
    max_discount_amount DOUBLE PRECISION DEFAULT 0.0,
    cashback_pct DOUBLE PRECISION DEFAULT 0.0,
    cashback_limit DOUBLE PRECISION DEFAULT 0.0,
    min_transaction_value DOUBLE PRECISION DEFAULT 0.0,
    max_transaction_value DOUBLE PRECISION,
    emi_interest_rate DOUBLE PRECISION DEFAULT 15.0,
    no_cost_emi_eligible BOOLEAN DEFAULT FALSE,
    processing_fee DOUBLE PRECISION DEFAULT 199.0,
    gst_rate_pct DOUBLE PRECISION DEFAULT 18.0,
    available_tenures_json TEXT DEFAULT '[3, 6, 9, 12]',
    offer_start_date VARCHAR(50) DEFAULT '2026-01-01',
    offer_expiry_date VARCHAR(50) DEFAULT '2027-03-31',
    eligible_products_merchants TEXT DEFAULT '',
    excluded_card_types TEXT DEFAULT '',
    other_conditions TEXT DEFAULT '',
    requires_merchant_confirmation BOOLEAN DEFAULT FALSE,
    official_offer_url VARCHAR(500) NOT NULL,
    source_document VARCHAR(255) NOT NULL,
    last_verified_date VARCHAR(50) DEFAULT '2026-11-15',
    verification_status VARCHAR(50) DEFAULT 'Verified',
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS offer_eligibility_rules (
    id SERIAL PRIMARY KEY,
    offer_id INTEGER NOT NULL REFERENCES credit_card_offers(id),
    rule_type VARCHAR(80) NOT NULL,
    rule_value VARCHAR(255) NOT NULL,
    description TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS official_sources (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(80) NOT NULL,
    entity_id INTEGER NOT NULL,
    title VARCHAR(255) NOT NULL,
    url VARCHAR(500) NOT NULL,
    document_ref VARCHAR(255) DEFAULT '',
    last_verified_date VARCHAR(50) DEFAULT '2026-11-15',
    verification_status VARCHAR(50) DEFAULT 'Verified'
);

CREATE TABLE IF NOT EXISTS verification_history (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(80) NOT NULL,
    entity_id INTEGER NOT NULL,
    action VARCHAR(80) NOT NULL,
    changed_by VARCHAR(100) DEFAULT 'admin',
    previous_state TEXT DEFAULT '{}',
    new_state TEXT DEFAULT '{}',
    notes TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customer_analyses (
    id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    category_slug VARCHAR(80) NOT NULL,
    product_price DOUBLE PRECISION NOT NULL,
    down_payment DOUBLE PRECISION DEFAULT 0.0,
    finance_company_id INTEGER REFERENCES finance_companies(id),
    scheme_id INTEGER REFERENCES finance_schemes(id),
    tenure_months INTEGER DEFAULT 12,
    has_credit_card BOOLEAN DEFAULT FALSE,
    selected_cards_json TEXT DEFAULT '[]',
    additional_charges_json TEXT DEFAULT '[]',
    report_json TEXT DEFAULT '{}',
    overall_recommendation TEXT DEFAULT '',
    is_provisional BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS additional_charges (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER REFERENCES customer_analyses(id),
    charge_name VARCHAR(200) NOT NULL,
    amount DOUBLE PRECISION NOT NULL,
    collector VARCHAR(120) DEFAULT 'Dealer / Shop',
    is_compulsory BOOLEAN DEFAULT FALSE,
    is_optional BOOLEAN DEFAULT FALSE,
    included_in_lender_quote BOOLEAN DEFAULT FALSE,
    supporting_receipt VARCHAR(255) DEFAULT '',
    description TEXT DEFAULT '',
    classification_category VARCHAR(100) NOT NULL,
    verification_status VARCHAR(60) DEFAULT 'Requires Clarification',
    flagged_for_clarification BOOLEAN DEFAULT FALSE,
    evidence_note TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS comparison_results (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER NOT NULL REFERENCES customer_analyses(id),
    option_key VARCHAR(80) NOT NULL,
    option_label VARCHAR(180) NOT NULL,
    product_price DOUBLE PRECISION NOT NULL,
    instant_discount DOUBLE PRECISION DEFAULT 0.0,
    down_payment DOUBLE PRECISION DEFAULT 0.0,
    financed_amount DOUBLE PRECISION DEFAULT 0.0,
    interest_amount DOUBLE PRECISION DEFAULT 0.0,
    processing_fee DOUBLE PRECISION DEFAULT 0.0,
    gst_amount DOUBLE PRECISION DEFAULT 0.0,
    agent_dealer_charges DOUBLE PRECISION DEFAULT 0.0,
    cashback_amount DOUBLE PRECISION DEFAULT 0.0,
    monthly_emi DOUBLE PRECISION DEFAULT 0.0,
    tenure_months INTEGER DEFAULT 0,
    total_customer_payment DOUBLE PRECISION NOT NULL,
    net_effective_cost DOUBLE PRECISION NOT NULL,
    is_eligible BOOLEAN DEFAULT TRUE,
    is_provisional BOOLEAN DEFAULT False,
    notes TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS complaints (
    id SERIAL PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    customer_email VARCHAR(180) NOT NULL,
    customer_phone VARCHAR(40) DEFAULT '',
    company_or_bank VARCHAR(150) NOT NULL,
    dealer_or_merchant VARCHAR(150) DEFAULT '',
    product_name VARCHAR(200) NOT NULL,
    purchase_date VARCHAR(50) DEFAULT '',
    invoice_number VARCHAR(100) DEFAULT '',
    transaction_amount DOUBLE PRECISION DEFAULT 0.0,
    extra_charge_name VARCHAR(200) NOT NULL,
    extra_charge_amount DOUBLE PRECISION DEFAULT 0.0,
    issue_description TEXT NOT NULL,
    was_informed BOOLEAN DEFAULT FALSE,
    was_agreed BOOLEAN DEFAULT FALSE,
    preferred_resolution VARCHAR(100) DEFAULT 'Clarification',
    supporting_files_json TEXT DEFAULT '[]',
    draft_text TEXT NOT NULL,
    grievance_channel TEXT DEFAULT '',
    status VARCHAR(50) DEFAULT 'Draft Prepared',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_company_name ON company_policies (company_name);
CREATE INDEX IF NOT EXISTS idx_rbi_topic ON rbi_rules (topic);
CREATE INDEX IF NOT EXISTS idx_fc_code ON finance_companies (code);
CREATE INDEX IF NOT EXISTS idx_fs_company_cat ON finance_schemes (company_id, category_slug);
CREATE INDEX IF NOT EXISTS idx_cc_offer_issuer ON credit_card_offers (issuer_id, category_slug, offer_expiry_date);
CREATE INDEX IF NOT EXISTS idx_cust_analysis_cat ON customer_analyses (category_slug);
