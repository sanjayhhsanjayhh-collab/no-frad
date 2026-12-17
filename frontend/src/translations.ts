export type LanguageCode = 'en' | 'kn' | 'hi' | 'ta' | 'te';

export interface Translations {
  brand: string;
  tagline: string;
  brand_message: string;
  nav_home: string;
  nav_calculator: string;
  nav_read_bill: string;
  nav_policies_rbi: string;
  nav_finance_analysis: string;
  nav_credit_cards: string;
  nav_compare_options: string;
  nav_reports: string;
  hero_cta_main: string;
  hero_cta_secondary: string;
  hero_promise: string;
  hero_title: string;
  hero_subtitle: string;
  hero_btn_calc: string;
  hero_btn_upload: string;
  
  // Calculator
  calc_title: string;
  calc_subtitle: string;
  lbl_product_name: string;
  lbl_product_price: string;
  lbl_down_payment: string;
  lbl_tenure: string;
  lbl_months: string;
  lbl_years: string;
  lbl_select_company: string;
  lbl_select_scheme: string;
  btn_calculate: string;
  
  // Schemes
  scheme_reducing: string;
  scheme_flat: string;
  scheme_no_cost: string;
  scheme_zero_interest: string;
  scheme_merchant_subsidised: string;
  
  // Results
  res_product_price: string;
  res_down_payment: string;
  res_financed_amount: string;
  res_monthly_emi: string;
  res_total_interest: string;
  res_processing_fee: string;
  res_gst: string;
  res_other_charges: string;
  res_total_customer_payment: string;
  res_additional_amount: string;
  res_approx_apr: string;
  
  // AI Explains
  ai_explains_title: string;
  ai_sec_why: string;
  ai_sec_interest: string;
  ai_sec_additional: string;
  ai_sec_mandatory_optional: string;
  ai_sec_promo_impact: string;
  ai_sec_verification: string;
  ai_sec_citations: string;
  
  // Read Bill
  bill_title: string;
  bill_subtitle: string;
  upload_drag_drop: string;
  upload_supports: string;
  btn_upload_analyze: string;
  quick_sample_bills: string;
  sample_bajaj: string;
  sample_hdfc: string;
  sample_home_credit: string;
  
  // Sections
  sec_a_title: string;
  sec_b_title: string;
  sec_c_title: string;
  sec_d_title: string;
  sec_e_title: string;
  
  // Risk badges
  status_verified: string;
  status_attention: string;
  status_unauthorized: string;
  status_cannot_verify: string;
  
  // Actions
  btn_download_pdf: string;
  btn_view_extracted: string;
  btn_view_sources: string;
  
  // Feature 3
  tab_company_policies: string;
  tab_rbi_rules: string;
  search_company_placeholder: string;
  search_rbi_placeholder: string;
  official_source_label: string;
  last_checked_label: string;
  circular_no_label: string;
  applicable_institutions_label: string;
  applicable_categories_label: string;
}

