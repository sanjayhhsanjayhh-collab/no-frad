export const API_BASE = "/api";

export interface CompanyPolicy {
  id: number;
  company_name: string;
  entity_type: string;
  official_website: string;
  customer_care: string;
  grievance_portal: string;
  grievance_officer_email: string;
  supported_schemes: Array<{
    id: string;
    name: string;
    type: string;
    rate: number;
    pf_flat?: number;
    pf_pct?: number;
    doc_fee?: number;
    tenures: number[];
  }>;
  interest_rate_range: string;
  default_reducing_rate: number;
  default_flat_rate: number;
  processing_fee_policy: string;
  processing_fee_flat: number;
  processing_fee_pct: number;
  documentation_charges: number;
  convenience_fee: number;
  gst_treatment: string;
  down_payment_policy: string;
  no_cost_emi_conditions: string;
  foreclosure_policy: string;
  late_payment_charges: string;
  refund_cancellation_policy: string;
  key_terms: string[];
  source_url: string;
  source_doc_name: string;
  publication_date: string;
  last_checked_date: string;
  verification_status: string;
}

export interface RBIRule {
  id: number;
  topic: string;
  rule_title: string;
  circular_id: string;
  official_url: string;
  original_publication_date: string;
  latest_amendment_date: string;
  applicable_institutions: string;
  applicable_loan_categories: string;
  simple_explanation: string;
  important_conditions: string[];
  what_it_protects_against: string;
  applicability_warning: string;
}

export interface CalculationResult {
  calculation: {
    product_name: string;
    product_price: number;
    down_payment: number;
    financed_amount: number;
    interest_rate: number;
    duration_months: number;
    monthly_emi: number;
    total_interest: number;
    subsidized_interest: number;
    merchant_discount: number;
    processing_fee: number;
    gst_amount: number;
    gst_on_fees: number;
    gst_on_interest: number;
    other_charges: number;
    documentation_charges: number;
    convenience_fee: number;
    total_repayment: number;
    total_customer_payment: number;
    additional_amount: number;
    effective_extra_pct: number;
    scheme_type: string;
    calculation_method: string;
    company_name: string;
    status: string;
    assumptions: string[];
    schedule?: Array<{
      month: number;
      opening_balance: number;
      emi: number;
      principal: number;
      interest: number;
      closing_balance: number;
    }>;
  };
  ai_explains_your_emi: {
    why_emi_calculated: string;
    interest_explanation: string;
    additional_charges_breakdown: string[];
    mandatory_vs_optional: {
      mandatory: string[];
      optional_to_watch_out_for: string[];
    };
    promotional_offer_impact: string;
    what_user_should_verify: string[];
    citations: {
      official_source_url: string;
      source_document_title: string;
      last_verification_date: string;
      source_organization: string;
      rbi_governing_circular: string;
      calculation_assumptions: string[];
    };
  };
  verified_lender?: string;
  record_id?: number;
}

export interface BillAnalysis {
  record_id?: number;
  filename?: string;
  page_warning?: string;
  actual_summary: {
    product_name: string;
    product_price: number;
    down_payment: number;
    financed_amount: number;
    duration_months: number;
    monthly_emi: number;
    interest_amount: number;
    processing_fee?: number;
    gst_amount?: number;
    documentation_fee?: number;
    insurance_fee?: number;
    total_amount_payable: number;
    total_amount_paid?: number;
    detected_lender: string;
  };
  charge_analysis: Array<{
    charge_name: string;
    amount: number;
    why_added: string;
    in_agreement: boolean;
    matches_official_policy: boolean;
    policy_ref: string;
    status: string;
    collector?: string;
    was_disclosed?: boolean | string;
    charge_category?: string;
  }>;
  extra_charges: Array<{
    title: string;
    amount: number;
    category: string;
    explanation: string;
    evidence: string;
  }>;
  fraud_risk_check: {
    overall_status: 'Verified' | 'Needs attention' | 'Potentially unauthorized' | 'Cannot verify';
    findings: Array<{
      category: string;
      status: string;
      detail: string;
      evidence: string;
    }>;
  };
  ai_final_explanation: {
    expected_to_pay: string;
    actually_paid: string;
    extra_charges_summary: string;
    charges_needing_clarification: string[];
    what_to_ask_company: string[];
    official_complaint_channel: {
      authority: string;
      portal: string;
      toll_free: string;
      consumer_helpline: string;
      advice: string;
    };
  };
  sources: Array<{
    title: string;
    url: string;
    org: string;
    verification_status: string;
  }>;
  extracted_text_preview?: string;
}

