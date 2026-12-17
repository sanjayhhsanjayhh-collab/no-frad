"""
ClearEMI 2.0 - Seed Data for Intelligent Finance Company & Credit Card Offer Engine.
Seeds product categories, finance companies, category-specific schemes, fee rules,
credit card issuers, variants, offers (active, expired, and verification-pending),
and official source audit records.
"""

import json
from sqlalchemy.orm import Session
from models import (
    ProductCategory, FinanceCompany, FinanceScheme, LenderFeeRule,
    CreditCardIssuer, CreditCardVariant, CreditCardOffer, OfferEligibilityRule,
    OfficialSource, VerificationHistory
)

PRODUCT_CATEGORIES_V2 = [
    {"slug": "mobile_phones", "name": "Mobile Phones", "description": "Smartphones and flagship mobile devices", "typical_tenure_range": "3 - 24 Months"},
    {"slug": "laptops_computers", "name": "Laptops", "description": "Laptops, desktops, and tablets", "typical_tenure_range": "6 - 24 Months"},
    {"slug": "televisions", "name": "Televisions", "description": "Smart TVs, OLED, QLED, and LED displays", "typical_tenure_range": "6 - 24 Months"},
    {"slug": "refrigerators", "name": "Refrigerators", "description": "Single door, double door, and side-by-side fridges", "typical_tenure_range": "6 - 18 Months"},
    {"slug": "washing_machines", "name": "Washing Machines", "description": "Front load and top load washing appliances", "typical_tenure_range": "6 - 18 Months"},
    {"slug": "home_appliances", "name": "Home Appliances", "description": "ACs, microwaves, water purifiers, and kitchen appliances", "typical_tenure_range": "3 - 18 Months"},
    {"slug": "electronics", "name": "Electronics", "description": "Cameras, audio systems, smartwatches, and gadgets", "typical_tenure_range": "3 - 18 Months"},
    {"slug": "furniture", "name": "Furniture", "description": "Sofas, beds, wardrobes, and modular furniture", "typical_tenure_range": "6 - 18 Months"},
    {"slug": "two_wheelers", "name": "Two-Wheelers", "description": "Scooters, motorcycles, and electric two-wheelers", "typical_tenure_range": "12 - 48 Months"},
    {"slug": "other_products", "name": "Other Products", "description": "General consumer products and lifestyle items", "typical_tenure_range": "3 - 24 Months"},
]

