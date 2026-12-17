"""
ClearEMI - Seed Database with Verified Indian Financial Data & RBI Rules.
Preloads comprehensive official lender policies, verified fee schedules,
and authoritative RBI circulars.
"""

import json
from database import SessionLocal, engine, Base
from models import CompanyPolicy, RBIRule

VERIFIED_COMPANIES = [
    {
        "company_name": "Bajaj Finance",
        "alias_keywords": "bajaj, bajaj finserv, bfl, bfl insta emi",
        "entity_type": "NBFC - Investment and Credit Company (Upper Layer)",
        "official_website": "https://www.bajajfinserv.in",
        "customer_care": "020 86980 10101",
        "grievance_portal": "https://www.bajajfinserv.in/reach-us",
        "grievance_officer_email": "wecare@bajajfinserv.in",
        "supported_schemes_json": json.dumps([
            {"id": "no_cost_emi", "name": "Insta No-Cost EMI (Merchant Discounted)", "type": "no_cost_emi", "rate": 14.5, "pf_flat": 750, "doc_fee": 118, "tenures": [3, 6, 9, 12, 18, 24]},
            {"id": "reducing_balance", "name": "Standard Reducing Balance Consumer Durable", "type": "reducing_balance", "rate": 13.5, "pf_flat": 500, "pf_pct": 1.5, "doc_fee": 150, "tenures": [6, 12, 18, 24, 36]},
            {"id": "zero_interest_promotional", "name": "Festive 0% Manufacturer Scheme", "type": "zero_interest_promotional", "rate": 0.0, "pf_flat": 499, "doc_fee": 99, "tenures": [3, 6, 9, 12]}
        ]),
        "interest_rate_range": "0% (Subvention) to 16.5% p.a.",
        "default_reducing_rate": 14.5,
        "default_flat_rate": 9.0,
        "processing_fee_policy": "₹750 to ₹1,500 flat or 1.5% - 2.5% of loan value + 18% GST (Non-refundable).",
        "processing_fee_flat": 750.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 118.0,
        "convenience_fee": 99.0,
        "advance_emi_months": 0,
        "gst_treatment": "18% GST applicable on processing fee, documentation fee, and interest component on No-Cost schemes.",
        "down_payment_policy": "0% for eligible Insta EMI cardholders; 15%-33% required on select manufacturer schemes.",
        "no_cost_emi_conditions": "Merchant gives upfront price cut equal to bank interest. Customer pays processing fee + 18% GST on processing and monthly interest.",
        "foreclosure_policy": "Nil foreclosure fee on floating-rate individual retail loans as per RBI mandate; up to 3% + GST on fixed rate loans.",
        "late_payment_charges": "Fixed penal charge of ₹450-₹500 per NACH/mandate bounce + 18% GST. No compounding penal interest per RBI 2024 directives.",
        "refund_cancellation_policy": "Cancellation allowed within merchant return window. Processing fee and GST are strictly non-refundable.",
        "key_terms_json": json.dumps([
            "Annual EMI network fee of ₹117 applies if no transaction done in preceding year.",
            "Mandatory ECS/e-NACH debit mandate registration required.",
            "Credit health score (CIBIL) minimum 720 for instant sanction."
        ]),
        "source_url": "https://www.bajajfinserv.in/consumer-durable-loan-interest-rates-and-charges",
        "source_doc_name": "Bajaj Finserv Schedule of Charges & Master Product T&C",
        "publication_date": "2024-04-01",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "HDFC Bank",
        "alias_keywords": "hdfc, hdfc bank, easyemi, hdfc credit card",
        "entity_type": "Scheduled Commercial Bank",
        "official_website": "https://www.hdfcbank.com",
        "customer_care": "1800 1600 / 1800 2600",
        "grievance_portal": "https://www.hdfcbank.com/personal/need-help/grievance-redressal-digital",
        "grievance_officer_email": "grievance.redressal@hdfcbank.com",
        "supported_schemes_json": json.dumps([
            {"id": "no_cost_emi", "name": "HDFC EasyEMI No-Cost (E-Commerce & Retail)", "type": "no_cost_emi", "rate": 15.0, "pf_flat": 199, "doc_fee": 0, "tenures": [3, 6, 9, 12]},
            {"id": "reducing_balance", "name": "Cardholder Reducing Balance EasyEMI", "type": "reducing_balance", "rate": 14.0, "pf_flat": 299, "pf_pct": 1.0, "doc_fee": 0, "tenures": [6, 12, 18, 24, 36]}
        ]),
        "interest_rate_range": "13.0% to 16.0% p.a. Reducing Balance",
        "default_reducing_rate": 15.0,
        "default_flat_rate": 8.0,
        "processing_fee_policy": "Flat ₹199 to ₹299 + 18% GST (Total ₹234.82 to ₹352.82) charged on 1st statement.",
        "processing_fee_flat": 199.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 0.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 0,
        "gst_treatment": "18% GST applicable on processing fee and on monthly interest debited in credit card statement.",
        "down_payment_policy": "0% down payment; full transaction amount blocked against credit limit and converted to EMI.",
        "no_cost_emi_conditions": "Merchant gives instant discount matching total interest. Bank charges regular monthly interest; cardholder bears 18% GST on interest.",
        "foreclosure_policy": "Foreclosure charge of 3% on outstanding principal + 18% GST if closed before tenure.",
        "late_payment_charges": "Credit card late payment charges tiered by balance (₹100 to ₹1,300) + standard finance charge.",
        "refund_cancellation_policy": "Merchant refund reverses unbilled principal; foreclosure fee waived only if cancelled within 15 days of transaction.",
        "key_terms_json": json.dumps([
            "Blocked credit limit releases proportionately as each monthly EMI is paid.",
            "Reward points are not earned on merchant EMI converted transactions.",
            "One-time processing fee of ₹199 + GST applies to all card EMI conversions."
        ]),
        "source_url": "https://www.hdfcbank.com/personal/borrow/popular-loans/easyemi/easyemi-on-credit-card",
        "source_doc_name": "HDFC Bank EasyEMI Terms and Conditions & Schedule of Fees",
        "publication_date": "2024-03-01",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "ICICI Bank",
        "alias_keywords": "icici, icici bank, icici cardless emi",
        "entity_type": "Scheduled Commercial Bank",
        "official_website": "https://www.icicibank.com",
        "customer_care": "1800 1080",
        "grievance_portal": "https://www.icicibank.com/complaints/complaints.page",
        "grievance_officer_email": "headservicequality@icicibank.com",
        "supported_schemes_json": json.dumps([
            {"id": "no_cost_emi", "name": "ICICI Instant No-Cost EMI", "type": "no_cost_emi", "rate": 14.5, "pf_flat": 199, "doc_fee": 0, "tenures": [3, 6, 9, 12]},
            {"id": "reducing_balance", "name": "Standard Reducing Balance Card EMI", "type": "reducing_balance", "rate": 14.99, "pf_flat": 199, "pf_pct": 1.5, "doc_fee": 0, "tenures": [6, 12, 18, 24]}
        ]),
        "interest_rate_range": "14.0% to 15.99% p.a. Reducing Balance",
        "default_reducing_rate": 14.5,
        "default_flat_rate": 8.5,
        "processing_fee_policy": "₹199 flat + 18% GST for merchant EMI conversions.",
        "processing_fee_flat": 199.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 0.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 0,
        "gst_treatment": "18% GST applies on processing fees and monthly interest portion.",
        "down_payment_policy": "0% down payment for card transactions; cardless EMI may require 10%-20% at offline stores.",
        "no_cost_emi_conditions": "Merchant gives discount equal to interest charged. 18% GST on interest billed to customer monthly.",
        "foreclosure_policy": "3% of outstanding principal amount + 18% GST upon pre-closure.",
        "late_payment_charges": "Tiered credit card late payment charge up to ₹1,200 + 18% GST per billing cycle.",
        "refund_cancellation_policy": "Refund from merchant processed to credit card; customer must call phone banking to cancel EMI amortization.",
        "key_terms_json": json.dumps([
            "GST of 18% on monthly interest cannot be refunded on No-Cost EMI.",
            "Credit limit blocked equals product price before merchant discount.",
            "Auto-debit bounce penalty applies if primary account has insufficient funds."
        ]),
        "source_url": "https://www.icicibank.com/personal-banking/cards/credit-card/emi-on-credit-card",
        "source_doc_name": "ICICI Bank Credit Card Most Important Terms and Conditions (MITC)",
        "publication_date": "2024-02-10",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "State Bank of India (SBI)",
        "alias_keywords": "sbi, state bank of india, sbi card, sbicard",
        "entity_type": "Public Sector Scheduled Commercial Bank",
        "official_website": "https://sbi.co.in",
        "customer_care": "1800 1234 / 1800 2100",
        "grievance_portal": "https://cms.sbi.co.in",
        "grievance_officer_email": "customercare@sbi.co.in",
        "supported_schemes_json": json.dumps([
            {"id": "no_cost_emi", "name": "SBI Card Merchant Subsidized No-Cost", "type": "no_cost_emi", "rate": 13.5, "pf_flat": 199, "doc_fee": 0, "tenures": [3, 6, 9, 12]},
            {"id": "reducing_balance", "name": "SBI Flexipay Reducing Balance EMI", "type": "reducing_balance", "rate": 13.0, "pf_flat": 199, "pf_pct": 1.0, "doc_fee": 0, "tenures": [6, 12, 18, 24]}
        ]),
        "interest_rate_range": "11.5% to 14.5% p.a. Reducing Balance",
        "default_reducing_rate": 13.0,
        "default_flat_rate": 7.5,
        "processing_fee_policy": "1% of transaction amount or minimum ₹199 + 18% GST.",
        "processing_fee_flat": 199.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 0.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 0,
        "gst_treatment": "18% GST applicable on processing fee and monthly interest as mandated by Indian tax law.",
        "down_payment_policy": "0% for online credit card merchant transactions.",
        "no_cost_emi_conditions": "Merchant passes upfront discount matching interest charged. Customer pays ₹199 fee + GST.",
        "foreclosure_policy": "3% foreclosure fee on outstanding principal balance + GST for card loans; 0% for retail floating term loans.",
        "late_payment_charges": "Tiered slab charges up to ₹1,300 per default cycle as per SBI Card policy.",
        "refund_cancellation_policy": "Full refund within 45 days cancels future EMIs; processing fee non-refundable after 15 days.",
        "key_terms_json": json.dumps([
            "Transparent Key Fact Statement issued on loan confirmation.",
            "Competitive public sector interest rate linked to benchmark.",
            "Available on Amazon, Flipkart, Reliance Digital, and Croma."
        ]),
        "source_url": "https://www.sbicard.com/en/personal/benefits/merchant-emi.page",
        "source_doc_name": "SBI Card Merchant EMI MITC & Schedule of Charges",
        "publication_date": "2024-05-01",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "Axis Bank",
        "alias_keywords": "axis, axis bank, axis card emi",
        "entity_type": "Scheduled Commercial Bank",
        "official_website": "https://www.axisbank.com",
        "customer_care": "1860 419 5555",
        "grievance_portal": "https://www.axisbank.com/support/grievance-redressal",
        "grievance_officer_email": "nodal.officer@axisbank.com",
        "supported_schemes_json": json.dumps([
            {"id": "no_cost_emi", "name": "Axis Bank Instant No-Cost EMI", "type": "no_cost_emi", "rate": 14.0, "pf_flat": 199, "doc_fee": 0, "tenures": [3, 6, 9, 12]},
            {"id": "reducing_balance", "name": "Axis Standard Reducing Rate EMI", "type": "reducing_balance", "rate": 14.5, "pf_flat": 250, "pf_pct": 1.5, "doc_fee": 0, "tenures": [6, 12, 18, 24]}
        ]),
        "interest_rate_range": "13.5% to 15.5% p.a. Reducing Balance",
        "default_reducing_rate": 14.0,
        "default_flat_rate": 8.0,
        "processing_fee_policy": "Flat ₹199 + 18% GST (Total ₹234.82) on merchant EMI transactions.",
        "processing_fee_flat": 199.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 0.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 0,
        "gst_treatment": "18% GST charged on processing fee and on monthly interest components.",
        "down_payment_policy": "0% for credit card purchases; full amount converted into selected installment tenure.",
        "no_cost_emi_conditions": "Merchant gives price discount equal to the interest charge. Bank collects interest and 18% GST on interest.",
        "foreclosure_policy": "Foreclosure fee of 3% on principal balance + GST if pre-closed prior to maturity.",
        "late_payment_charges": "Fixed penal fee of ₹300 to ₹1,000 based on card statement outstanding balance.",
        "refund_cancellation_policy": "Merchant refund credited to card; cardholder must request EMI pre-closure through customer care.",
        "key_terms_json": json.dumps([
            "Credit card rewards points are forfeited on EMI transactions.",
            "Immediate SMS confirmation with total finance cost and KFS sent upon transaction."
        ]),
        "source_url": "https://www.axisbank.com/retail/cards/credit-card/emi-on-credit-card",
        "source_doc_name": "Axis Bank EMI Terms & Schedule of Charges",
        "publication_date": "2024-03-10",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "Tata Capital",
        "alias_keywords": "tata, tata capital, tccl",
        "entity_type": "NBFC - Investment and Credit Company (Upper Layer)",
        "official_website": "https://www.tatacapital.com",
        "customer_care": "1860 267 6060",
        "grievance_portal": "https://www.tatacapital.com/contact-us/customer-grievance.html",
        "grievance_officer_email": "grievance.redressal@tatacapital.com",
        "supported_schemes_json": json.dumps([
            {"id": "reducing_balance", "name": "Tata Capital Consumer Durable Loan", "type": "reducing_balance", "rate": 12.99, "pf_flat": 499, "pf_pct": 1.5, "doc_fee": 150, "tenures": [6, 12, 18, 24]},
            {"id": "no_cost_emi", "name": "Tata Capital Zero-Cost Subvention Scheme", "type": "no_cost_emi", "rate": 13.5, "pf_flat": 599, "doc_fee": 100, "tenures": [3, 6, 9, 12]}
        ]),
        "interest_rate_range": "11.99% to 16.5% p.a. Reducing Balance",
        "default_reducing_rate": 12.99,
        "default_flat_rate": 7.5,
        "processing_fee_policy": "₹499 to ₹999 flat or 1.5% of loan value + 18% GST.",
        "processing_fee_flat": 499.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 150.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 1,
        "gst_treatment": "18% GST strictly levied on processing fees, documentation charges, and upfront interest.",
        "down_payment_policy": "15% to 25% down payment standard at retail partner outlets (e.g. Croma).",
        "no_cost_emi_conditions": "Manufacturer/merchant subsidizes interest; customer pays documentation fee + GST.",
        "foreclosure_policy": "Nil foreclosure charges for individual retail floating rate loans per RBI directives.",
        "late_payment_charges": "Penal charge of ₹500 per NACH dishonour + 18% GST. No interest charged on penal charges.",
        "refund_cancellation_policy": "Cancellation permissible within 7 days of sanction prior to asset delivery.",
        "key_terms_json": json.dumps([
            "Physical/digital KYC verification required prior to loan disbursal.",
            "1 advance EMI collected at the point of sale in select promotional schemes."
        ]),
        "source_url": "https://www.tatacapital.com/consumer-durable-loans.html",
        "source_doc_name": "Tata Capital Retail Schedule of Charges & KFS Guide",
        "publication_date": "2024-03-15",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "IDFC FIRST Bank",
        "alias_keywords": "idfc, idfc first, easy buy emi",
        "entity_type": "Scheduled Commercial Bank",
        "official_website": "https://www.idfcfirstbank.com",
        "customer_care": "1800 10 888",
        "grievance_portal": "https://www.idfcfirstbank.com/support/grievance-redressal",
        "grievance_officer_email": "pno@idfcfirstbank.com",
        "supported_schemes_json": json.dumps([
            {"id": "no_cost_emi", "name": "Easy Buy Zero Down Payment No-Cost EMI", "type": "no_cost_emi", "rate": 14.0, "pf_flat": 499, "doc_fee": 99, "tenures": [3, 6, 9, 12, 18]},
            {"id": "reducing_balance", "name": "IDFC Standard Consumer Loan", "type": "reducing_balance", "rate": 13.5, "pf_flat": 499, "pf_pct": 1.0, "doc_fee": 150, "tenures": [6, 12, 18, 24]}
        ]),
        "interest_rate_range": "12.5% to 15.0% p.a. Reducing Balance",
        "default_reducing_rate": 13.5,
        "default_flat_rate": 7.8,
        "processing_fee_policy": "₹499 to ₹799 flat + 18% GST.",
        "processing_fee_flat": 499.0,
        "processing_fee_pct": 0.0,
        "documentation_charges": 99.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 0,
        "gst_treatment": "18% GST on all ancillary loan setup fees and interest components on zero-cost promotions.",
        "down_payment_policy": "0% down payment on Easy Buy consumer durables scheme.",
        "no_cost_emi_conditions": "Merchant pays interest subvention. Customer pays nominal setup fee + GST.",
        "foreclosure_policy": "Zero foreclosure charges on floating retail loans for individual borrowers.",
        "late_payment_charges": "Penal charge of ₹450 per bounced payment mandate + 18% GST.",
        "refund_cancellation_policy": "Product return automatically liquidates loan if confirmed by retailer within 14 days.",
        "key_terms_json": json.dumps([
            "Transparent digital approval via mobile number and PAN verification.",
            "No collateral or physical security required for consumer purchases."
        ]),
        "source_url": "https://www.idfcfirstbank.com/personal-banking/loans/consumer-durable-loan",
        "source_doc_name": "IDFC FIRST Bank Consumer Loan Schedule & Product Guide",
        "publication_date": "2024-04-01",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    },
    {
        "company_name": "Home Credit",
        "alias_keywords": "home credit, homecredit, hc",
        "entity_type": "NBFC - Non-Deposit Systemically Important",
        "official_website": "https://www.homecredit.co.in",
        "customer_care": "0124 662 8888",
        "grievance_portal": "https://www.homecredit.co.in/en/grievance-redressal",
        "grievance_officer_email": "grievanceofficer@homecredit.co.in",
        "supported_schemes_json": json.dumps([
            {"id": "flat", "name": "POS Flat Interest Retail Appliance Loan", "type": "flat", "rate": 12.0, "pf_flat": 500, "pf_pct": 2.5, "doc_fee": 250, "tenures": [6, 9, 12, 18]},
            {"id": "reducing_balance", "name": "Standard Reducing Balance Mobile Loan", "type": "reducing_balance", "rate": 22.0, "pf_flat": 500, "pf_pct": 2.0, "doc_fee": 200, "tenures": [6, 12, 18]}
        ]),
        "interest_rate_range": "12.0% Flat (~22% Reducing) to 32% p.a. Reducing Balance",
        "default_reducing_rate": 22.0,
        "default_flat_rate": 12.0,
        "processing_fee_policy": "2.0% to 3.0% of loan amount (minimum ₹500) + 18% GST.",
        "processing_fee_flat": 500.0,
        "processing_fee_pct": 2.5,
        "documentation_charges": 250.0,
        "convenience_fee": 0.0,
        "advance_emi_months": 1,
        "gst_treatment": "18% GST applicable on processing fee, documentation fee, and payment collection charges.",
        "down_payment_policy": "Mandatory 20% to 33% cash down payment at the physical counter.",
        "no_cost_emi_conditions": "Limited festive subvention schemes only; regular loans use flat or reducing interest.",
        "foreclosure_policy": "Foreclosure allowed after payment of minimum 3 EMIs with 3% pre-closure fee + GST.",
        "late_payment_charges": "Penal charge of ₹500 to ₹750 per default cycle + 18% GST.",
        "refund_cancellation_policy": "3-day cooling off period as per RBI Digital Lending regulations.",
        "key_terms_json": json.dumps([
            "Note: Flat interest rate of 12% is mathematically equivalent to ~22% Reducing Balance interest!",
            "1 advance EMI and mandatory physical down payment collected at store counter.",
            "Optional device insurance must be explicitly opted out if not needed."
        ]),
        "source_url": "https://www.homecredit.co.in/en/consumer-durable-loan",
        "source_doc_name": "Home Credit Schedule of Charges & In-Store KFS",
        "publication_date": "2024-02-15",
        "last_checked_date": "2024-11-01",
        "verification_status": "Verified Official"
    }
]