// =========================================================
// ClearEMI 2.0 Types
// =========================================================

export interface ProductCategoryV2 {
  id: number;
  slug: string;
  name: string;
  description: string;
  typical_tenure_range: string;
}

export interface FinanceSchemeV2 {
  id: number;
  scheme_name: string;
  category_slug: string;
  matches_selected_category?: boolean;
  interest_method: string;
  interest_rate_annual: number | null;
  min_down_payment_pct: number | null;
  min_down_payment_flat: number | null;
  min_down_payment_available?: boolean;
  min_down_payment: number | null;
  effective_date?: string;
  expiry_date?: string | null;
  available_tenures: number[];
  special_offers: string;
  offer_validity: string;
  eligibility_conditions: string;
  official_source_url: string;
  source_document_ref: string;
  last_verified_date: string;
  verification_status: string;
  fee_rule?: {
    processing_fee_pct: number;
    processing_fee_flat: number;
    gst_rate_pct: number;
    documentation_fee: number;
    other_disclosed_charges: number;
    other_charges_label: string;
  };
}

export interface FinanceCompanyV2 {
  id: number;
  name: string;
  code: string;
  verified_entity_name: string;
  rbi_category: string;
  official_website: string;
  customer_care: string;
  grievance_email: string;
  grievance_portal: string;
  verification_status: string;
  last_verified_date: string;
  schemes: FinanceSchemeV2[];
}

export interface SelectedCardInputV2 {
  bank_name: string;
  variant_category: string;
  card_name: string;
}

export interface AdditionalChargeInputV2 {
  charge_name: string;
  amount: number;
  collector: string;
  is_compulsory: boolean;
  is_optional: boolean;
  included_in_lender_quote: boolean;
  supporting_receipt: string;
  description: string;
}

export interface ClassifiedChargeV2 extends AdditionalChargeInputV2 {
  source: string;
  requirement_type: string;
  classification_category: string;
  verification_status: string;
  flagged_for_clarification: boolean;
  evidence_note: string;
}

export interface CreditCardIssuerV2 {
  id: number;
  name: string;
  code: string;
  official_offers_url: string;
  default_emi_interest_rate: number;
  default_processing_fee: number;
  verification_status: string;
  last_verified_date: string;
  active_offers_count: number;
  variants: Array<{
    id: number;
    variant_category: string;
    card_name: string;
    network: string;
  }>;
}

export interface OfferEvaluationV2 {
  offer_id: number;
  issuer_name: string;
  offer_title: string;
  offer_type: string;
  is_expired: boolean;
  eligibility_status: string;
  display_status?: string;
  is_eligible: boolean;
  reasons: string[];
  instant_discount_pct?: number;
  max_discount_amount?: number;
  cashback_pct?: number;
  cashback_limit?: number;
  min_transaction_value?: number;
  emi_interest_rate?: number;
  no_cost_emi_eligible?: boolean;
  processing_fee?: number;
  available_tenures?: number[];
  offer_start_date?: string;
  offer_expiry_date?: string;
  eligible_products_merchants?: string;
  excluded_card_types?: string;
  other_conditions?: string;
  official_offer_url: string;
  source_document: string;
  last_verified_date: string;
  verification_status: string;
}