export const TRANSLATION_MAP: Record<LanguageCode, Translations> = {
  en: {
    brand: "ClearEMI",
    tagline: "Every Rupee Explained. No Financial Surprises.",
    brand_message: "ClearEMI – Understand Before You Pay.",
    nav_home: "Home",
    nav_calculator: "Smart EMI Calculator",
    nav_read_bill: "Read Bill & Tell Facts",
    nav_policies_rbi: "Company Policies & RBI Rules",
    nav_finance_analysis: "Finance Company Analysis",
    nav_credit_cards: "Credit Card Offers",
    nav_compare_options: "Compare Payment Options",
    nav_reports: "Financial Reports",
    hero_cta_main: "Analyse My Finance Offer",
    hero_cta_secondary: "Compare EMI Options",
    hero_promise: "Select your finance company. Check your credit card offers. Discover every charge. Compare the complete cost.",
    hero_title: "Indian Consumer Finance Transparency Platform",
    hero_subtitle: "Verify your EMI, expose hidden insurance, decode processing fees, and audit finance statements against official lender policies and RBI regulations.",
    hero_btn_calc: "Calculate My EMI",
    hero_btn_upload: "Upload My Bill",
    
    calc_title: "Smart EMI Auto Calculator",
    calc_subtitle: "Deterministic mathematical breakdown with verified Indian lender policies and statutory GST computation.",
    lbl_product_name: "Product Name",
    lbl_product_price: "Product Price (₹)",
    lbl_down_payment: "Down Payment (₹)",
    lbl_tenure: "EMI Duration",
    lbl_months: "Months",
    lbl_years: "Years",
    lbl_select_company: "Select Finance Company",
    lbl_select_scheme: "Select Financing Scheme",
    btn_calculate: "Calculate My EMI",
    
    scheme_reducing: "Reducing-Balance Interest",
    scheme_flat: "Flat Interest Rate",
    scheme_no_cost: "No-Cost EMI (Subvention & Upfront Discount)",
    scheme_zero_interest: "Zero-Interest Promotional Scheme",
    scheme_merchant_subsidised: "Merchant-Subsidised EMI",
    
    res_product_price: "PRODUCT PRICE",
    res_down_payment: "DOWN PAYMENT",
    res_financed_amount: "FINANCED AMOUNT",
    res_monthly_emi: "MONTHLY EMI",
    res_total_interest: "TOTAL INTEREST",
    res_processing_fee: "PROCESSING FEE",
    res_gst: "GST (18%)",
    res_other_charges: "OTHER DISCLOSED CHARGES",
    res_total_customer_payment: "TOTAL CUSTOMER PAYMENT",
    res_additional_amount: "ADDITIONAL AMOUNT OVER CASH PRICE",
    res_approx_apr: "ESTIMATED ANNUAL PERCENTAGE RATE (APR)",
    
    ai_explains_title: "AI EXPLAINS YOUR EMI",
    ai_sec_why: "Why this EMI amount was calculated",
    ai_sec_interest: "What interest you are paying",
    ai_sec_additional: "Which additional charges apply",
    ai_sec_mandatory_optional: "Mandatory vs Optional charges under this scheme",
    ai_sec_promo_impact: "Whether a promotional offer changes the actual cost",
    ai_sec_verification: "What you should verify before accepting the offer",
    ai_sec_citations: "Official Source Links & Audit Trail",
    
    bill_title: "Read Bill & Tell Facts",
    bill_subtitle: "Upload your EMI bills, sanction letters, or credit card statements to extract all charges and detect hidden fees.",
    upload_drag_drop: "Drag & drop your finance document here, or click to browse",
    upload_supports: "Supports PDF, JPG, JPEG, PNG (multi-page document parsing)",
    btn_upload_analyze: "Analyze Bill & Tell Facts",
    quick_sample_bills: "Or test with an official sample bill:",
    sample_bajaj: "Sample Bajaj Finserv Consumer EMI Bill (Bundled Insurance)",
    sample_hdfc: "Sample HDFC No-Cost EMI Statement (18% GST on Interest)",
    sample_home_credit: "Sample Home Credit Bill (Flat Interest High APR)",
    
    sec_a_title: "A. ACTUAL BILL SUMMARY",
    sec_b_title: "B. CHARGE-BY-CHARGE ANALYSIS",
    sec_c_title: "C. EXTRA CHARGES & DISCREPANCIES",
    sec_d_title: "D. FRAUD & REGULATORY RISK CHECK",
    sec_e_title: "E. AI FINAL EXPLANATION",
    
    status_verified: "Verified",
    status_attention: "Needs attention",
    status_unauthorized: "Potentially unauthorized",
    status_cannot_verify: "Cannot verify",
    
    btn_download_pdf: "Download Official PDF Audit Report",
    btn_view_extracted: "View Extracted Bill Details",
    btn_view_sources: "View Official Source References",
    
    tab_company_policies: "Finance Company Policies",
    tab_rbi_rules: "RBI Rules & Regulations",
    search_company_placeholder: "Search finance company (e.g., Bajaj, HDFC, SBI, ICICI)...",
    search_rbi_placeholder: "Search RBI rules by topic (e.g., KFS, APR, Penal charges, Foreclosure)...",
    official_source_label: "Official Source URL",
    last_checked_label: "Last Verified Date",
    circular_no_label: "Official RBI Circular / Notification",
    applicable_institutions_label: "Applicable Institutions",
    applicable_categories_label: "Applicable Loan Categories"
  },
  
  hi: {
    brand: "ClearEMI",
    tagline: "हर रुपये का स्पष्ट हिसाब। कोई वित्तीय झटका नहीं।",
    brand_message: "ClearEMI – भुगतान करने से पहले समझें।",
    nav_home: "होम",
    nav_calculator: "स्मार्ट ईएमआई कैलकुलेटर",
    nav_read_bill: "बिल पढ़ें और तथ्य जानें",
    nav_policies_rbi: "कंपनी नीतियां और आरबीआई नियम",
    nav_finance_analysis: "फाइनेंस कंपनी विश्लेषण",
    nav_credit_cards: "क्रेडिट कार्ड ऑफ़र",
    nav_compare_options: "भुगतान विकल्प तुलना",
    nav_reports: "वित्तीय रिपोर्ट",
    hero_cta_main: "मेरा फाइनेंस ऑफर विश्लेषित करें",
    hero_cta_secondary: "ईएमआई विकल्पों की तुलना करें",
    hero_promise: "अपनी फाइनेंस कंपनी चुनें। क्रेडिट कार्ड ऑफ़र जांचें। हर शुल्क जानें। कुल लागत की तुलना करें।",
    hero_title: "भारतीय उपभोक्ता वित्त पारदर्शिता मंच",
    hero_subtitle: "अपनी ईएमआई सत्यापित करें, छिपे हुए बीमा शुल्क खोजें, प्रोसेसिंग फीस को डिकोड करें और आधिकारिक आरबीआई नियमों से मिलान करें।",
    hero_btn_calc: "ईएमआई कैलकुलेट करें",
    hero_btn_upload: "अपना बिल अपलोड करें",
    
    calc_title: "स्मार्ट ईएमआई ऑटो कैलकुलेटर",
    calc_subtitle: "सत्यापित भारतीय ऋणदाता नीतियों और 18% वैधानिक जीएसटी के साथ सटीक गणितीय गणना।",
    lbl_product_name: "उत्पाद का नाम",
    lbl_product_price: "उत्पाद की कीमत (₹)",
    lbl_down_payment: "डाउन पेमेंट (₹)",
    lbl_tenure: "ईएमआई अवधि",
    lbl_months: "महीने",
    lbl_years: "वर्ष",
    lbl_select_company: "फाइनेंस कंपनी चुनें",
    lbl_select_scheme: "फाइनेंसिंग स्कीम चुनें",
    btn_calculate: "ईएमआई की गणना करें",
    
    scheme_reducing: "घटते शेष पर ब्याज (Reducing Balance)",
    scheme_flat: "समतल ब्याज दर (Flat Rate)",
    scheme_no_cost: "नो-कॉस्ट ईएमआई (व्यापारी छूट और बैंक ब्याज)",
    scheme_zero_interest: "शून्य-ब्याज उत्सव योजना",
    scheme_merchant_subsidised: "व्यापारी-सब्सिडी प्राप्त ईएमआई",
    
    res_product_price: "उत्पाद मूल्य",
    res_down_payment: "डाउन पेमेंट",
    res_financed_amount: "ऋण राशि (प्रिंसिपल)",
    res_monthly_emi: "मासिक ईएमआई",
    res_total_interest: "कुल ब्याज",
    res_processing_fee: "प्रोसेसिंग शुल्क",
    res_gst: "जीएसटी (18%)",
    res_other_charges: "अन्य घोषित शुल्क",
    res_total_customer_payment: "ग्राहक द्वारा कुल भुगतान",
    res_additional_amount: "नकद मूल्य से अतिरिक्त भुगतान",
    res_approx_apr: "वार्षिक प्रतिशत दर (APR)",
    
    ai_explains_title: "एआई आपकी ईएमआई समझाता है",
    ai_sec_why: "यह ईएमआई राशि क्यों निर्धारित की गई",
    ai_sec_interest: "आप वास्तव में कितना ब्याज दे रहे हैं",
    ai_sec_additional: "कौन से अतिरिक्त शुल्क लागू हैं",
    ai_sec_mandatory_optional: "इस योजना में अनिवार्य बनाम वैकल्पिक शुल्क",
    ai_sec_promo_impact: "क्या प्रचार प्रस्ताव वास्तविक लागत को बदलता है",
    ai_sec_verification: "ऑफर स्वीकार करने से पहले क्या जांचें",
    ai_sec_citations: "आधिकारिक स्रोत लिंक और सत्यापन",
    
    bill_title: "बिल पढ़ें और तथ्य जानें",
    bill_subtitle: "छुपे हुए शुल्क और नियामक उल्लंघनों को पकड़ने के लिए अपने ईएमआई बिल या ऋण स्वीकृति पत्र अपलोड करें।",
    upload_drag_drop: "अपना वित्त दस्तावेज यहां खींचें और छोड़ें, या ब्राउज़ करें",
    upload_supports: "पीडीएफ, जेपीजी, पीएनजी समर्थित (बहु-पृष्ठ विश्लेषण)",
    btn_upload_analyze: "बिल का विश्लेषण करें और तथ्य जानें",
    quick_sample_bills: "या आधिकारिक नमूना बिल से आज़माएं:",
    sample_bajaj: "नमूना बजाज फिनसर्व ईएमआई बिल (छिपे हुए बीमा के साथ)",
    sample_hdfc: "नमूना एचडीएफसी नो-कॉस्ट ईएमआई स्टेटमेंट (ब्याज पर जीएसटी के साथ)",
    sample_home_credit: "नमूना होम क्रेडिट बिल (फ्लैट ब्याज दर के साथ)",
    
    sec_a_title: "क. वास्तविक बिल सारांश",
    sec_b_title: "ख. प्रत्येक शुल्क का विश्लेषण",
    sec_c_title: "ग. अतिरिक्त और अप्रत्याशित शुल्क",
    sec_d_title: "घ. धोखाधड़ी और नियामक जोखिम जांच",
    sec_e_title: "ङ. एआई अंतिम स्पष्टीकरण",
    
    status_verified: "सत्यापित (Verified)",
    status_attention: "ध्यान देने योग्य (Needs attention)",
    status_unauthorized: "संभावित रूप से अनधिकृत (Potentially unauthorized)",
    status_cannot_verify: "सत्यापित नहीं किया जा सकता",
    
    btn_download_pdf: "आधिकारिक पीडीएफ ऑडिट रिपोर्ट डाउनलोड करें",
    btn_view_extracted: "निकाले गए बिल विवरण देखें",
    btn_view_sources: "आधिकारिक संदर्भ लिंक देखें",
    
    tab_company_policies: "फाइनेंस कंपनी नीतियां",
    tab_rbi_rules: "आरबीआई नियम और दिशानिर्देश",
    search_company_placeholder: "फाइनेंस कंपनी खोजें (उदा. बजाज, एचडीएफसी, एसबीआई)...",
    search_rbi_placeholder: "विषय द्वारा आरबीआई नियम खोजें (केएफएस, एपीआर, दंड शुल्क)...",
    official_source_label: "आधिकारिक स्रोत यूआरएल",
    last_checked_label: "अंतिम सत्यापन तिथि",
    circular_no_label: "आरबीआई परिपत्र संख्या",
    applicable_institutions_label: "लागू वित्तीय संस्थान",
    applicable_categories_label: "लागू ऋण श्रेणियां"
  },

  kn: {
    brand: "ClearEMI",
    tagline: "ಪ್ರತಿ ರೂಪಾಯಿಯ ಸ್ಪಷ್ಟ ವಿವರ. ಯಾವುದೇ ಆರ್ಥಿಕ ಆಘಾತವಿಲ್ಲ.",
    brand_message: "ClearEMI – ಪಾವತಿಸುವ ಮುನ್ನ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ.",
    nav_home: "ಮುಖಪುಟ",
    nav_calculator: "ಸ್ಮಾರ್ಟ್ ಇಎಂಐ ಕ್ಯಾಲ್ಕುಲೇಟರ್",
    nav_read_bill: "ಬಿಲ್ ಓದಿ ಸತ್ಯ ತಿಳಿಯಿರಿ",
    nav_policies_rbi: "ಕಂಪನಿ ನೀತಿಗಳು ಮತ್ತು ಆರ್‌ಬಿಐ ನಿಯಮಗಳು",
    nav_finance_analysis: "ಹಣಕಾಸು ಕಂಪನಿ ವಿಶ್ಲೇಷಣೆ",
    nav_credit_cards: "ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ ಆಫರ್‌ಗಳು",
    nav_compare_options: "ಪಾವತಿ ಆಯ್ಕೆಗಳ ಹೋಲಿಕೆ",
    nav_reports: "ಹಣಕಾಸು ವರದಿಗಳು",
    hero_cta_main: "ನನ್ನ ಹಣಕಾಸು ಆಫರ್ ವಿಶ್ಲೇಷಿಸಿ",
    hero_cta_secondary: "ಇಎಂಐ ಆಯ್ಕೆಗಳನ್ನು ಹೋಲಿಸಿ",
    hero_promise: "ನಿಮ್ಮ ಹಣಕಾಸು ಕಂಪನಿಯನ್ನು ಆಯ್ಕೆಮಾಡಿ. ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ ಆಫರ್ ಪರಿಶೀಲಿಸಿ. ಪ್ರತಿ ಶುಲ್ಕವನ್ನು ತಿಳಿಯಿರಿ.",
    hero_title: "ಭಾರತೀಯ ಗ್ರಾಹಕ ಹಣಕಾಸು ಪಾರದರ್ಶಕತೆ ವೇದಿಕೆ",
    hero_subtitle: "ನಿಮ್ಮ ಇಎಂಐ ಪರಿಶೀಲಿಸಿ, ಗುಪ್ತ ವಿಮೆ ಶುಲ್ಕಗಳನ್ನು ಪತ್ತೆಹಚ್ಚಿ, ಪ್ರೊಸೆಸಿಂಗ್ ಶುಲ್ಕಗಳನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ ಮತ್ತು ಆರ್‌ಬಿಐ ನಿಯಮಗಳಿಗೆ ಹೋಲಿಸಿ.",
    hero_btn_calc: "ನನ್ನ ಇಎಂಐ ಲೆಕ್ಕಾಚಾರ ಮಾಡಿ",
    hero_btn_upload: "ನನ್ನ ಬಿಲ್ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
    
    calc_title: "ಸ್ಮಾರ್ಟ್ ಇಎಂಐ ಆಟೋ ಕ್ಯಾಲ್ಕುಲೇಟರ್",
    calc_subtitle: "ದೃಢೀಕರಿಸಿದ ಭಾರತೀಯ ಸಾಲದಾತರ ನೀತಿಗಳು ಮತ್ತು 18% ಜಿಎಸ್‌ಟಿ ಅನ್ವಯದೊಂದಿಗೆ ನಿಖರ ಗಣಿತ ಲೆಕ್ಕಾಚಾರ.",
    lbl_product_name: "ಉತ್ಪನ್ನದ ಹೆಸರು",
    lbl_product_price: "ಉತ್ಪನ್ನದ ಬೆಲೆ (₹)",
    lbl_down_payment: "ಡೌನ್ ಪೇಮೆಂಟ್ (₹)",
    lbl_tenure: "ಇಎಂಐ ಅವಧಿ",
    lbl_months: "ತಿಂಗಳುಗಳು",
    lbl_years: "ವರ್ಷಗಳು",
    lbl_select_company: "ಹಣಕಾಸು ಕಂಪನಿ ಆಯ್ಕೆಮಾಡಿ",
    lbl_select_scheme: "ಹಣಕಾಸು ಯೋಜನೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
    btn_calculate: "ಇಎಂಐ ಲೆಕ್ಕಾಚಾರ ಮಾಡಿ",
    
    scheme_reducing: "ಕಡಿಮೆಯಾಗುವ ಬಾಕಿ ಬಡ್ಡಿ (Reducing Balance)",
    scheme_flat: "ಫ್ಲಾಟ್ ಬಡ್ಡಿ ದರ (Flat Interest)",
    scheme_no_cost: "ನೋ-ಕಾಸ್ಟ್ ಇಎಂಐ (ವ್ಯಾಪಾರಿ ರಿಯಾಯಿತಿ ಯೋಜನೆ)",
    scheme_zero_interest: "ಶೂನ್ಯ ಬಡ್ಡಿ ಪ್ರಚಾರ ಯೋಜನೆ",
    scheme_merchant_subsidised: "ವ್ಯಾಪಾರಿ ಸಬ್ಸಿಡಿ ಇಎಂಐ",
    
    res_product_price: "ಉತ್ಪನ್ನ ಬೆಲೆ",
    res_down_payment: "ಡೌನ್ ಪೇಮೆಂಟ್",
    res_financed_amount: "ಸಾಲದ ಮೊತ್ತ (ಪ್ರಿನ್ಸಿಪಾಲ್)",
    res_monthly_emi: "ಮಾಸಿಕ ಇಎಂಐ",
    res_total_interest: "ಒಟ್ಟು ಬಡ್ಡಿ",
    res_processing_fee: "ಪ್ರೊಸೆಸಿಂಗ್ ಶುಲ್ಕ",
    res_gst: "ಜಿಎಸ್‌ಟಿ (18%)",
    res_other_charges: "ಇತರ ಬಹಿರಂಗ ಶುಲ್ಕಗಳು",
    res_total_customer_payment: "ಗ್ರಾಹಕರು ಪಾವತಿಸುವ ಒಟ್ಟು ಮೊತ್ತ",
    res_additional_amount: "ಮೂಲ ಬೆಲೆಗಿಂತ ಹೆಚ್ಚುವರಿ ಮೊತ್ತ",
    res_approx_apr: "ವಾರ್ಷಿಕ ಶೇಕಡಾವಾರು ದರ (APR)",
    
    ai_explains_title: "ಎಐ ನಿಮ್ಮ ಇಎಂಐ ವಿವರಿಸುತ್ತದೆ",
    ai_sec_why: "ಈ ಇಎಂಐ ಮೊತ್ತವನ್ನು ಏಕೆ ಲೆಕ್ಕಹಾಕಲಾಗಿದೆ",
    ai_sec_interest: "ನೀವು ಪಾವತಿಸುತ್ತಿರುವ ಬಡ್ಡಿ ಎಷ್ಟು",
    ai_sec_additional: "ಯಾವ ಹೆಚ್ಚುವರಿ ಶುಲ್ಕಗಳು ಅನ್ವಯಿಸುತ್ತವೆ",
    ai_sec_mandatory_optional: "ಕಡ್ಡಾಯ ಮತ್ತು ಐಚ್ಛಿಕ ಶುಲ್ಕಗಳ ವಿವರ",
    ai_sec_promo_impact: "ಆಫರ್ ವಾಸ್ತವ ವೆಚ್ಚವನ್ನು ಬದಲಾಯಿಸುತ್ತದೆಯೇ",
    ai_sec_verification: "ಸ್ವೀಕರಿಸುವ ಮೊದಲು ನೀವು ಏನು ಪರಿಶೀಲಿಸಬೇಕು",
    ai_sec_citations: "ಅಧಿಕೃತ ಮೂಲ ಲಿಂಕ್‌ಗಳು ಮತ್ತು ಪರಿಶೀಲನೆ",
    
    bill_title: "ಬಿಲ್ ಓದಿ ಸತ್ಯ ತಿಳಿಯಿರಿ",
    bill_subtitle: "ಗುಪ್ತ ಶುಲ್ಕಗಳನ್ನು ಪರಿಶೀಲಿಸಲು ನಿಮ್ಮ ಇಎಂಐ ಬಿಲ್‌ಗಳು ಅಥವಾ ಸಾಲ ಮಂಜೂರಾತಿ ಪತ್ರಗಳನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    upload_drag_drop: "ನಿಮ್ಮ ಹಣಕಾಸು ದಾಖಲೆಯನ್ನು ಇಲ್ಲಿಗೆ ಎಳೆಯಿರಿ ಅಥವಾ ಬ್ರೌಸ್ ಮಾಡಿ",
    upload_supports: "ಪಿಡಿಎಫ್, ಜೆಪಿಜಿ, ಪಿಎನ್‌ಜಿ ಬೆಂಬಲಿತವಾಗಿದೆ (ಬಹು ಪುಟಗಳ ಪರಿಶೀಲನೆ)",
    btn_upload_analyze: "ಬಿಲ್ ವಿಶ್ಲೇಷಿಸಿ ಸತ್ಯ ತಿಳಿಯಿರಿ",
    quick_sample_bills: "ಅಥವಾ ಮಾದರಿ ಬಿಲ್‌ನೊಂದಿಗೆ ಪರೀಕ್ಷಿಸಿ:",
    sample_bajaj: "ಬಜಾಜ್ ಫಿನ್‌ಸರ್ವ್ ಇಎಂಐ ಬಿಲ್ ಮಾದರಿ (ವಿಮೆ ಶುಲ್ಕದೊಂದಿಗೆ)",
    sample_hdfc: "ಎಚ್‌ಡಿಎಫ್‌ಸಿ ನೋ-ಕಾಸ್ಟ್ ಇಎಂಐ ಸ್ಟೇಟ್‌ಮೆಂಟ್ ಮಾದರಿ",
    sample_home_credit: "ಹೋಮ್ ಕ್ರೆಡಿಟ್ ಬಿಲ್ ಮಾದರಿ (ಫ್ಲಾಟ್ ಬಡ್ಡಿ ದರದೊಂದಿಗೆ)",
    
    sec_a_title: "ಎ. ವಾಸ್ತವಿಕ ಬಿಲ್ ಸಾರಾಂಶ",
    sec_b_title: "ಬಿ. ಶುಲ್ಕವಾರು ಆಳವಾದ ವಿಶ್ಲೇಷಣೆ",
    sec_c_title: "ಸಿ. ಹೆಚ್ಚುವರಿ ಮತ್ತು ಅನಿರೀಕ್ಷಿತ ಶುಲ್ಕಗಳು",
    sec_d_title: "ಡಿ. ವಂಚನೆ ಮತ್ತು ನಿಯಂತ್ರಣ ಅಪಾಯ ಪರಿಶೀಲನೆ",
    sec_e_title: "ಇ. ಎಐ ಅಂತಿಮ ವಿವರಣೆ",
    
    status_verified: "ಪರಿಶೀಲಿಸಲಾಗಿದೆ (Verified)",
    status_attention: "ಗಮನ ಅಗತ್ಯವಿದೆ (Needs attention)",
    status_unauthorized: "ಅನಧಿಕೃತವಾಗಿರಬಹುದು (Potentially unauthorized)",
    status_cannot_verify: "ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ",
    
    btn_download_pdf: "ಅಧಿಕೃತ ಪಿಡಿಎಫ್ ಆಡಿಟ್ ವರದಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
    btn_view_extracted: "ಹೊರತೆಗೆಯಲಾದ ಬಿಲ್ ವಿವರಗಳನ್ನು ವೀಕ್ಷಿಸಿ",
    btn_view_sources: "ಅಧಿಕೃತ ಮೂಲ ಉಲ್ಲೇಖಗಳನ್ನು ವೀಕ್ಷಿಸಿ",
    
    tab_company_policies: "ಹಣಕಾಸು ಕಂಪನಿ ನೀತಿಗಳು",
    tab_rbi_rules: "ಆರ್‌ಬಿಐ ನಿಯಮಗಳು ಮತ್ತು ನಿಬಂಧನೆಗಳು",
    search_company_placeholder: "ಕಂಪನಿ ಹುಡುಕಿ (ಉದಾ. ಬಜಾಜ್, ಎಚ್‌ಡಿಎಫ್‌ಸಿ, ಎಸ್‌ಬಿಐ)...",
    search_rbi_placeholder: "ವಿಷಯದ ಮೂಲಕ ಆರ್‌ಬಿಐ ನಿಯಮ ಹುಡುಕಿ (ಕೆಎಫ್‌ಎಸ್, ಎಪಿಆರ್, ದಂಡ)...",
    official_source_label: "ಅಧಿಕೃತ ಮೂಲ ಯುಆರ್‌ಎಲ್",
    last_checked_label: "ಕೊನೆಯ ಪರಿಶೀಲನೆ ದಿನಾಂಕ",
    circular_no_label: "ಆರ್‌ಬಿಐ ಸುತ್ತೋಲೆ ಸಂಖ್ಯೆ",
    applicable_institutions_label: "ಅನ್ವಯವಾಗುವ ಸಂಸ್ಥೆಗಳು",
    applicable_categories_label: "ಅನ್ವಯವಾಗುವ ಸಾಲ ವಿಭಾಗಗಳು"
  },

  ta: {
    brand: "ClearEMI",
    tagline: "ஒவ்வொரு ரூபாய்க்கும் தெளிவான விளக்கம். நிதி ஆச்சரியங்கள் இல்லை.",
    brand_message: "ClearEMI – செலுத்துவதற்கு முன் புரிந்து கொள்ளுங்கள்.",
    nav_home: "முகப்பு",
    nav_calculator: "ஸ்மார்ட் EMI கால்குலேட்டர்",
    nav_read_bill: "பில் படித்து உண்மைகளை அறியுங்கள்",
    nav_policies_rbi: "நிறுவனக் கொள்கைகள் & RBI விதிகள்",
    nav_finance_analysis: "நிதி நிறுவன பகுப்பாய்வு",
    nav_credit_cards: "கிரெடிட் கார்டு சலுகைகள்",
    nav_compare_options: "கட்டண விருப்பங்களை ஒப்பிடுக",
    nav_reports: "நிதி அறிக்கைகள்",
    hero_cta_main: "என் நிதிச் சலுகையை பகுப்பாய்வு செய்",
    hero_cta_secondary: "EMI விருப்பங்களை ஒப்பிடு",
    hero_promise: "உங்கள் நிதி நிறுவனத்தைத் தேர்ந்தெடுக்கவும். கிரெடிட் கார்டு சலுகைகளைச் சரிபார்க்கவும். முழுச் செலவையும் ஒப்பிடவும்.",
    hero_title: "இந்திய நுகர்வோர் நிதி வெளிப்படைத்தன்மை தளம்",
    hero_subtitle: "உங்கள் EMI-ஐ சரிபார்க்கவும், மறைக்கப்பட்ட காப்பீட்டுக் கட்டணங்களைக் கண்டறியவும், மற்றும் அதிகாரப்பூர்வ ரிசர்வ் வங்கி விதிகளுடன் ஒப்பிடவும்.",
    hero_btn_calc: "எனது EMI கணக்கிடு",
    hero_btn_upload: "பில் பதிவேற்றவும்",
    
    calc_title: "ஸ்மார்ட் EMI ஆட்டோ கால்குலேட்டர்",
    calc_subtitle: "சரிபார்க்கப்பட்ட இந்திய கடன் நிறுவனக் கொள்கைகள் மற்றும் 18% ஜிஎஸ்டி அடிப்படையிலான துல்லியமான கணக்கீடு.",
    lbl_product_name: "பொருளின் பெயர்",
    lbl_product_price: "பொருள் விலை (₹)",
    lbl_down_payment: "முன்பணம் (₹)",
    lbl_tenure: "EMI காலம்",
    lbl_months: "மாதங்கள்",
    lbl_years: "ஆண்டுகள்",
    lbl_select_company: "நிதி நிறுவனத்தைத் தேர்ந்தெடுக்கவும்",
    lbl_select_scheme: "நிதித் திட்டத்தைத் தேர்ந்தெடுக்கவும்",
    btn_calculate: "EMI கணக்கிடு",
    
    scheme_reducing: "குறைந்து வரும் அசல் வட்டி (Reducing Balance)",
    scheme_flat: "நிலையான வட்டி விகிதம் (Flat Rate)",
    scheme_no_cost: "நோ-காஸ்ட் EMI (வணிகர் தள்ளுபடி திட்டம்)",
    scheme_zero_interest: "பூஜ்ஜிய வட்டி விளம்பரத் திட்டம்",
    scheme_merchant_subsidised: "வணிகர் மானிய EMI",
    
    res_product_price: "பொருள் விலை",
    res_down_payment: "முன்பணம்",
    res_financed_amount: "கடன் அசல் தொகை",
    res_monthly_emi: "மாதாந்திர EMI",
    res_total_interest: "மொத்த வட்டி",
    res_processing_fee: "செயலாக்கக் கட்டணம்",
    res_gst: "ஜிஎஸ்டி (18%)",
    res_other_charges: "பிற வெளிப்படுத்தப்பட்ட கட்டணங்கள்",
    res_total_customer_payment: "வாடிக்கையாளர் செலுத்தும் மொத்தத் தொகை",
    res_additional_amount: "அசல் விலையை விட கூடுதல் தொகை",
    res_approx_apr: "ஆண்டு சதவீத விகிதம் (APR)",
    
    ai_explains_title: "AI உங்கள் EMI-ஐ விளக்குகிறது",
    ai_sec_why: "இந்த EMI தொகை ஏன் கணக்கிடப்பட்டது",
    ai_sec_interest: "நீங்கள் செலுத்தும் உண்மையான வட்டி என்ன",
    ai_sec_additional: "எந்த கூடுதல் கட்டணங்கள் பொருந்தும்",
    ai_sec_mandatory_optional: "கட்டாய மற்றும் விருப்பக் கட்டணங்கள்",
    ai_sec_promo_impact: "சலுகை உண்மையான செலவை மாற்றுகிறதா",
    ai_sec_verification: "ஏற்றுக்கொள்வதற்கு முன் நீங்கள் என்ன சரிபார்க்க வேண்டும்",
    ai_sec_citations: "அதிகாரப்பூர்வ ஆதார இணைப்புகள் மற்றும் சான்றுகள்",
    
    bill_title: "பில் படித்து உண்மைகளை அறியுங்கள்",
    bill_subtitle: "மறைக்கப்பட்ட கட்டணங்களை வெளிப்படுத்த உங்கள் EMI பில்கள் அல்லது கடன் அனுமதி கடிதங்களை பதிவேற்றவும்.",
    upload_drag_drop: "உங்கள் ஆவணத்தை இங்கே இழுத்து விடவும் அல்லது தேர்வு செய்யவும்",
    upload_supports: "PDF, JPG, PNG ஆதரிக்கப்படுகிறது (பல பக்க ஆவண வாசிப்பு)",
    btn_upload_analyze: "பில்லை பகுப்பாய்வு செய்து உண்மைகளை அறியவும்",
    quick_sample_bills: "அல்லது மாதிரி பில் மூலம் சோதிக்கவும்:",
    sample_bajaj: "பஜாஜ் ஃபின்சர்வ் EMI பில் மாதிரி (காப்பீட்டுடன்)",
    sample_hdfc: "HDFC நோ-காஸ்ட் EMI அறிக்கை மாதிரி (வட்டி ஜிஎஸ்டியுடன்)",
    sample_home_credit: "ஹோம் கிரெடிட் பில் மாதிரி (பிளாட் வட்டியுடன்)",
    
    sec_a_title: "அ. உண்மையான பில் சுருக்கம்",
    sec_b_title: "ஆ. கட்டணம் வாரியான விரிவான பகுப்பாய்வு",
    sec_c_title: "இ. கூடுதல் மற்றும் எதிர்பாராத கட்டணங்கள்",
    sec_d_title: "ஈ. மோசடி மற்றும் ஒழுங்குமுறை ஆபத்து சரிபார்ப்பு",
    sec_e_title: "உ. AI இறுதி விளக்கம்",
    
    status_verified: "சரிபார்க்கப்பட்டது (Verified)",
    status_attention: "கவனம் தேவை (Needs attention)",
    status_unauthorized: "அனுமதியற்றதாக இருக்கலாம் (Potentially unauthorized)",
    status_cannot_verify: "சரிபார்க்க முடியவில்லை",
    
    btn_download_pdf: "அதிகாரப்பூர்வ PDF தணிக்கை அறிக்கையைப் பதிவிறக்கவும்",
    btn_view_extracted: "பிரித்தெடுக்கப்பட்ட விவரங்களைப் பார்க்கவும்",
    btn_view_sources: "அதிகாரப்பூர்வ ஆதாரங்களைக் காண்க",
    
    tab_company_policies: "நிதி நிறுவனக் கொள்கைகள்",
    tab_rbi_rules: "ரிசர்வ் வங்கி (RBI) விதிகள்",
    search_company_placeholder: "நிதி நிறுவனத்தைத் தேடுங்கள் (பஜாஜ், HDFC, SBI)...",
    search_rbi_placeholder: "RBI விதிகளைத் தேடுங்கள் (KFS, APR, அபராதம்)...",
    official_source_label: "அதிகாரப்பூர்வ ஆதார இணையதளம்",
    last_checked_label: "கடைசி சரிபார்ப்பு தேதி",
    circular_no_label: "RBI சுற்றறிக்கை எண்",
    applicable_institutions_label: "பொருந்தும் நிறுவனங்கள்",
    applicable_categories_label: "பொருந்தும் கடன் பிரிவுகள்"
  },

  te: {
    brand: "ClearEMI",
    tagline: "ప్రతి రూపాయికి స్పష్టమైన వివరణ. ఆర్థిక ఆశ్చర్యాలు లేవు.",
    brand_message: "ClearEMI – చెల్లించే ముందు అర్థం చేసుకోండి.",
    nav_home: "హోమ్",
    nav_calculator: "స్మార్ట్ ఈఎంఐ కాలిక్యులేటర్",
    nav_read_bill: "బిల్ చదవండి వాస్తవాలు తెలుసుకోండి",
    nav_policies_rbi: "కంపెనీ విధానాలు & ఆర్బీఐ నిబంధనలు",
    nav_finance_analysis: "ఫైనాన్స్ కంపెనీ విశ్లేషణ",
    nav_credit_cards: "క్రెடிట్ కార్డ్ ఆఫర్లు",
    nav_compare_options: "చెల్లింపు ఎంపికలను పోల్చండి",
    nav_reports: "ఆర్థిక నివేదికలు",
    hero_cta_main: "నా ఫైనాన్స్ ఆఫర్‌ను విశ్లేషించండి",
    hero_cta_secondary: "EMI ఎంపికలను పోల్చండి",
    hero_promise: "మీ ఫైనాన్స్ కంపెనీని ఎంచుకోండి. క్రెடிట్ కార్డ్ ఆఫర్లను తనిఖీ చేయండి. పూర్తి ఖర్చును పోల్చండి.",
    hero_title: "భారతీయ వినియోగదారు ఆర్థిక పారదర్శకత వేదిక",
    hero_subtitle: "మీ ఈఎంఐని ధృవీకరించండి, దాచిన బీమా రుసుములను కనుగొనండి మరియు అధికారిక ఆర్బీఐ నిబంధనలతో పోల్చండి.",
    hero_btn_calc: "ఈఎంఐ లెక్కించండి",
    hero_btn_upload: "నా బిల్లును అప్‌లోడ్ చేయండి",
    
    calc_title: "స్మార్ట్ ఈఎంఐ ఆటో కాలిక్యులేటర్",
    calc_subtitle: "ధృవీకరించబడిన భారతీయ రుణదాత విధానాలు మరియు 18% జీఎస్టీ ఆధారంగా ఖచ్చితమైన గణిత గణన.",
    lbl_product_name: "ఉత్పత్తి పేరు",
    lbl_product_price: "ఉత్పత్తి ధర (₹)",
    lbl_down_payment: "డౌన్ పేమెంట్ (₹)",
    lbl_tenure: "ఈఎంఐ వ్యవధి",
    lbl_months: "నెలలు",
    lbl_years: "సంవత్సరాలు",
    lbl_select_company: "ఫైనాన్స్ కంపెనీని ఎంచుకోండి",
    lbl_select_scheme: "ఫైనాన్సింగ్ స్కీమ్‌ను ఎంచుకోండి",
    btn_calculate: "ఈఎంఐ లెక్కించండి",
    
    scheme_reducing: "తగ్గుతున్న బ్యాలెన్స్ వడ్డీ (Reducing Balance)",
    scheme_flat: "ఫ్లాట్ వడ్డీ రేటు (Flat Rate)",
    scheme_no_cost: "నో-కాస్ట్ ఈఎంఐ (వ్యాపారి తగ్గింపు పథకం)",
    scheme_zero_interest: "సున్నా-వడ్డీ పండుగ పథకం",
    scheme_merchant_subsidised: "వ్యాపారి రాయితీ ఈఎంఐ",
    
    res_product_price: "ఉత్పత్తి ధర",
    res_down_payment: "డౌన్ పేమెంట్",
    res_financed_amount: "రుణ అసలు మొత్తం",
    res_monthly_emi: "నెలవారీ ఈఎంఐ",
    res_total_interest: "మొత్తం వడ్డీ",
    res_processing_fee: "ప్రాసెసింగ్ రుసుము",
    res_gst: "జీఎస్టీ (18%)",
    res_other_charges: "ఇతర వెల్లడించిన ఛార్జీలు",
    res_total_customer_payment: "కస్టమర్ చెల్లించే మొత్తం",
    res_additional_amount: "నగదు ధర కంటే అదనపు మొత్తం",
    res_approx_apr: "వార్షిక శాతపు రేటు (APR)",
    
    ai_explains_title: "AI మీ ఈఎంఐని వివరిస్తుంది",
    ai_sec_why: "ఈ ఈఎంఐ మొత్తం ఎందుకు లెక్కించబడింది",
    ai_sec_interest: "మీరు చెల్లిస్తున్న అసలు వడ్డీ ఎంత",
    ai_sec_additional: "ఏ అదనపు రుసుములు వర్తిస్తాయి",
    ai_sec_mandatory_optional: "తప్పనిసరి మరియు ఐచ్ఛిక ఛార్జీల వివరాలు",
    ai_sec_promo_impact: "ఆఫర్ వాస్తవ ఖర్చును మారుస్తుందా",
    ai_sec_verification: "అంగీకరించే ముందు మీరు ఏమి ధృవీకరించాలి",
    ai_sec_citations: "అధికారిక మూల లింకులు మరియు వివరాలు",
    
    bill_title: "బిల్ చదవండి వాస్తవాలు తెలుసుకోండి",
    bill_subtitle: "దాగి ఉన్న ఛార్జీలను గుర్తించడానికి మీ ఈఎంఐ బిల్లులు లేదా లోన్ మంజూరు లేఖలను అప్‌లోడ్ చేయండి.",
    upload_drag_drop: "మీ ఆర్థిక పత్రాన్ని ఇక్కడకు లాగి వదలండి లేదా ఎంచుకోండి",
    upload_supports: "PDF, JPG, PNG మద్దతు ఉంది (బహుళ-పేజీల విశ్లేషణ)",
    btn_upload_analyze: "బిల్లును విశ్లేషించండి & వాస్తవాలు తెలుసుకోండి",
    quick_sample_bills: "లేదా నమూనా బిల్లుతో ప్రయత్నించండి:",
    sample_bajaj: "బజాజ్ ఫిన్‌సర్వ్ ఈఎంఐ బిల్ నమూనా (దాచిన బీమాతో)",
    sample_hdfc: "HDFC నో-కాస్ట్ ఈఎంఐ స్టేట్‌మెంట్ నమూనా (వడ్డీ జీఎస్టీతో)",
    sample_home_credit: "హోమ్ క్రెడిట్ బిల్ నమూనా (ఫ్లాట్ వడ్డీ రేటుతో)",
    
    sec_a_title: "ఎ. అసలు బిల్లు సారాంశం",
    sec_b_title: "బి. ఛార్జీల వారీగా సమగ్ర విశ్లేషణ",
    sec_c_title: "సి. అదనపు మరియు ఊహించని ఛార్జీలు",
    sec_d_title: "డి. మోసం మరియు నియంత్రణ ప్రమాద తనిఖీ",
    sec_e_title: "ఇ. AI తుది వివరణ",
    
    status_verified: "ధృవీకరించబడింది (Verified)",
    status_attention: "శ్రద్ధ అవసరం (Needs attention)",
    status_unauthorized: "అనధికారికమై ఉండవచ్చు (Potentially unauthorized)",
    status_cannot_verify: "ధృవీకరించడం సాధ్యం కాలేదు",
    
    btn_download_pdf: "అధికారిక PDF ఆడిట్ నివేదికను డౌన్‌లోడ్ చేయండి",
    btn_view_extracted: "సేకరించిన వివరాలను చూడండి",
    btn_view_sources: "అధికారిక మూలాలను చూడండి",
    
    tab_company_policies: "ఫైనాన్స్ కంపెనీ విధానాలు",
    tab_rbi_rules: "ఆర్బీఐ నిబంధనలు మరియు మార్గదర్శకాలు",
    search_company_placeholder: "ఫైనాన్స్ కంపెనీని శోధించండి (ఉదా. బజాజ్, HDFC, SBI)...",
    search_rbi_placeholder: "ఆర్బీఐ నిబంధనలను శోధించండి (KFS, APR, జరిమానాలు)...",
    official_source_label: "అధికారిక మూల యుఆర్‌ఎల్",
    last_checked_label: "చివరిగా ధృవీకరించిన తేదీ",
    circular_no_label: "ఆర్బీఐ సర్క్యులర్ సంఖ్య",
    applicable_institutions_label: "వర్తించే సంస్థలు",
    applicable_categories_label: "వర్తించే రుణ వర్గాలు"
  }
};