VERIFIED_RBI_RULES = [
    {
        "topic": "Key Fact Statement (KFS)",
        "rule_title": "Mandatory Key Fact Statement (KFS) for All Retail Loans",
        "circular_id": "RBI/2023-24/130 DOR.STR.REC.78/13.03.00/2023-24",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12660&Mode=0",
        "original_publication_date": "2024-04-15",
        "latest_amendment_date": "2024-04-15",
        "applicable_institutions": "All Commercial Banks, Small Finance Banks, Primary Urban Co-operatives, NBFCs, and Housing Finance Companies.",
        "applicable_loan_categories": "All Retail and MSME term loan products (Personal loans, Consumer durable EMIs, Vehicle loans, Mortgages).",
        "simple_explanation": "Lenders MUST provide a standardised, 1-page Key Fact Statement to every borrower before executing a loan agreement. It must explicitly state the all-inclusive Annual Percentage Rate (APR), repayment schedule, and every single fee without exception.",
        "important_conditions_json": json.dumps([
            "No fee or charge that is NOT mentioned in the KFS can be charged to the borrower at any stage of the loan.",
            "The KFS must contain a unique identifier code and validity period allowing the borrower reasonable time to review.",
            "Detailed amortization schedule showing opening balance, principal, interest, and closing balance must be included."
        ]),
        "what_it_protects_against": "Protects against sudden surprise deductions, disguised processing charges, and verbal fee promises that never appear in contract papers.",
        "applicability_warning": "Applies across all RBI-regulated entities without exemption. If a lender deducts a fee not in your KFS, it is illegal under this directive."
    },
    {
        "topic": "Annual Percentage Rate (APR)",
        "rule_title": "All-Inclusive Annual Percentage Rate (APR) Computation & Disclosure",
        "circular_id": "RBI/2023-24/130 (Harmonisation of KFS Guidelines)",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12660&Mode=0",
        "original_publication_date": "2024-04-15",
        "latest_amendment_date": "2024-04-15",
        "applicable_institutions": "All Scheduled Commercial Banks and NBFCs.",
        "applicable_loan_categories": "All Consumer, Retail, Digital, and Credit Card EMI Loans.",
        "simple_explanation": "Lenders cannot advertise misleading low headline interest rates. They must calculate and prominently display the APR, which combines the interest rate, processing fee, verification charges, insurance premiums (if mandatory), and documentation costs into a single annualized percentage.",
        "important_conditions_json": json.dumps([
            "APR must be computed using the internal rate of return (IRR) approach on actual cash flows.",
            "All non-interest costs (documentation, file charge, verification, upfront insurance) must be rolled into the APR calculation.",
            "Headline interest rates (e.g. '0.8% monthly flat') cannot be advertised without showing the true APR alongside."
        ]),
        "what_it_protects_against": "Stops lenders from advertising 'low 8% flat rate' which in reality costs ~15-16% on a reducing balance basis.",
        "applicability_warning": "Applies to all loan marketing materials, mobile app banners, sanction letters, and agreement documents."
    },
    {
        "topic": "Loan transparency",
        "rule_title": "Prohibition of Hidden Charges & 0% EMI Scheme Deceptions",
        "circular_id": "RBI/2013-14/292 DBOD.Dir.BC.No. 47/13.03.00/2013-14",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=8423&Mode=0",
        "original_publication_date": "2013-09-17",
        "latest_amendment_date": "2023-08-18",
        "applicable_institutions": "All Commercial Banks and Card-Issuing NBFCs.",
        "applicable_loan_categories": "Consumer Durable Loans, Credit Card EMIs, Online E-Commerce Subvention Schemes.",
        "simple_explanation": "In 0% EMI or No-Cost EMI schemes, banks are strictly prohibited from passing on hidden interest or disguising processing fees as discounts without full transparency. The merchant discount and bank interest must be clearly separated and disclosed.",
        "important_conditions_json": json.dumps([
            "Banks cannot levy hidden charges under the guise of 0% interest schemes.",
            "18% GST applicable on the interest component must be communicated to the customer in advance.",
            "Processing fees must be clearly stated as a separate line item and cannot be deducted secretly from the purchase price."
        ]),
        "what_it_protects_against": "Exposes hidden GST and processing fees in heavily promoted 'Zero-Cost' online shopping promotions.",
        "applicability_warning": "Applies to all bank tie-ups on e-commerce platforms (Amazon, Flipkart, etc.) and brick-and-mortar retail chains."
    },
    {
        "topic": "Digital lending",
        "rule_title": "Direct Loan Disbursement and Cooling-Off / Look-Up Period",
        "circular_id": "RBI/2022-23/111 DOR.CRE.REC.66/21.07.001/2022-23",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12382&Mode=0",
        "original_publication_date": "2022-09-02",
        "latest_amendment_date": "2023-04-13",
        "applicable_institutions": "All Regulated Entities (REs) including Commercial Banks, Co-operative Banks, and NBFCs.",
        "applicable_loan_categories": "App-Based Personal Loans, Buy-Now-Pay-Later (BNPL), Fintech Micro-Credits.",
        "simple_explanation": "In app-based or digital lending, loans must be disbursed directly from the regulated lender's bank account to the borrower without any third-party pool accounts. Borrowers have a guaranteed look-up period (cooling-off) during which they can exit the loan without penalty by paying principal plus proportionate interest.",
        "important_conditions_json": json.dumps([
            "Minimum cooling-off period of 3 days for loans with tenure >= 7 days; 1 day for shorter tenures.",
            "Third-party lending service providers (LSPs) cannot touch money flows or pool customer repayments.",
            "No pre-payment penalty can be levied during the cooling-off window."
        ]),
        "what_it_protects_against": "Prevents unauthorized loan-shark apps from locking users into predatory loans without an exit mechanism.",
        "applicability_warning": "Applies strictly to all digital and mobile app lending workflows in India."
    },
    {
        "topic": "Penal charges",
        "rule_title": "Fair Lending Practices: Penal Charges in Loan Accounts (No Penal Interest)",
        "circular_id": "RBI/2023-24/53 DoR.MCS.REC.28/01.01.001/2023-24",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12527&Mode=0",
        "original_publication_date": "2023-08-18",
        "latest_amendment_date": "2024-01-15",
        "applicable_institutions": "All Commercial Banks, NBFCs, Housing Finance Companies, EXIM Bank, NABARD, SIDBI.",
        "applicable_loan_categories": "All Retail, Individual, and Commercial Loans (Mandatory across all lenders).",
        "simple_explanation": "Lenders can NO LONGER charge 'penal interest' (interest added to the rate) on overdue loans. Penalties for delayed payment can ONLY be levied as fixed 'penal charges'. Lenders are strictly barred from compounding or capitalizing these charges into the principal loan balance.",
        "important_conditions_json": json.dumps([
            "Effective April 1, 2024 / July 1, 2024: No compounding of penal charges under any circumstances.",
            "Penal charges for individual borrowers must not exceed charges levied on non-individual borrowers.",
            "Lenders cannot earn revenue through extortionate penalty compounding."
        ]),
        "what_it_protects_against": "Stops compound penal interest debt spirals where a single missed EMI caused loan balances to balloon uncontrollably.",
        "applicability_warning": "Does NOT apply to credit cards (which follow separate master directions), but applies to all personal, consumer, and auto loans."
    },
    {
        "topic": "Loan repayment",
        "rule_title": "Strict Code of Conduct for Recovery Agents & Calling Hours",
        "circular_id": "RBI/2022-23/108 DOR.ORG.REC.65/21.04.158/2022-23",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12377&Mode=0",
        "original_publication_date": "2022-08-12",
        "latest_amendment_date": "2023-06-05",
        "applicable_institutions": "All Commercial Banks, NBFCs, and Asset Reconstruction Companies (ARCs).",
        "applicable_loan_categories": "All Retail, Credit Card, and Consumer Finance Facilities.",
        "simple_explanation": "Recovery agents and lenders are prohibited from contacting borrowers before 08:00 hrs and after 19:00 hrs. Harassment, verbal abuse, public shaming, sending inappropriate messages, or contacting borrower friends/relatives is strictly illegal and subject to severe regulatory penalties.",
        "important_conditions_json": json.dumps([
            "Calling hours strictly restricted to between 08:00 hrs and 19:00 hrs.",
            "Agents cannot enter borrower residence without authorization or use musclemen/intimidatory tactics.",
            "Lenders are directly and vicariously liable for any misconduct by their appointed recovery agents."
        ]),
        "what_it_protects_against": "Protects borrowers and their families from abusive recovery calls, late-night harassment, and unauthorized third-party contact.",
        "applicability_warning": "Applies universally across all lenders and outsourced agencies operating on their behalf in India."
    },
    {
        "topic": "Prepayment and foreclosure",
        "rule_title": "Zero Foreclosure & Prepayment Charges on Floating Rate Loans",
        "circular_id": "RBI/2014-15/60 DBOD.Dir.BC.No.110/13.03.00/2013-14 & DOR.CRE.REC.70/21.04.048/2023-24",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=8894&Mode=0",
        "original_publication_date": "2014-05-07",
        "latest_amendment_date": "2023-11-01",
        "applicable_institutions": "All Scheduled Commercial Banks and NBFCs.",
        "applicable_loan_categories": "All Floating-Rate Retail Loans to Individual Borrowers (Home loans, personal loans, retail credit).",
        "simple_explanation": "Lenders are NOT permitted to levy any foreclosure charges or pre-payment penalties on floating interest rate term loans sanctioned to individual borrowers, regardless of whether the loan is prepaid from own sources or balance transfer.",
        "important_conditions_json": json.dumps([
            "Applies strictly to individual borrowers (with or without co-obligants).",
            "Zero charge on both full foreclosure and partial prepayments.",
            "Lender cannot demand lock-in periods before allowing zero-penalty foreclosure on floating rate retail loans."
        ]),
        "what_it_protects_against": "Prevents banks from trapping consumers in expensive interest loans when better market rates are available elsewhere.",
        "applicability_warning": "Does NOT apply to loans with fixed interest rates or business loans taken in the name of corporate entities/proprietorships."
    },
    {
        "topic": "Customer grievance redressal",
        "rule_title": "RBI Integrated Ombudsman Scheme (RB-IOS, 2021)",
        "circular_id": "RBI/2021-22/126 CEPD.PR.No.1074/13.01.001/2021-22",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12197&Mode=0",
        "original_publication_date": "2021-11-12",
        "latest_amendment_date": "2023-12-08",
        "applicable_institutions": "All Commercial Banks, Regional Rural Banks, NBFCs with asset size >= ₹100 crore, and Payment System Participants.",
        "applicable_loan_categories": "All Banking, Lending, Credit Card, and Digital Payment Services.",
        "simple_explanation": "Customers have the legal right to escalate unaddressed grievances to the RBI Ombudsman for free. If the financial institution fails to respond within 30 days, or if the reply is unsatisfactory, the customer can file a complaint online at cms.rbi.org.in.",
        "important_conditions_json": json.dumps([
            "Completely free of cost to consumers with no advocate fees required.",
            "Ombudsman can award compensation up to ₹20 lakh for financial loss.",
            "Additional compensation up to ₹1 lakh can be awarded for harassment, loss of time, and mental agony."
        ]),
        "what_it_protects_against": "Empowers individual consumers against giant financial institutions with an independent, legally binding dispute resolution forum.",
        "applicability_warning": "Must first register a formal complaint with the lender's grievance officer and wait 30 days before filing on cms.rbi.org.in."
    },
    {
        "topic": "Customer data privacy",
        "rule_title": "Prohibition of Access to Phone Contacts, Gallery, and Call Logs",
        "circular_id": "RBI/2022-23/111 Section 6 (Data Privacy & Storage)",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12382&Mode=0",
        "original_publication_date": "2022-09-02",
        "latest_amendment_date": "2023-04-13",
        "applicable_institutions": "All Regulated Entities and their Digital Lending Apps (DLAs) / Lending Service Providers (LSPs).",
        "applicable_loan_categories": "All Digital Lending Apps on Google Play Store and iOS App Store.",
        "simple_explanation": "Digital lending applications are strictly barred from accessing mobile phone resources such as contact lists, SMS logs, camera roll, media gallery, and call logs. Lenders cannot store or share biometric data.",
        "important_conditions_json": json.dumps([
            "One-time access to camera or microphone is allowed ONLY for completing explicit KYC onboarding under customer consent.",
            "All borrower data must reside on servers physically located within India.",
            "Borrower has the right to deny consent and request deletion of personal information."
        ]),
        "what_it_protects_against": "Blocks black-hat loan apps from scraping family contacts, blackmailing borrowers, or misusing personal photographs.",
        "applicability_warning": "Mandatory for all lending apps. Any app requiring contacts permission violates RBI regulations."
    },
    {
        "topic": "Floating interest rate and EMI changes",
        "rule_title": "Reset of Floating Interest Rate on Equated Monthly Installments (EMI)",
        "circular_id": "RBI/2023-24/55 DOR.MCS.REC.32/01.01.003/2023-24",
        "official_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12529&Mode=0",
        "original_publication_date": "2023-08-18",
        "latest_amendment_date": "2023-12-22",
        "applicable_institutions": "All Commercial Banks and NBFCs.",
        "applicable_loan_categories": "All Personal and Retail Floating Rate Term Loans.",
        "simple_explanation": "Whenever benchmark interest rates change, lenders must clearly inform borrowers in advance. Borrowers MUST be offered the choice to switch to a fixed rate, increase the EMI amount, lengthen the tenure, or make a part-prepayment without punitive charges.",
        "important_conditions_json": json.dumps([
            "Lenders cannot unilaterally stretch loan tenures beyond the borrower's retirement age.",
            "Negative amortization (where interest exceeds EMI and grows principal) is strictly forbidden without borrower consent.",
            "Quarterly statements showing outstanding principal, remaining tenure, and revised APR must be provided."
        ]),
        "what_it_protects_against": "Prevents banks from silently extending a 20-year loan into a 35-year burden without the borrower ever knowing.",
        "applicability_warning": "Applies to all floating rate personal, consumer, and home loans."
    }
]

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Seed companies
        count_companies = db.query(CompanyPolicy).count()
        if count_companies == 0:
            print(f"Seeding {len(VERIFIED_COMPANIES)} verified finance companies...")
            for comp in VERIFIED_COMPANIES:
                record = CompanyPolicy(**comp)
                db.add(record)
            db.commit()
            print("Company policies seeded successfully.")
        else:
            print(f"{count_companies} company policies already exist.")

        # Seed RBI rules
        count_rules = db.query(RBIRule).count()
        if count_rules == 0:
            print(f"Seeding {len(VERIFIED_RBI_RULES)} authoritative RBI rules...")
            for r in VERIFIED_RBI_RULES:
                record = RBIRule(**r)
                db.add(record)
            db.commit()
            print("RBI rules seeded successfully.")
        else:
            print(f"{count_rules} RBI rules already exist.")

        # Seed ClearEMI 2.0 tables
        from seed_v2 import seed_v2_data
        seed_v2_data(db)
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