export interface CreditCardAnalysisV2 {
  evaluated_cards: Array<{
    bank_name: string;
    variant_category: string;
    card_name: string;
    official_offers_url?: string;
    offers: OfferEvaluationV2[];
    expired_offers_filtered_count?: number;
    warning?: string;
  }>;
  offer_evaluations: OfferEvaluationV2[];
  expired_offers_filtered: OfferEvaluationV2[];
  payment_options: Array<{
    option_key: string;
    option_label: string;
    original_price: number;
    instant_discount: number;
    effective_purchase_price: number;
    down_payment: number;
    financed_amount: number;
    interest: number;
    processing_fee: number;
    applicable_taxes: number;
    other_disclosed_charges: number;
    cashback: number;
    monthly_emi: number;
    tenure_months: number;
    total_amount_payable: number;
    net_effective_cost: number;
    is_eligible: boolean;
    is_provisional: boolean;
    notes: string;
  }>;
  best_instant_discount: number;
  best_cashback: number;
  has_unconfirmed_offers: boolean;
}

export interface ComparisonOptionV2 {
  option_key: string;
  option_label: string;
  payment_method?: string;
  provider_name?: string;
  scheme_or_card?: string;
  category: string;
  product_price: number;
  discount: number;
  down_payment: number;
  financed_amount: number;
  interest_rate?: number | null;
  interest_method?: string;
  interest: number;
  processing_fee: number;
  gst: number;
  other_lender_charges: number;
  agent_dealer_charges: number;
  cashback: number;
  monthly_emi: number;
  tenure_months: number;
  total_payment: number;
  net_effective_cost: number;
  savings_vs_highest?: number;
  savings_vs_regular?: number;
  source_url?: string;
  last_verified_date?: string;
  is_selected_provider?: boolean;
  is_eligible: boolean;
  is_provisional: boolean;
  notes: string;
}

export interface ComparisonResultV2 {
  options: ComparisonOptionV2[];
  summary: {
    lowest_total_cost_option: string | null;
    lowest_total_cost_amount: number;
    lowest_monthly_emi_option: string | null;
    lowest_monthly_emi_amount: number;
    highest_total_cost_option?: string | null;
    highest_total_cost_amount?: number;
    highest_additional_charges_option: string | null;
    highest_additional_charges_amount: number;
    best_eligible_offer?: string | null;
    estimated_max_savings: number;
    is_provisional: boolean;
    missing_information?: string[];
    recommendation: string;
    finance_vs_credit_card?: {
      finance_total_cost: number | null;
      credit_card_best_option: string | null;
      credit_card_best_total_cost: number | null;
      total_cost_difference: number | null;
      finance_monthly_emi: number | null;
      credit_card_best_emi: number | null;
      finance_initial_payment: number | null;
      credit_card_initial_payment: number | null;
      finance_total_interest: number | null;
      credit_card_best_interest: number | null;
    };
  };
}

export interface TransparencyReportV2 {
  A_customer_product_info: {
    product_name: string;
    product_category: string;
    category_slug: string;
    product_cash_price: number;
  };
  B_selected_finance_company: {
    company_name: string;
    verified_entity_name?: string;
    rbi_category?: string;
    scheme_name?: string;
    interest_rate?: number | null;
    interest_method?: string;
    minimum_down_payment?: number;
    tenure_months?: number;
    verification_status: string;
  };
  C_credit_card_info: {
    has_credit_card: boolean;
    cards: Array<{ bank_name: string; variant_category: string; card_name: string }>;
    available_offers: OfferEvaluationV2[];
    expired_offers_excluded: number;
  };
  D_charge_breakdown: {
    processing_fee: number;
    gst: number;
    documentation_charges: number;
    other_lender_charges: number;
    dealer_charges: number;
    agent_charges: number;
    other_additional_costs: number;
    itemized_additional_charges: ClassifiedChargeV2[];
  };
  E_financial_calculations: {
    financed_amount: number;
    monthly_emi: number;
    total_interest: number;
    total_repayment: number;
    total_customer_payment: number;
    additional_amount_over_cash_price: number;
  };
  F_offer_comparison: ComparisonResultV2;
  G_verification_report: {
    verified_information: string[];
    unverified_information: string[];
    missing_information: string[];
    official_source_links: Array<{ title: string; url: string; document_ref: string; last_verified_date: string }>;
    is_provisional: boolean;
  };
  H_final_explanation: {
    summary_headline: string;
    key_takeaways: string[];
  };
}