FINANCE_COMPANIES_V2 = [
    {
        "name": "Bajaj Finance",
        "code": "bajaj_finance",
        "verified_entity_name": "Bajaj Finance Limited",
        "rbi_category": "NBFC - Investment and Credit Company (Upper Layer)",
        "official_website": "https://www.bajajfinserv.in",
        "customer_care": "020 86980 10101",
        "grievance_email": "wecare@bajajfinserv.in",
        "grievance_portal": "https://www.bajajfinserv.in/reach-us",
        "schemes": [
            {
                "category_slug": "mobile_phones",
                "scheme_name": "Insta EMI Zero Down Payment No-Cost (Smartphones)",
                "interest_method": "no_cost_emi",
                "interest_rate_annual": 14.5,
                "min_down_payment_pct": 0.0,
                "min_down_payment_flat": 0.0,
                "tenures": [3, 6, 9, 12],
                "special_offers": "Merchant price subvention covers nominal interest for eligible Insta EMI cardholders.",
                "offer_validity": "2026-01-01 to 2027-03-31",
                "eligibility_conditions": "Valid Bajaj Finserv Insta EMI Network Card; minimum CIBIL 720.",
                "source_url": "https://www.bajajfinserv.in/no-cost-emi",
                "source_doc": "Bajaj Finserv Smartphone & Electronics No-Cost EMI Terms",
                "pf_pct": 0.0, "pf_flat": 750.0, "doc_fee": 118.0, "other_charges": 99.0, "other_label": "Network Convenience Fee",
                "verification_status": "Verified"
            },
            {
                "category_slug": "televisions",
                "scheme_name": "Consumer Durable Reducing-Balance Scheme (TV & Appliances)",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 13.5,
                "min_down_payment_pct": 10.0,
                "min_down_payment_flat": 1000.0,
                "tenures": [6, 9, 12, 18, 24],
                "special_offers": "Lower down payment tier for existing KYC-verified customers.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Minimum 10% down payment or ₹1,000 (whichever is higher).",
                "source_url": "https://www.bajajfinserv.in/consumer-durable-loan-interest-rates-and-charges",
                "source_doc": "Bajaj Finserv Consumer Durable Schedule of Charges",
                "pf_pct": 1.5, "pf_flat": 500.0, "doc_fee": 150.0, "other_charges": 0.0, "other_label": "Standard File Charges",
                "verification_status": "Verified"
            },
            {
                "category_slug": "two_wheelers",
                "scheme_name": "Bajaj Two-Wheeler Loan (Reducing Balance)",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 14.9,
                "min_down_payment_pct": 15.0,
                "min_down_payment_flat": 5000.0,
                "tenures": [12, 18, 24, 36, 48],
                "special_offers": "Hypothecation documentation included in disclosed file charge.",
                "offer_validity": "2026-01-01 to 2027-06-30",
                "eligibility_conditions": "Minimum 15% down payment; valid driving license & address proof.",
                "source_url": "https://www.bajajfinserv.in/two-wheeler-loan-interest-rates",
                "source_doc": "Bajaj Finance Two-Wheeler Finance Schedule",
                "pf_pct": 2.0, "pf_flat": 1000.0, "doc_fee": 500.0, "other_charges": 350.0, "other_label": "RTO Hypothecation / Stamp Charge",
                "verification_status": "Verified"
            },
            {
                "category_slug": "all",
                "scheme_name": "Standard Retail Consumer Loan",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 14.5,
                "min_down_payment_pct": 10.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 9, 12, 18, 24],
                "special_offers": "Standard retail financing across electronics, furniture, and appliances.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Minimum 10% down payment; PAN & Aadhaar e-KYC.",
                "source_url": "https://www.bajajfinserv.in/consumer-durable-loan-interest-rates-and-charges",
                "source_doc": "Bajaj Finserv Master Schedule of Charges",
                "pf_pct": 1.5, "pf_flat": 750.0, "doc_fee": 118.0, "other_charges": 99.0, "other_label": "Convenience Fee",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "HDFC Bank",
        "code": "hdfc_bank",
        "verified_entity_name": "HDFC Bank Limited",
        "rbi_category": "Scheduled Commercial Bank",
        "official_website": "https://www.hdfcbank.com",
        "customer_care": "1800 1600 / 1800 2600",
        "grievance_email": "grievance.redressal@hdfcbank.com",
        "grievance_portal": "https://www.hdfcbank.com/personal/need-help/grievance-redressal-digital",
        "schemes": [
            {
                "category_slug": "mobile_phones",
                "scheme_name": "HDFC Consumer Durable / EasyEMI (Mobiles & Laptops)",
                "interest_method": "no_cost_emi",
                "interest_rate_annual": 15.0,
                "min_down_payment_pct": 0.0,
                "min_down_payment_flat": 0.0,
                "tenures": [3, 6, 9, 12],
                "special_offers": "0% down payment on HDFC Debit/Credit EasyEMI; 18% GST applies on interest.",
                "offer_validity": "2026-01-01 to 2027-03-31",
                "eligibility_conditions": "Active HDFC Bank relationship or approved Consumer Durable line.",
                "source_url": "https://www.hdfcbank.com/personal/borrow/popular-loans/easyemi",
                "source_doc": "HDFC EasyEMI Terms & Schedule of Fees",
                "pf_pct": 0.0, "pf_flat": 199.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            },
            {
                "category_slug": "all",
                "scheme_name": "HDFC Standard Reducing Balance Consumer Loan",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 14.0,
                "min_down_payment_pct": 0.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 9, 12, 18, 24, 36],
                "special_offers": "Transparent reducing balance amortization.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Subject to credit eligibility and KYC.",
                "source_url": "https://www.hdfcbank.com/personal/borrow/popular-loans/easyemi/fees-and-charges",
                "source_doc": "HDFC Retail Schedule of Charges",
                "pf_pct": 1.0, "pf_flat": 299.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "ICICI Bank",
        "code": "icici_bank",
        "verified_entity_name": "ICICI Bank Limited",
        "rbi_category": "Scheduled Commercial Bank",
        "official_website": "https://www.icicibank.com",
        "customer_care": "1800 1080",
        "grievance_email": "headservicequality@icicibank.com",
        "grievance_portal": "https://www.icicibank.com/complaints/complaints.page",
        "schemes": [
            {
                "category_slug": "all",
                "scheme_name": "ICICI Cardless / Consumer Durable EMI",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 14.99,
                "min_down_payment_pct": 0.0,
                "min_down_payment_flat": 0.0,
                "tenures": [3, 6, 9, 12, 18, 24],
                "special_offers": "Instant digital approval via iMobile / registered mobile number.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Pre-approved ICICI Bank consumer finance limit.",
                "source_url": "https://www.icicibank.com/personal-banking/cards/credit-card/emi-on-credit-card",
                "source_doc": "ICICI Bank EMI MITC",
                "pf_pct": 1.5, "pf_flat": 199.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "SBI",
        "code": "sbi",
        "verified_entity_name": "State Bank of India",
        "rbi_category": "Public Sector Scheduled Commercial Bank",
        "official_website": "https://sbi.co.in",
        "customer_care": "1800 1234 / 1800 2100",
        "grievance_email": "customercare@sbi.co.in",
        "grievance_portal": "https://cms.sbi.co.in",
        "schemes": [
            {
                "category_slug": "all",
                "scheme_name": "SBI Consumer & Retail EBLR Linked Loan",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 12.5,
                "min_down_payment_pct": 10.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 12, 18, 24, 36],
                "special_offers": "Zero prepayment or foreclosure penalty on floating-rate individual loans.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "10% minimum margin; salary/bank statement verification.",
                "source_url": "https://sbi.co.in/web/personal-banking/loans/personal-loans",
                "source_doc": "SBI Fair Lending & Retail Charges Schedule",
                "pf_pct": 1.0, "pf_flat": 199.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            },
            {
                "category_slug": "two_wheelers",
                "scheme_name": "SBI Easy Ride Two-Wheeler Loan",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 11.75,
                "min_down_payment_pct": 15.0,
                "min_down_payment_flat": 0.0,
                "tenures": [12, 24, 36],
                "special_offers": "Low public sector bank interest rate.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "15% minimum margin; maximum loan up to ₹3,00,000.",
                "source_url": "https://sbi.co.in/web/personal-banking/loans/auto-loans/two-wheeler-loan",
                "source_doc": "SBI Easy Ride Product Disclosure",
                "pf_pct": 1.0, "pf_flat": 500.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "Axis Bank",
        "code": "axis_bank",
        "verified_entity_name": "Axis Bank Limited",
        "rbi_category": "Scheduled Commercial Bank",
        "official_website": "https://www.axisbank.com",
        "customer_care": "1860 419 5555",
        "grievance_email": "nodal.officer@axisbank.com",
        "grievance_portal": "https://www.axisbank.com/support/grievance-redressal",
        "schemes": [
            {
                "category_slug": "all",
                "scheme_name": "Axis Bank Retail Consumer EMI",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 14.0,
                "min_down_payment_pct": 0.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 9, 12, 18, 24],
                "special_offers": "No hidden documentation fees on digital checkout.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Axis Bank approved customer profile.",
                "source_url": "https://www.axisbank.com/retail/cards/credit-card/emi-on-credit-card",
                "source_doc": "Axis Bank Schedule of Charges",
                "pf_pct": 1.5, "pf_flat": 199.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "IDFC FIRST Bank",
        "code": "idfc_first_bank",
        "verified_entity_name": "IDFC FIRST Bank Limited",
        "rbi_category": "Scheduled Commercial Bank",
        "official_website": "https://www.idfcfirstbank.com",
        "customer_care": "1800 10 888",
        "grievance_email": "pno@idfcfirstbank.com",
        "grievance_portal": "https://www.idfcfirstbank.com/support/grievance-redressal",
        "schemes": [
            {
                "category_slug": "home_appliances",
                "scheme_name": "Easy Buy Zero Down Payment Consumer Durable EMI",
                "interest_method": "no_cost_emi",
                "interest_rate_annual": 14.0,
                "min_down_payment_pct": 0.0,
                "min_down_payment_flat": 0.0,
                "tenures": [3, 6, 9, 12, 18],
                "special_offers": "Zero down payment at partner appliance stores.",
                "offer_validity": "2026-01-01 to 2027-03-31",
                "eligibility_conditions": "Valid PAN and Aadhaar OTP authentication.",
                "source_url": "https://www.idfcfirstbank.com/personal-banking/loans/consumer-durable-loan",
                "source_doc": "IDFC FIRST Easy Buy Disclosure",
                "pf_pct": 0.0, "pf_flat": 499.0, "doc_fee": 99.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            },
            {
                "category_slug": "all",
                "scheme_name": "IDFC FIRST Standard Consumer Loan",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 13.5,
                "min_down_payment_pct": 10.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 12, 18, 24],
                "special_offers": "Zero foreclosure charge on floating rate term loans.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Minimum 10% down payment.",
                "source_url": "https://www.idfcfirstbank.com/personal-banking/loans/consumer-durable-loan",
                "source_doc": "IDFC FIRST Consumer Schedule",
                "pf_pct": 1.0, "pf_flat": 499.0, "doc_fee": 150.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "Kotak Mahindra Bank",
        "code": "kotak_mahindra_bank",
        "verified_entity_name": "Kotak Mahindra Bank Limited",
        "rbi_category": "Scheduled Commercial Bank",
        "official_website": "https://www.kotak.com",
        "customer_care": "1860 266 2666",
        "grievance_email": "service.bank@kotak.com",
        "grievance_portal": "https://www.kotak.com/en/customer-service/grievance-redressal.html",
        "schemes": [
            {
                "category_slug": "all",
                "scheme_name": "Kotak Consumer Durable & KayPay EMI",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 14.5,
                "min_down_payment_pct": 10.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 9, 12, 18, 24],
                "special_offers": "Digital KFS delivered via registered email before mandate.",
                "offer_validity": "Ongoing Standard Terms",
                "eligibility_conditions": "Minimum 10% down payment; Kotak KYC compliance.",
                "source_url": "https://www.kotak.com/en/personal-banking/loans/consumer-durable-loan.html",
                "source_doc": "Kotak Mahindra Bank Retail Schedule of Charges",
                "pf_pct": 1.5, "pf_flat": 299.0, "doc_fee": 99.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            },
            {
                "category_slug": "furniture",
                "scheme_name": "Kotak Custom Furniture Merchant Tie-up Scheme",
                "interest_method": "reducing_balance",
                "interest_rate_annual": None,  # Unverified intentionally to test missing rate safeguard!
                "min_down_payment_pct": None,
                "min_down_payment_flat": None,
                "tenures": [6, 12],
                "special_offers": "Dealer-specific offer terms.",
                "offer_validity": "Needs Verification",
                "eligibility_conditions": "Check with Kotak partner showroom.",
                "source_url": "https://www.kotak.com/en/personal-banking/loans.html",
                "source_doc": "Kotak Merchant Scheme Bulletin",
                "pf_pct": 0.0, "pf_flat": 0.0, "doc_fee": 0.0, "other_charges": 0.0, "other_label": "Unverified",
                "verification_status": "Unverified"
            }
        ]
    },
    {
        "name": "Home Credit",
        "code": "home_credit",
        "verified_entity_name": "Home Credit India Finance Private Limited",
        "rbi_category": "NBFC - Non-Deposit Systemically Important",
        "official_website": "https://www.homecredit.co.in",
        "customer_care": "0124 662 8888",
        "grievance_email": "grievanceofficer@homecredit.co.in",
        "grievance_portal": "https://www.homecredit.co.in/en/grievance-redressal",
        "schemes": [
            {
                "category_slug": "mobile_phones",
                "scheme_name": "Home Credit In-Store Flat Rate Appliance & Mobile Loan",
                "interest_method": "flat",
                "interest_rate_annual": 12.0,
                "min_down_payment_pct": 20.0,
                "min_down_payment_flat": 1500.0,
                "tenures": [6, 9, 12, 18],
                "special_offers": "Available without existing credit card history. Note: 12% flat rate equals ~22% reducing APR.",
                "offer_validity": "Ongoing Store Terms",
                "eligibility_conditions": "Mandatory minimum 20% down payment at store counter.",
                "source_url": "https://www.homecredit.co.in/en/consumer-durable-loan",
                "source_doc": "Home Credit POS Loan Schedule & KFS",
                "pf_pct": 2.5, "pf_flat": 500.0, "doc_fee": 250.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            },
            {
                "category_slug": "all",
                "scheme_name": "Home Credit Standard POS Reducing Loan",
                "interest_method": "reducing_balance",
                "interest_rate_annual": 22.0,
                "min_down_payment_pct": 20.0,
                "min_down_payment_flat": 0.0,
                "tenures": [6, 12, 18],
                "special_offers": "3-day RBI Digital Lending cooling-off period applies.",
                "offer_validity": "Ongoing Store Terms",
                "eligibility_conditions": "Minimum 20% down payment.",
                "source_url": "https://www.homecredit.co.in/en/consumer-durable-loan",
                "source_doc": "Home Credit Schedule of Charges",
                "pf_pct": 2.0, "pf_flat": 500.0, "doc_fee": 200.0, "other_charges": 0.0, "other_label": "None",
                "verification_status": "Verified"
            }
        ]
    }
]

CREDIT_CARD_ISSUERS_V2 = [
    {
        "name": "HDFC Bank",
        "code": "hdfc_card",
        "official_offers_url": "https://www.hdfcbank.com/personal/pay/cards/credit-cards/credit-card-offers",
        "default_emi_interest_rate": 15.0,
        "default_processing_fee": 199.0,
        "variants": [
            {"variant_category": "Regular credit card", "card_name": "HDFC Millennia / MoneyBack+ Credit Card"},
            {"variant_category": "Premium credit card", "card_name": "HDFC Infinia / Diners Club Black / Regalia Gold"},
            {"variant_category": "Shopping or co-branded card", "card_name": "Swiggy HDFC / Tata Neu Plus / Flipkart-Partner HDFC"},
            {"variant_category": "Other / Unknown", "card_name": "Other HDFC Bank Credit Card"}
        ],
        "offers": [
            {
                "variant_category": "all",
                "category_slug": "mobile_phones",
                "offer_title": "HDFC Electronics Instant Discount + No-Cost EMI (Smartphones)",
                "offer_type": "instant_discount",
                "instant_discount_pct": 10.0,
                "max_discount_amount": 4000.0,
                "cashback_pct": 0.0, "cashback_limit": 0.0,
                "min_transaction_value": 20000.0, "max_transaction_value": 250000.0,
                "emi_interest_rate": 15.0, "no_cost_emi_eligible": True, "processing_fee": 199.0,
                "tenures": [3, 6, 9],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-06-30",
                "eligible_products_merchants": "Authorized smartphone stores & verified e-commerce electronics partners",
                "excluded_card_types": "HDFC Commercial / Corporate Credit Cards",
                "other_conditions": "18% GST applies on processing fee (₹199) and monthly interest in No-Cost EMI.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.hdfcbank.com/personal/pay/cards/credit-cards/credit-card-offers",
                "source_document": "HDFC Bank Electronics Fest Offer T&C",
                "verification_status": "Verified"
            },
            {
                "variant_category": "Shopping or co-branded card",
                "category_slug": "all",
                "offer_title": "Co-Branded 5% Statement Cashback on Online Electronics & Appliances",
                "offer_type": "cashback",
                "instant_discount_pct": 0.0, "max_discount_amount": 0.0,
                "cashback_pct": 5.0, "cashback_limit": 2500.0,
                "min_transaction_value": 5000.0, "max_transaction_value": None,
                "emi_interest_rate": 15.0, "no_cost_emi_eligible": False, "processing_fee": 199.0,
                "tenures": [3, 6, 9, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-03-31",
                "eligible_products_merchants": "Partner e-commerce portals (non-EMI full swipe transactions only)",
                "excluded_card_types": "Corporate cards & EMI converted transactions (cashback inapplicable on EMI)",
                "other_conditions": "Cashback credited to card statement within 60 days, NOT an upfront instant discount.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.hdfcbank.com/personal/pay/cards/credit-cards",
                "source_document": "HDFC Co-Branded Cashback Terms",
                "verification_status": "Verified"
            },
            {
                "variant_category": "Regular credit card",
                "category_slug": "televisions",
                "offer_title": "Diwali Special TV Instant Discount (Expired Offer)",
                "offer_type": "instant_discount",
                "instant_discount_pct": 12.0, "max_discount_amount": 5000.0,
                "cashback_pct": 0.0, "cashback_limit": 0.0,
                "min_transaction_value": 25000.0, "max_transaction_value": None,
                "emi_interest_rate": 15.0, "no_cost_emi_eligible": True, "processing_fee": 199.0,
                "tenures": [6, 9],
                "offer_start_date": "2025-10-01", "offer_expiry_date": "2025-11-15",  # Intentionally expired!
                "eligible_products_merchants": "Select TV brands",
                "excluded_card_types": "Corporate Cards",
                "other_conditions": "Expired festive campaign.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.hdfcbank.com/personal/pay/cards/credit-cards/credit-card-offers",
                "source_document": "HDFC Festive Campaign Archive",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "ICICI Bank",
        "code": "icici_card",
        "official_offers_url": "https://www.icicibank.com/offers",
        "default_emi_interest_rate": 14.5,
        "default_processing_fee": 199.0,
        "variants": [
            {"variant_category": "Regular credit card", "card_name": "ICICI Platinum Chip / Coral Credit Card"},
            {"variant_category": "Premium credit card", "card_name": "ICICI Sapphiro / Emeralde Credit Card"},
            {"variant_category": "Shopping or co-branded card", "card_name": "Amazon Pay ICICI Bank Credit Card"},
            {"variant_category": "Other / Unknown", "card_name": "Other ICICI Bank Credit Card"}
        ],
        "offers": [
            {
                "variant_category": "Shopping or co-branded card",
                "category_slug": "all",
                "offer_title": "Amazon Pay ICICI 5% Unlimited Cashback (Prime Members)",
                "offer_type": "cashback",
                "instant_discount_pct": 0.0, "max_discount_amount": 0.0,
                "cashback_pct": 5.0, "cashback_limit": 10000.0,
                "min_transaction_value": 1000.0, "max_transaction_value": None,
                "emi_interest_rate": 14.5, "no_cost_emi_eligible": False, "processing_fee": 199.0,
                "tenures": [3, 6, 9, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-12-31",
                "eligible_products_merchants": "Amazon.in (Non-EMI full payment; 3% for non-Prime)",
                "excluded_card_types": "EMI purchases do not earn 5% Amazon Pay cashback",
                "other_conditions": "Credited as Amazon Pay balance after billing cycle; not an upfront discount.",
                "requires_merchant_confirmation": True,
                "official_offer_url": "https://www.icicibank.com/personal-banking/cards/credit-card/amazon-pay-credit-card",
                "source_document": "Amazon Pay ICICI Rewards & T&C",
                "verification_status": "Verified"
            },
            {
                "variant_category": "Regular credit card",
                "category_slug": "laptops_computers",
                "offer_title": "ICICI Instant 10% Discount on Laptops & Electronics",
                "offer_type": "instant_discount",
                "instant_discount_pct": 10.0, "max_discount_amount": 5000.0,
                "cashback_pct": 0.0, "cashback_limit": 0.0,
                "min_transaction_value": 30000.0, "max_transaction_value": None,
                "emi_interest_rate": 14.5, "no_cost_emi_eligible": True, "processing_fee": 199.0,
                "tenures": [3, 6, 9],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-03-31",
                "eligible_products_merchants": "Croma, Reliance Digital & Brand Portals",
                "excluded_card_types": "Amazon Pay ICICI card is excluded from instant bank discounts",
                "other_conditions": "Valid on ICICI Regular & Premium cards; excludes Amazon Pay co-branded card.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.icicibank.com/offers",
                "source_document": "ICICI Bank Retail Offers T&C",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "SBI Card",
        "code": "sbi_card",
        "official_offers_url": "https://www.sbicard.com/en/personal/offers.page",
        "default_emi_interest_rate": 13.5,
        "default_processing_fee": 199.0,
        "variants": [
            {"variant_category": "Regular credit card", "card_name": "SBI SimplySAVE / SimplyCLICK Credit Card"},
            {"variant_category": "Premium credit card", "card_name": "SBI Card ELITE / PRIME"},
            {"variant_category": "Shopping or co-branded card", "card_name": "Cashback SBI Card / Reliance SBI Card"},
            {"variant_category": "Other / Unknown", "card_name": "Other SBI Credit Card"}
        ],
        "offers": [
            {
                "variant_category": "Shopping or co-branded card",
                "category_slug": "all",
                "offer_title": "SBI Cashback Card 5% Online Spend Cashback",
                "offer_type": "cashback",
                "instant_discount_pct": 0.0, "max_discount_amount": 0.0,
                "cashback_pct": 5.0, "cashback_limit": 5000.0,
                "min_transaction_value": 100.0, "max_transaction_value": None,
                "emi_interest_rate": 13.5, "no_cost_emi_eligible": False, "processing_fee": 199.0,
                "tenures": [3, 6, 9, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-12-31",
                "eligible_products_merchants": "Online non-EMI merchant transactions (capped at ₹5,000/month)",
                "excluded_card_types": "Merchant EMI transactions & utility/jewelry spends",
                "other_conditions": "Credited post statement generation; ineligible on EMI conversion.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.sbicard.com/en/personal/credit-cards/rewards/cashback-sbi-card.page",
                "source_document": "Cashback SBI Card T&C",
                "verification_status": "Verified"
            },
            {
                "variant_category": "Regular credit card",
                "category_slug": "all",
                "offer_title": "SBI Card 10% Instant Discount + No-Cost EMI (Electronics & Appliances)",
                "offer_type": "instant_discount",
                "instant_discount_pct": 10.0, "max_discount_amount": 3500.0,
                "cashback_pct": 0.0, "cashback_limit": 0.0,
                "min_transaction_value": 15000.0, "max_transaction_value": None,
                "emi_interest_rate": 13.5, "no_cost_emi_eligible": True, "processing_fee": 199.0,
                "tenures": [3, 6, 9, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-06-30",
                "eligible_products_merchants": "Verified offline electronics chains & online marketplaces",
                "excluded_card_types": "Cashback SBI Card & Corporate Cards excluded from instant bank discounts",
                "other_conditions": "Processing fee ₹199 + 18% GST applies on Merchant EMI.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.sbicard.com/en/personal/offers.page",
                "source_document": "SBI Card Merchant EMI Offer Schedule",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "Axis Bank",
        "code": "axis_card",
        "official_offers_url": "https://www.axisbank.com/grab-deals",
        "default_emi_interest_rate": 14.0,
        "default_processing_fee": 199.0,
        "variants": [
            {"variant_category": "Regular credit card", "card_name": "Axis Bank MyZone / Neo Credit Card"},
            {"variant_category": "Premium credit card", "card_name": "Axis Bank Magnus / Atlas / Reserve"},
            {"variant_category": "Shopping or co-branded card", "card_name": "Flipkart Axis Bank / Airtel Axis Credit Card"},
            {"variant_category": "Other / Unknown", "card_name": "Other Axis Bank Credit Card"}
        ],
        "offers": [
            {
                "variant_category": "Shopping or co-branded card",
                "category_slug": "all",
                "offer_title": "Flipkart Axis 5% Unlimited Cashback on Flipkart Spends",
                "offer_type": "cashback",
                "instant_discount_pct": 0.0, "max_discount_amount": 0.0,
                "cashback_pct": 5.0, "cashback_limit": 10000.0,
                "min_transaction_value": 500.0, "max_transaction_value": None,
                "emi_interest_rate": 14.0, "no_cost_emi_eligible": False, "processing_fee": 199.0,
                "tenures": [3, 6, 9, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-06-30",
                "eligible_products_merchants": "Flipkart online store (non-EMI full swipe)",
                "excluded_card_types": "EMI transactions",
                "other_conditions": "Merchant-specific to Flipkart; confirm platform before relying on cashback.",
                "requires_merchant_confirmation": True,
                "official_offer_url": "https://www.axisbank.com/retail/cards/credit-card/flipkart-axisbank-credit-card",
                "source_document": "Flipkart Axis Bank Credit Card T&C",
                "verification_status": "Verified"
            },
            {
                "variant_category": "all",
                "category_slug": "home_appliances",
                "offer_title": "Axis Grab Deals 7.5% Instant Discount on Appliances",
                "offer_type": "instant_discount",
                "instant_discount_pct": 7.5, "max_discount_amount": 3000.0,
                "cashback_pct": 0.0, "cashback_limit": 0.0,
                "min_transaction_value": 12000.0, "max_transaction_value": None,
                "emi_interest_rate": 14.0, "no_cost_emi_eligible": True, "processing_fee": 199.0,
                "tenures": [3, 6, 9],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-03-31",
                "eligible_products_merchants": "Croma, Vijay Sales & partner appliance stores",
                "excluded_card_types": "Corporate & NRE cards",
                "other_conditions": "Valid on both full swipe and Merchant EMI.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.axisbank.com/grab-deals",
                "source_document": "Axis Bank Grab Deals Terms",
                "verification_status": "Verified"
            }
        ]
    },
    {
        "name": "Kotak Mahindra Bank",
        "code": "kotak_card",
        "official_offers_url": "https://www.kotak.com/en/personal-banking/cards/credit-cards/offers.html",
        "default_emi_interest_rate": 14.5,
        "default_processing_fee": 199.0,
        "variants": [
            {"variant_category": "Regular credit card", "card_name": "Kotak League / 811 DreamDifferent Credit Card"},
            {"variant_category": "Premium credit card", "card_name": "Kotak Privy League / Zen Signature"},
            {"variant_category": "Shopping or co-branded card", "card_name": "Kotak Myntra / Mojo Credit Card"},
            {"variant_category": "Other / Unknown", "card_name": "Other Kotak Credit Card"}
        ],
        "offers": [
            {
                "variant_category": "all",
                "category_slug": "all",
                "offer_title": "Kotak SmartEMI Instant 5% Discount (Min ₹15,000)",
                "offer_type": "instant_discount",
                "instant_discount_pct": 5.0, "max_discount_amount": 2500.0,
                "cashback_pct": 0.0, "cashback_limit": 0.0,
                "min_transaction_value": 15000.0, "max_transaction_value": None,
                "emi_interest_rate": 14.5, "no_cost_emi_eligible": True, "processing_fee": 199.0,
                "tenures": [3, 6, 9, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-03-31",
                "eligible_products_merchants": "Partner retail and online electronics merchants",
                "excluded_card_types": "Corporate cards",
                "other_conditions": "18% GST applies on ₹199 processing fee and EMI interest.",
                "requires_merchant_confirmation": False,
                "official_offer_url": "https://www.kotak.com/en/personal-banking/cards/credit-cards/offers.html",
                "source_document": "Kotak Credit Card EMI Offers T&C",
                "verification_status": "Verified"
            },
            {
                "variant_category": "Premium credit card",
                "category_slug": "two_wheelers",
                "offer_title": "Kotak Two-Wheeler Card Milestone Offer (Needs Verification)",
                "offer_type": "cashback",
                "instant_discount_pct": 0.0, "max_discount_amount": 0.0,
                "cashback_pct": 2.0, "cashback_limit": 2000.0,
                "min_transaction_value": 40000.0, "max_transaction_value": None,
                "emi_interest_rate": 14.5, "no_cost_emi_eligible": False, "processing_fee": 199.0,
                "tenures": [6, 12],
                "offer_start_date": "2026-01-01", "offer_expiry_date": "2027-03-31",
                "eligible_products_merchants": "Select dealerships accepting credit cards without MDR surcharge",
                "excluded_card_types": "Regular cards",
                "other_conditions": "Dealership MDR fee may apply.",
                "requires_merchant_confirmation": True,
                "official_offer_url": "https://www.kotak.com/en/personal-banking/cards/credit-cards/offers.html",
                "source_document": "Kotak Auto Partner Note",
                "verification_status": "Unverified"  # Intentionally unverified for Admin queue
            }
        ]
    },
    {
        "name": "Other Supported Issuers",
        "code": "other_card",
        "official_offers_url": "https://www.rbi.org.in",
        "default_emi_interest_rate": 15.0,
        "default_processing_fee": 199.0,
        "variants": [
            {"variant_category": "Regular credit card", "card_name": "Standard Visa / Mastercard / RuPay Credit Card"},
            {"variant_category": "Premium credit card", "card_name": "Premium / Signature / World Credit Card"},
            {"variant_category": "Shopping or co-branded card", "card_name": "Co-branded Retail Credit Card"},
            {"variant_category": "Other / Unknown", "card_name": "Other Credit Card"}
        ],
        "offers": []
    }
]


def seed_v2_data(db: Session):
    """Idempotently seed ClearEMI 2.0 product categories, finance companies, schemes, fee rules, and credit card offers."""
    for cat in PRODUCT_CATEGORIES_V2:
        existing_cat = db.query(ProductCategory).filter(ProductCategory.slug == cat["slug"]).first()
        if not existing_cat:
            db.add(ProductCategory(**cat))
        elif existing_cat.name != cat["name"]:
            existing_cat.name = cat["name"]
    db.commit()

    if db.query(FinanceCompany).count() == 0:
        for fc_data in FINANCE_COMPANIES_V2:
            fc = FinanceCompany(
                name=fc_data["name"],
                code=fc_data["code"],
                verified_entity_name=fc_data["verified_entity_name"],
                rbi_category=fc_data["rbi_category"],
                official_website=fc_data["official_website"],
                customer_care=fc_data["customer_care"],
                grievance_email=fc_data["grievance_email"],
                grievance_portal=fc_data["grievance_portal"],
                verification_status="Verified",
                last_verified_date="2026-11-15"
            )
            db.add(fc)
            db.flush()

            db.add(OfficialSource(
                entity_type="finance_company",
                entity_id=fc.id,
                title=f"{fc.name} Official Portal & Schedule of Charges",
                url=fc.official_website,
                document_ref=f"{fc.verified_entity_name} Master Disclosures",
                last_verified_date="2026-11-15",
                verification_status="Verified"
            ))

            for sch in fc_data["schemes"]:
                scheme = FinanceScheme(
                    company_id=fc.id,
                    category_slug=sch["category_slug"],
                    scheme_name=sch["scheme_name"],
                    interest_method=sch["interest_method"],
                    interest_rate_annual=sch["interest_rate_annual"],
                    min_down_payment_pct=sch["min_down_payment_pct"],
                    min_down_payment_flat=sch["min_down_payment_flat"],
                    available_tenures_json=json.dumps(sch["tenures"]),
                    special_offers=sch["special_offers"],
                    offer_validity=sch["offer_validity"],
                    eligibility_conditions=sch["eligibility_conditions"],
                    official_source_url=sch["source_url"],
                    source_document_ref=sch["source_doc"],
                    last_verified_date="2026-11-15",
                    verification_status=sch["verification_status"]
                )
                db.add(scheme)
                db.flush()

                fee_rule = LenderFeeRule(
                    company_id=fc.id,
                    scheme_id=scheme.id,
                    category_slug=sch["category_slug"],
                    processing_fee_pct=sch["pf_pct"],
                    processing_fee_flat=sch["pf_flat"],
                    gst_rate_pct=18.0,
                    documentation_fee=sch["doc_fee"],
                    other_disclosed_charges=sch["other_charges"],
                    other_charges_label=sch["other_label"],
                    is_verified=(sch["verification_status"] == "Verified"),
                    official_source_url=sch["source_url"],
                    last_verified_date="2026-11-15"
                )
                db.add(fee_rule)

                db.add(VerificationHistory(
                    entity_type="finance_scheme",
                    entity_id=scheme.id,
                    action="verified" if sch["verification_status"] == "Verified" else "marked_unverified",
                    changed_by="system_seed",
                    new_state=json.dumps({"scheme_name": scheme.scheme_name, "status": sch["verification_status"]}),
                    notes="Initial ClearEMI 2.0 verified lender catalog import."
                ))
        db.commit()
    else:
        # Ensure existing unverified Kotak furniture scheme reflects unavailable minimum down payment
        unverified_kotak = db.query(FinanceScheme).filter(
            FinanceScheme.scheme_name == "Kotak Custom Furniture Merchant Tie-up Scheme",
            FinanceScheme.verification_status == "Unverified"
        ).first()
        if unverified_kotak and unverified_kotak.min_down_payment_pct is not None:
            unverified_kotak.min_down_payment_pct = None
            unverified_kotak.min_down_payment_flat = None
            db.commit()

    if db.query(CreditCardIssuer).count() == 0:
        for iss_data in CREDIT_CARD_ISSUERS_V2:
            issuer = CreditCardIssuer(
                name=iss_data["name"],
                code=iss_data["code"],
                official_offers_url=iss_data["official_offers_url"],
                default_emi_interest_rate=iss_data["default_emi_interest_rate"],
                default_processing_fee=iss_data["default_processing_fee"],
                gst_rate_pct=18.0,
                verification_status="Verified",
                last_verified_date="2026-11-15"
            )
            db.add(issuer)
            db.flush()

            for v in iss_data["variants"]:
                db.add(CreditCardVariant(
                    issuer_id=issuer.id,
                    variant_category=v["variant_category"],
                    card_name=v["card_name"]
                ))

            for off in iss_data["offers"]:
                offer = CreditCardOffer(
                    issuer_id=issuer.id,
                    variant_category=off["variant_category"],
                    category_slug=off["category_slug"],
                    offer_title=off["offer_title"],
                    offer_type=off["offer_type"],
                    instant_discount_pct=off["instant_discount_pct"],
                    max_discount_amount=off["max_discount_amount"],
                    cashback_pct=off["cashback_pct"],
                    cashback_limit=off["cashback_limit"],
                    min_transaction_value=off["min_transaction_value"],
                    max_transaction_value=off["max_transaction_value"],
                    emi_interest_rate=off["emi_interest_rate"],
                    no_cost_emi_eligible=off["no_cost_emi_eligible"],
                    processing_fee=off["processing_fee"],
                    gst_rate_pct=18.0,
                    available_tenures_json=json.dumps(off["tenures"]),
                    offer_start_date=off["offer_start_date"],
                    offer_expiry_date=off["offer_expiry_date"],
                    eligible_products_merchants=off["eligible_products_merchants"],
                    excluded_card_types=off["excluded_card_types"],
                    other_conditions=off["other_conditions"],
                    requires_merchant_confirmation=off["requires_merchant_confirmation"],
                    official_offer_url=off["official_offer_url"],
                    source_document=off["source_document"],
                    last_verified_date="2026-11-15",
                    verification_status=off["verification_status"]
                )
                db.add(offer)
                db.flush()

                if off["min_transaction_value"] > 0:
                    db.add(OfferEligibilityRule(
                        offer_id=offer.id,
                        rule_type="min_amount",
                        rule_value=str(off["min_transaction_value"]),
                        description=f"Minimum transaction value ₹{off['min_transaction_value']:,.0f}"
                    ))
                if off["excluded_card_types"]:
                    db.add(OfferEligibilityRule(
                        offer_id=offer.id,
                        rule_type="excluded_variant",
                        rule_value=off["excluded_card_types"],
                        description=f"Exclusions: {off['excluded_card_types']}"
                    ))

                db.add(OfficialSource(
                    entity_type="credit_card_offer",
                    entity_id=offer.id,
                    title=off["offer_title"],
                    url=off["official_offer_url"],
                    document_ref=off["source_document"],
                    last_verified_date="2026-11-15",
                    verification_status=off["verification_status"]
                ))
        db.commit()