export interface PurchaseInvoiceV2 {
  document_label: string;
  invoice_ref: string;
  generated_date: string;
  verification_status: string;
  is_provisional: boolean;
  disclaimer: string;
  section_1_product_info: {
    product_name: string;
    product_category: string;
    product_price: number;
    finance_company: string;
    credit_card_availability: string;
    selected_bank_card: string;
    selected_scheme: string;
  };
  section_2_price_breakdown: {
    original_product_price: number;
    eligible_instant_discount: number;
    discounted_product_price: number;
    minimum_down_payment: number | null;
    minimum_down_payment_pct: number | null;
    minimum_down_payment_available: boolean;
    minimum_down_payment_note: string;
    selected_down_payment: number;
    financed_amount: number;
    price_tax_note: string;
  };
  section_3_finance_charges: {
    calculation_available: boolean;
    interest_rate: number | null;
    interest_method: string;
    loan_tenure: number;
    total_interest: number;
    processing_fee: number;
    gst_on_processing_fee: number;
    gst_on_interest: number;
    gst_total: number;
    other_compulsory_lender_charges: number;
    total_finance_charges: number;
  };
  section_4_emi_details: {
    calculation_available: boolean;
    monthly_emi: number;
    number_of_emis: number;
    total_emi_repayment: number;
    down_payment: number;
    total_customer_payment: number;
    schedule_summary: Array<{
      month: number;
      opening_balance: number;
      emi: number;
      principal: number;
      interest: number;
      closing_balance: number;
    }>;
  };
  section_5_credit_card_details: {
    applicable: boolean;
    eligible_instant_discount: number;
    cashback: number;
    best_card_option: string;
    emi_interest: number;
    processing_fee: number;
    gst_and_taxes: number;
    final_card_payment_cost: number;
    all_card_options: CreditCardAnalysisV2['payment_options'];
  };
  section_6_final_summary: {
    immediate_amount_required: number;
    down_payment_required: number;
    monthly_emi: number;
    total_interest: number;
    total_compulsory_charges: number;
    total_payment: number;
    eligible_cashback: number;
    best_available_cashback: number;
    effective_final_cost: number;
    regular_payment_cost: number;
    difference_compared_with_regular_payment: number;
    lowest_effective_cost_option: string;
    lowest_effective_cost_amount: number;
    lowest_monthly_emi_option: string | null;
    lowest_monthly_emi_amount: number;
  };
  regular_payment_summary: {
    product_price: number;
    instant_discount: number;
    immediate_payable: number;
    taxes_note: string;
    final_total_cost: number;
  };
  shop_checklist_10: Array<{ q: string; a: string }>;
  official_sources: Array<{
    provider: string;
    title: string;
    url: string;
    document_ref: string;
    last_verified_date: string;
  }>;
}

export interface PurchaseWorkflowState {
  productName: string;
  productModel: string;
  categorySlug: string;
  productPrice: number;
  downPayment: number;
  financeCompanyId: number | null;
  schemeId: number | null;
  tenureMonths: number;
  hasCreditCard: boolean | null;
  cards: SelectedCardInputV2[];
  merchantName: string;
  additionalCharges: AdditionalChargeInputV2[];
  financeAnalysis: any | null;
  cardAnalysis: CreditCardAnalysisV2 | null;
  comparison: ComparisonResultV2 | null;
  purchaseInvoice: PurchaseInvoiceV2 | null;
  transparencyReport: TransparencyReportV2 | null;
  analysisId: number | null;
}

export interface PreparedComplaintV2 {
  complaint_id: number;
  status: string;
  complaint_draft: string;
  grievance_channel: {
    company_channel: string;
    rbi_ombudsman: string;
    consumer_helpline: string;
    important_note: string;
  };
  supporting_evidence: string[];
  generated_date: string;
}

// =========================================================
// V1 API Calls (Preserved)
// =========================================================

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}

export async function fetchCompanies(search?: string): Promise<CompanyPolicy[]> {
  const url = search ? `${API_BASE}/companies?search=${encodeURIComponent(search)}` : `${API_BASE}/companies`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchRbiRules(topic?: string, search?: string): Promise<RBIRule[]> {
  const params = new URLSearchParams();
  if (topic) params.append("topic", topic);
  if (search) params.append("search", search);
  const res = await fetch(`${API_BASE}/rbi-rules?${params.toString()}`);
  return res.json();
}

export async function calculateEmi(formData: FormData): Promise<CalculationResult> {
  const res = await fetch(`${API_BASE}/calculator/calculate`, {
    method: "POST",
    body: formData
  });
  if (!res.ok) {
    throw new Error(`Calculation failed: ${res.statusText}`);
  }
  return res.json();
}

export async function uploadBill(file: File, language: string = "en"): Promise<BillAnalysis> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("language", language);

  const res = await fetch(`${API_BASE}/bill/upload`, {
    method: "POST",
    body: formData
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || "Document analysis failed.");
  }
  return res.json();
}

export async function fetchSampleBill(sampleId: string, language: string = "en"): Promise<BillAnalysis> {
  const res = await fetch(`${API_BASE}/bill/sample/${sampleId}?language=${language}`);
  if (!res.ok) {
    throw new Error("Failed to load sample bill.");
  }
  return res.json();
}

export async function downloadReportPdf(analysisData: BillAnalysis): Promise<void> {
  const res = await fetch(`${API_BASE}/bill/export-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(analysisData)
  });
  if (!res.ok) throw new Error("Failed to export PDF.");
  
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `ClearEMI_Audit_Report_${Date.now()}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

// =========================================================
// ClearEMI 2.0 API Calls
// =========================================================

export async function fetchCategoriesV2(): Promise<ProductCategoryV2[]> {
  const res = await fetch(`${API_BASE}/v2/categories`);
  if (!res.ok) throw new Error("Failed to fetch categories.");
  return res.json();
}

export async function fetchFinanceCompaniesV2(search?: string, categorySlug?: string, productPrice?: number): Promise<FinanceCompanyV2[]> {
  const params = new URLSearchParams();
  if (search) params.append("search", search);
  if (categorySlug) params.append("category_slug", categorySlug);
  if (productPrice && productPrice > 0) params.append("product_price", productPrice.toString());
  const res = await fetch(`${API_BASE}/v2/finance-companies?${params.toString()}`);
  if (!res.ok) throw new Error("Failed to fetch finance companies.");
  return res.json();
}

export async function analyzeFinanceCompanyV2(payload: {
  company_id: number;
  category_slug: string;
  product_name: string;
  product_price: number;
  down_payment?: number;
  scheme_id?: number;
  tenure_months?: number;
  additional_dealer_charges?: number;
}) {
  const res = await fetch(`${API_BASE}/v2/finance-companies/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Finance company analysis failed.");
  return data;
}

export async function fetchCardIssuersV2(): Promise<CreditCardIssuerV2[]> {
  const res = await fetch(`${API_BASE}/v2/credit-cards/issuers`);
  if (!res.ok) throw new Error("Failed to load credit card issuers.");
  return res.json();
}

export async function analyzeCreditCardsV2(payload: {
  cards: SelectedCardInputV2[];
  category_slug: string;
  product_price: number;
  tenure_months: number;
  merchant_name?: string;
  additional_dealer_charges?: number;
}): Promise<CreditCardAnalysisV2> {
  const res = await fetch(`${API_BASE}/v2/credit-cards/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Credit card offer analysis failed.");
  return data;
}

export async function classifyChargesV2(charges: AdditionalChargeInputV2[]): Promise<{
  classified_charges: ClassifiedChargeV2[];
  total_additional_charges: number;
  requires_clarification_count: number;
}> {
  const res = await fetch(`${API_BASE}/v2/charges/classify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ charges }),
  });
  if (!res.ok) throw new Error("Failed to classify additional charges.");
  return res.json();
}

export async function comparePurchaseV2(payload: {
  product_name: string;
  product_model?: string;
  category_slug: string;
  product_price: number;
  down_payment?: number;
  finance_company_id?: number | null;
  scheme_id?: number | null;
  tenure_months: number;
  has_credit_card: boolean;
  cards: SelectedCardInputV2[];
  merchant_name?: string;
  additional_charges: AdditionalChargeInputV2[];
}) {
  const res = await fetch(`${API_BASE}/v2/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Offer comparison failed.");
  return data;
}

export async function fetchSavedAnalysesV2() {
  const res = await fetch(`${API_BASE}/v2/analyses`);
  if (!res.ok) throw new Error("Failed to load saved analyses.");
  return res.json();
}

export async function fetchSavedAnalysisByIdV2(id: number) {
  const res = await fetch(`${API_BASE}/v2/analyses/${id}`);
  if (!res.ok) throw new Error("Failed to load report.");
  return res.json();
}

export async function exportTransparencyPdfV2(reportData: TransparencyReportV2): Promise<void> {
  const res = await fetch(`${API_BASE}/v2/reports/export-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(reportData),
  });
  if (!res.ok) throw new Error("Failed to export transparency PDF.");
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `ClearEMI_Transparency_Report_${Date.now()}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

// Admin API
export async function adminLoginV2(accessKey: string) {
  const res = await fetch(`${API_BASE}/v2/admin/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ access_key: accessKey }),
  });
  if (!res.ok) throw new Error("Invalid Admin Access Key.");
  return res.json();
}

export async function fetchAdminDashboardV2(token: string) {
  const res = await fetch(`${API_BASE}/v2/admin/dashboard`, {
    headers: { "X-Admin-Token": token },
  });
  if (!res.ok) throw new Error("Unauthorized or failed to load admin dashboard.");
  return res.json();
}

export async function adminAddCompanyV2(token: string, payload: any) {
  const res = await fetch(`${API_BASE}/v2/admin/finance-companies`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to add company.");
  return res.json();
}

export async function adminAddSchemeV2(token: string, payload: any) {
  const res = await fetch(`${API_BASE}/v2/admin/finance-schemes`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to add scheme.");
  return res.json();
}

export async function adminUpdateSchemeV2(token: string, schemeId: number, payload: any) {
  const res = await fetch(`${API_BASE}/v2/admin/finance-schemes/${schemeId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to update scheme.");
  return res.json();
}

export async function adminAddCardOfferV2(token: string, payload: any) {
  const res = await fetch(`${API_BASE}/v2/admin/credit-card-offers`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to add card offer.");
  return res.json();
}

export async function adminUpdateCardOfferV2(token: string, offerId: number, payload: any) {
  const res = await fetch(`${API_BASE}/v2/admin/credit-card-offers/${offerId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to update card offer.");
  return res.json();
}

export async function adminAddCategoryV2(token: string, payload: any) {
  const res = await fetch(`${API_BASE}/v2/admin/categories`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Admin-Token": token },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("Failed to save product category.");
  return res.json();
}

export async function fetchAdminComplaintsV2(token: string) {
  const res = await fetch(`${API_BASE}/v2/admin/complaints`, {
    headers: { "X-Admin-Token": token },
  });
  if (!res.ok) throw new Error("Failed to load complaints.");
  return res.json();
}

export async function prepareComplaintV2(formData: FormData): Promise<PreparedComplaintV2> {
  const res = await fetch(`${API_BASE}/v2/complaints/prepare`, {
    method: "POST",
    body: formData,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Failed to prepare complaint draft.");
  return data;
}

export async function exportComplaintPdfV2(draftText: string, companyOrBank: string): Promise<void> {
  const res = await fetch(`${API_BASE}/v2/complaints/export-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ draft_text: draftText, company_or_bank: companyOrBank }),
  });
  if (!res.ok) throw new Error("Failed to export complaint PDF.");
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `ClearEMI_Complaint_Draft_${Date.now()}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

export async function exportPurchaseInvoicePdfV2(purchaseInvoice: PurchaseInvoiceV2, comparison?: ComparisonResultV2 | null): Promise<void> {
  const res = await fetch(`${API_BASE}/v2/invoice/export-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ purchase_invoice: purchaseInvoice, comparison }),
  });
  if (!res.ok) throw new Error("Failed to export invoice PDF.");
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `ClearEMI_Estimated_Purchase_Invoice_${purchaseInvoice.invoice_ref || Date.now()}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}
