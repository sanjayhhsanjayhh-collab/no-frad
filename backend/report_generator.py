"""
ClearEMI - PDF Report Generation Engine
Uses ReportLab to generate high-resolution, audit-grade financial transparency reports
with branding, tables, status badges, and official regulatory citations.
"""

import io
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable

def generate_bill_analysis_pdf(analysis_data: Dict[str, Any], filename: str = "ClearEMI_Audit_Report.pdf") -> bytes:
    """
    Generate an audit PDF report for an analyzed bill or loan statement.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom palette
    navy = colors.HexColor("#0B192C")
    blue = colors.HexColor("#1E3E62")
    accent_blue = colors.HexColor("#2563EB")
    light_bg = colors.HexColor("#F8FAFC")
    green = colors.HexColor("#10B981")
    amber = colors.HexColor("#F59E0B")
    red = colors.HexColor("#EF4444")
    gray = colors.HexColor("#64748B")

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        textColor=navy,
        fontName="Helvetica-Bold"
    )

    tagline_style = ParagraphStyle(
        "Tagline",
        parent=styles["Normal"],
        fontSize=10,
        leading=13,
        textColor=accent_blue,
        fontName="Helvetica-Bold"
    )

    h2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=16,
        textColor=blue,
        fontName="Helvetica-Bold",
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#1E293B")
    )

    bold_body = ParagraphStyle(
        "BoldBody",
        parent=body_style,
        fontName="Helvetica-Bold"
    )

    small_gray = ParagraphStyle(
        "SmallGray",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        textColor=gray
    )

    elements = []

    # 1. Header Banner
    header_data = [
        [
            Paragraph("<b>ClearEMI</b>", title_style),
            Paragraph("<b>OFFICIAL FINANCIAL AUDIT REPORT</b><br/><font color='#64748B'>Every Rupee Explained. No Financial Surprises.</font>", ParagraphStyle("RightH", parent=body_style, alignment=2))
        ]
    ]
    header_table = Table(header_data, colWidths=[200, 340])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(header_table)
    elements.append(HRFlowable(width="100%", thickness=1.5, color=accent_blue, spaceBefore=4, spaceAfter=14))

    # Summary data
    summary = analysis_data.get("actual_summary", {})
    lender = summary.get("detected_lender", "Unidentified Lender")
    product = summary.get("product_name", "Financed Item")
    status = analysis_data.get("fraud_risk_check", {}).get("overall_status", "Needs attention")

    # Meta banner
    status_color = green if status == "Verified" else (amber if status == "Needs attention" else red)
    meta_data = [
        [
            Paragraph(f"<b>Target Lender:</b> {lender}", body_style),
            Paragraph(f"<b>Product / Asset:</b> {product}", body_style),
            Paragraph(f"<b>Audit Status:</b> <font color='{status_color}'><b>{status.upper()}</b></font>", body_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[180, 180, 180])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_bg),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 12))

    # SECTION A: ACTUAL BILL SUMMARY
    elements.append(Paragraph("A. ACTUAL BILL SUMMARY", h2_style))
    p_price = summary.get("product_price", 0.0)
    p_dp = summary.get("down_payment", 0.0)
    p_fin = summary.get("financed_amount", 0.0)
    p_emi = summary.get("monthly_emi", 0.0)
    p_ten = summary.get("duration_months", 12)
    p_tot = summary.get("total_amount_payable", 0.0)
    p_int = summary.get("interest_amount", 0.0)

    summary_rows = [
        [Paragraph("<b>Financial Metric</b>", bold_body), Paragraph("<b>Billed Value</b>", bold_body), Paragraph("<b>Verification Note</b>", bold_body)],
        [Paragraph("Product Cash Price", body_style), Paragraph(f"₹{p_price:,.2f}", bold_body), Paragraph("Base invoice purchase price.", small_gray)],
        [Paragraph("Down Payment Paid", body_style), Paragraph(f"₹{p_dp:,.2f}", body_style), Paragraph("Initial cash or margin money paid upfront.", small_gray)],
        [Paragraph("Net Financed Principal", body_style), Paragraph(f"₹{p_fin:,.2f}", bold_body), Paragraph("Actual principal booked as loan balance.", small_gray)],
        [Paragraph("EMI Tenure / Duration", body_style), Paragraph(f"{p_ten} Months", body_style), Paragraph("Total contractual repayment tenure.", small_gray)],
        [Paragraph("Monthly EMI Installment", body_style), Paragraph(f"₹{p_emi:,.2f}", bold_body), Paragraph("Recurring monthly debit installment.", small_gray)],
        [Paragraph("Total Interest Payable", body_style), Paragraph(f"₹{p_int:,.2f}", body_style), Paragraph("Cumulative interest across all tenures.", small_gray)],
        [Paragraph("Total Amount Payable", bold_body), Paragraph(f"₹{p_tot:,.2f}", bold_body), Paragraph("Sum of all monthly installments.", small_gray)]
    ]
    t_summary = Table(summary_rows, colWidths=[180, 120, 240])
    t_summary.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), light_bg),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_summary)
    elements.append(Spacer(1, 12))

    # SECTION B: CHARGE-BY-CHARGE ANALYSIS
    elements.append(Paragraph("B. CHARGE-BY-CHARGE ANALYSIS", h2_style))
    charges = analysis_data.get("charge_analysis", [])
    charge_rows = [
        [Paragraph("<b>Charge Name</b>", bold_body), Paragraph("<b>Amount</b>", bold_body), Paragraph("<b>Reason / Policy Match</b>", bold_body), Paragraph("<b>Status</b>", bold_body)]
    ]
    for ch in charges:
        c_status = ch.get("status", "Verified")
        c_color = green if c_status == "Verified" else (amber if c_status == "Needs attention" else red)
        charge_rows.append([
            Paragraph(f"<b>{ch.get('charge_name')}</b>", body_style),
            Paragraph(f"₹{ch.get('amount', 0.0):,.2f}", body_style),
            Paragraph(f"{ch.get('why_added')}<br/><font color='#64748B'>Ref: {ch.get('policy_ref')}</font>", small_gray),
            Paragraph(f"<font color='{c_color}'><b>{c_status}</b></font>", small_gray)
        ])
    t_charges = Table(charge_rows, colWidths=[140, 80, 240, 80])
    t_charges.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), light_bg),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_charges)
    elements.append(Spacer(1, 12))

    # SECTION C: EXTRA CHARGES
    extra_charges = analysis_data.get("extra_charges", [])
    if extra_charges:
        elements.append(Paragraph("C. EXTRA / DISCREPANT CHARGES DETECTED", h2_style))
        for ec in extra_charges:
            elements.append(Paragraph(f"<b>• {ec.get('title')} (₹{ec.get('amount', 0.0):,.2f})</b>", bold_body))
            elements.append(Paragraph(f"{ec.get('explanation')}", body_style))
            elements.append(Paragraph(f"<font color='#64748B'>Evidence: {ec.get('evidence')}</font>", small_gray))
            elements.append(Spacer(1, 4))
        elements.append(Spacer(1, 8))

    # SECTION D: FRAUD AND RISK CHECK
    elements.append(Paragraph("D. FRAUD & REGULATORY RISK CLASSIFICATION", h2_style))
    findings = analysis_data.get("fraud_risk_check", {}).get("findings", [])
    finding_rows = [
        [Paragraph("<b>Audit Check</b>", bold_body), Paragraph("<b>Finding Detail</b>", bold_body), Paragraph("<b>Evidence / Regulatory Rule</b>", bold_body), Paragraph("<b>Classification</b>", bold_body)]
    ]
    for f in findings:
        f_status = f.get("status", "Verified")
        f_color = green if f_status == "Verified" else (amber if f_status == "Needs attention" else red)
        finding_rows.append([
            Paragraph(f.get("category", ""), bold_body),
            Paragraph(f.get("detail", ""), body_style),
            Paragraph(f.get("evidence", ""), small_gray),
            Paragraph(f"<font color='{f_color}'><b>{f_status}</b></font>", small_gray)
        ])
    t_findings = Table(finding_rows, colWidths=[120, 170, 170, 80])
    t_findings.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), light_bg),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_findings)
    elements.append(Spacer(1, 12))

    # SECTION E: AI FINAL EXPLANATION
    elements.append(Paragraph("E. AI FINAL EXPLANATION & ACTIONABLE RECOMMENDATIONS", h2_style))
    ai_exp = analysis_data.get("ai_final_explanation", {})
    elements.append(Paragraph(f"<b>What you were expected to pay:</b> {ai_exp.get('expected_to_pay', '')}", body_style))
    elements.append(Paragraph(f"<b>What you actually paid / committed:</b> {ai_exp.get('actually_paid', '')}", body_style))
    elements.append(Paragraph(f"<b>Extra charges summary:</b> {ai_exp.get('extra_charges_summary', '')}", body_style))
    elements.append(Spacer(1, 6))

    questions = ai_exp.get("what_to_ask_company", [])
    if questions:
        elements.append(Paragraph("<b>Recommended Questions to Ask Lender Before Accepting:</b>", bold_body))
        for q in questions:
            elements.append(Paragraph(f"• {q}", body_style))
        elements.append(Spacer(1, 6))

    complaint = ai_exp.get("official_complaint_channel", {})
    if complaint:
        elements.append(Paragraph("<b>Official Regulatory Escalation Channel:</b>", bold_body))
        elements.append(Paragraph(f"{complaint.get('authority')} | Portal: {complaint.get('portal')} | Toll-Free: {complaint.get('toll_free')}", small_gray))
        elements.append(Paragraph(f"Advisory: {complaint.get('advice')}", small_gray))

    elements.append(Spacer(1, 14))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E2E8F0"), spaceBefore=4, spaceAfter=8))
    elements.append(Paragraph("<b>ClearEMI Financial Transparency Platform</b> — Generated for consumer educational and audit purposes. Adheres to RBI Master Directions on Fair Lending Practices and KFS Harmonisation (2024).", small_gray))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def generate_complaint_pdf(draft_text: str, company_or_bank: str = "Financial Institution") -> bytes:
    """Generate a formal consumer complaint draft PDF ready for user submission."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=48,
        leftMargin=48,
        topMargin=48,
        bottomMargin=48,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CompTitle", parent=styles["Heading1"], fontSize=15, leading=19,
        textColor=colors.HexColor("#172033"), fontName="Helvetica-Bold"
    )
    sub_style = ParagraphStyle(
        "CompSub", parent=styles["Normal"], fontSize=8.5, leading=11,
        textColor=colors.HexColor("#64748B")
    )
    body_style = ParagraphStyle(
        "CompBody", parent=styles["Normal"], fontSize=10, leading=14,
        textColor=colors.HexColor("#172033")
    )

    elements = [
        Paragraph(f"<b>Consumer Grievance Draft – {company_or_bank}</b>", title_style),
        Paragraph("Prepared using ClearEMI – Every Rupee Explained (Draft for customer review & submission)", sub_style),
        HRFlowable(width="100%", thickness=1.2, color=colors.HexColor("#2563EB"), spaceBefore=6, spaceAfter=12),
    ]

    for line in (draft_text or "").splitlines():
        safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if not safe_line.strip():
            elements.append(Spacer(1, 6))
        else:
            elements.append(Paragraph(safe_line, body_style))

    elements.append(Spacer(1, 14))
    elements.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#E2E8F0")))
    elements.append(Paragraph("Note: This draft has NOT been submitted automatically. Please send it directly to the lender's Grievance Redressal Officer or escalate on https://cms.rbi.org.in after 30 days.", sub_style))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def _pdf_esc(val: Any) -> str:
    return str(val or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("₹", "Rs. ")


def _pdf_inr(val: Any) -> str:
    if val is None:
        return "Verification Required"
    try:
        return f"Rs. {float(val):,.2f}"
    except Exception:
        return _pdf_esc(val)


def generate_purchase_invoice_pdf(invoice_data: Dict[str, Any], comparison_data: Dict[str, Any] = None) -> bytes:
    """
    Generate the ClearEMI Estimated Purchase Cost Invoice PDF preserving Sections 1-6,
    EMI schedule summary, 10-question Shop Checklist, official sources, and disclaimer.
    Labeled strictly as 'Estimated Purchase Cost / Quotation', not a seller tax invoice.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=32,
        bottomMargin=32,
    )
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#172033")
    blue = colors.HexColor("#2563EB")
    green = colors.HexColor("#16A34A")
    light_bg = colors.HexColor("#F5F7FA")
    border_clr = colors.HexColor("#CBD5E1")
    gray = colors.HexColor("#64748B")

    title_style = ParagraphStyle("InvTitle", parent=styles["Heading1"], fontSize=17, leading=21, textColor=navy, fontName="Helvetica-Bold")
    sub_style = ParagraphStyle("InvSub", parent=styles["Normal"], fontSize=9, leading=12, textColor=blue, fontName="Helvetica-Bold")
    h2_style = ParagraphStyle("InvH2", parent=styles["Heading2"], fontSize=10.5, leading=14, textColor=navy, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("InvBody", parent=styles["Normal"], fontSize=8.5, leading=11, textColor=navy)
    bold_b = ParagraphStyle("InvBold", parent=body, fontName="Helvetica-Bold")
    right_b = ParagraphStyle("InvRight", parent=body, alignment=2)
    right_bold = ParagraphStyle("InvRightBold", parent=bold_b, alignment=2)
    small = ParagraphStyle("InvSmall", parent=styles["Normal"], fontSize=7.5, leading=10, textColor=gray)

    def _tbl(rows, widths=(340, 200)):
        t = Table(rows, colWidths=list(widths))
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), light_bg),
            ('BOX', (0, 0), (-1, -1), 0.6, border_clr),
            ('INNERGRID', (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        return t

    s1 = invoice_data.get("section_1_product_info", {})
    s2 = invoice_data.get("section_2_price_breakdown", {})
    s3 = invoice_data.get("section_3_finance_charges", {})
    s4 = invoice_data.get("section_4_emi_details", {})
    s5 = invoice_data.get("section_5_credit_card_details", {})
    s6 = invoice_data.get("section_6_final_summary", {})

    elements = [
        Paragraph("<b>ClearEMI</b> — Every Rupee Explained", title_style),
        Paragraph(f"CLEAREMI – ESTIMATED PURCHASE COST INVOICE ({_pdf_esc(invoice_data.get('document_label', 'Estimated Purchase Cost / Quotation'))})", sub_style),
        Spacer(1, 4),
        Paragraph(
            f"<b>Invoice Ref:</b> {_pdf_esc(invoice_data.get('invoice_ref', ''))} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Generated Date:</b> {_pdf_esc(invoice_data.get('generated_date', ''))} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Verification Status:</b> {_pdf_esc(invoice_data.get('verification_status', 'Provisional'))}",
            small,
        ),
        HRFlowable(width="100%", thickness=1.5, color=blue, spaceBefore=6, spaceAfter=8),
    ]

    # Section 1
    elements.append(Paragraph("SECTION 1 – PRODUCT INFORMATION", h2_style))
    elements.append(_tbl([
        [Paragraph("<b>Field</b>", bold_b), Paragraph("<b>Value</b>", bold_b)],
        [Paragraph("Product Name", body), Paragraph(_pdf_esc(s1.get("product_name")), body)],
        [Paragraph("Product Category", body), Paragraph(_pdf_esc(s1.get("product_category")), body)],
        [Paragraph("Product Price", body), Paragraph(_pdf_inr(s1.get("product_price")), bold_b)],
        [Paragraph("Finance Company", body), Paragraph(_pdf_esc(s1.get("finance_company")), body)],
        [Paragraph("Credit Card Availability", body), Paragraph(_pdf_esc(s1.get("credit_card_availability")), body)],
        [Paragraph("Selected Bank / Card", body), Paragraph(_pdf_esc(s1.get("selected_bank_card")), body)],
        [Paragraph("Selected Scheme", body), Paragraph(_pdf_esc(s1.get("selected_scheme")), body)],
    ], (200, 340)))

    # Section 2
    elements.append(Paragraph("SECTION 2 – PURCHASE PRICE BREAKDOWN", h2_style))
    s2_rows = [
        [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount</b>", right_bold)],
        [Paragraph("Original Product Price", body), Paragraph(_pdf_inr(s2.get("original_product_price")), right_b)],
    ]
    if s2.get("eligible_instant_discount", 0) > 0:
        s2_rows.append([Paragraph("Eligible Instant Discount", body), Paragraph(f"- {_pdf_inr(s2.get('eligible_instant_discount'))}", right_b)])
        s2_rows.append([Paragraph("Discounted Product Price", body), Paragraph(_pdf_inr(s2.get("discounted_product_price")), right_bold)])
    s2_rows.append([
        Paragraph(f"Minimum Down Payment ({s2.get('minimum_down_payment_pct') or 0}%)", body),
        Paragraph(_pdf_inr(s2.get("minimum_down_payment")), right_b),
    ])
    s2_rows.append([Paragraph("Selected Down Payment", body), Paragraph(_pdf_inr(s2.get("selected_down_payment")), right_b)])
    s2_rows.append([Paragraph("<b>Financed Amount</b>", bold_b), Paragraph(_pdf_inr(s2.get("financed_amount")), right_bold)])
    elements.append(_tbl(s2_rows, (360, 180)))
    if s2.get("price_tax_note"):
        elements.append(Paragraph(_pdf_esc(s2.get("price_tax_note")), small))

    # Section 3
    elements.append(Paragraph("SECTION 3 – FINANCE CHARGES", h2_style))
    if s3.get("calculation_available"):
        elements.append(_tbl([
            [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount / Value</b>", right_bold)],
            [Paragraph("Interest Rate", body), Paragraph(f"{s3.get('interest_rate', 0)}% p.a.", right_b)],
            [Paragraph("Interest Method", body), Paragraph(_pdf_esc(str(s3.get("interest_method", "")).replace("_", " ").title()), right_b)],
            [Paragraph("Loan Tenure", body), Paragraph(f"{s3.get('loan_tenure', 0)} Months", right_b)],
            [Paragraph("Total Interest", body), Paragraph(_pdf_inr(s3.get("total_interest")), right_b)],
            [Paragraph("Processing Fee", body), Paragraph(_pdf_inr(s3.get("processing_fee")), right_b)],
            [Paragraph("GST on Processing Fee & Interest", body), Paragraph(_pdf_inr(s3.get("gst_total")), right_b)],
            [Paragraph("Other Compulsory Lender Charges", body), Paragraph(_pdf_inr(s3.get("other_compulsory_lender_charges")), right_b)],
            [Paragraph("<b>Total Finance Charges</b>", bold_b), Paragraph(_pdf_inr(s3.get("total_finance_charges")), right_bold)],
        ], (360, 180)))
    else:
        elements.append(Paragraph("Finance charge calculation requires verification of minimum down payment / lender scheme details.", body))

    # Section 4
    elements.append(Paragraph("SECTION 4 – EMI DETAILS", h2_style))
    if s4.get("calculation_available"):
        elements.append(_tbl([
            [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount</b>", right_bold)],
            [Paragraph("Monthly EMI", body), Paragraph(_pdf_inr(s4.get("monthly_emi")), right_bold)],
            [Paragraph("Number of EMIs", body), Paragraph(f"{s4.get('number_of_emis', 0)} Months", right_b)],
            [Paragraph("Total EMI Repayment", body), Paragraph(_pdf_inr(s4.get("total_emi_repayment")), right_b)],
            [Paragraph("Down Payment", body), Paragraph(_pdf_inr(s4.get("down_payment")), right_b)],
            [Paragraph("<b>Total Customer Payment</b>", bold_b), Paragraph(_pdf_inr(s4.get("total_customer_payment")), right_bold)],
        ], (360, 180)))
        sched = s4.get("schedule_summary") or []
        if sched:
            elements.append(Spacer(1, 4))
            sched_rows = [[Paragraph("<b>Month</b>", bold_b), Paragraph("<b>EMI</b>", right_bold), Paragraph("<b>Principal</b>", right_bold), Paragraph("<b>Interest</b>", right_bold), Paragraph("<b>Closing Bal</b>", right_bold)]]
            for row in sched[:6]:
                sched_rows.append([
                    Paragraph(f"Month {row.get('month')}", small),
                    Paragraph(_pdf_inr(row.get('emi')), ParagraphStyle("sr1", parent=small, alignment=2)),
                    Paragraph(_pdf_inr(row.get('principal')), ParagraphStyle("sr2", parent=small, alignment=2)),
                    Paragraph(_pdf_inr(row.get('interest')), ParagraphStyle("sr3", parent=small, alignment=2)),
                    Paragraph(_pdf_inr(row.get('closing_balance')), ParagraphStyle("sr4", parent=small, alignment=2)),
                ])
            elements.append(_tbl(sched_rows, (80, 110, 115, 115, 120)))
    else:
        elements.append(Paragraph("EMI schedule unavailable until scheme details are verified.", body))

    # Section 5
    if s5.get("applicable"):
        elements.append(Paragraph("SECTION 5 – CREDIT CARD OFFER DETAILS", h2_style))
        elements.append(_tbl([
            [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount</b>", right_bold)],
            [Paragraph("Best Matched Card Option", body), Paragraph(_pdf_esc(s5.get("best_card_option")), right_b)],
            [Paragraph("Eligible Instant Discount", body), Paragraph(_pdf_inr(s5.get("eligible_instant_discount")), right_b)],
            [Paragraph("Qualifying Cashback (Post-Purchase)", body), Paragraph(_pdf_inr(s5.get("cashback")), right_b)],
            [Paragraph("Card EMI Interest", body), Paragraph(_pdf_inr(s5.get("emi_interest")), right_b)],
            [Paragraph("Card Processing Fee", body), Paragraph(_pdf_inr(s5.get("processing_fee")), right_b)],
            [Paragraph("GST & Taxes", body), Paragraph(_pdf_inr(s5.get("gst_and_taxes")), right_b)],
            [Paragraph("<b>Final Card Payment Cost</b>", bold_b), Paragraph(_pdf_inr(s5.get("final_card_payment_cost")), right_bold)],
        ], (320, 220)))

    # Section 6
    elements.append(Paragraph("SECTION 6 – FINAL COST SUMMARY", h2_style))
    elements.append(_tbl([
        [Paragraph("<b>Summary Metric</b>", bold_b), Paragraph("<b>Calculated Figure</b>", right_bold)],
        [Paragraph("Immediate Amount Required Before Visit", body), Paragraph(_pdf_inr(s6.get("immediate_amount_required")), right_bold)],
        [Paragraph("Down Payment Required", body), Paragraph(_pdf_inr(s6.get("down_payment_required")), right_b)],
        [Paragraph("Monthly EMI", body), Paragraph(_pdf_inr(s6.get("monthly_emi")), right_b)],
        [Paragraph("Total Interest", body), Paragraph(_pdf_inr(s6.get("total_interest")), right_b)],
        [Paragraph("Total Compulsory Additional Charges (PF + GST + Other)", body), Paragraph(_pdf_inr(s6.get("total_compulsory_charges")), right_b)],
        [Paragraph("Total Payment (Financing Plan)", body), Paragraph(_pdf_inr(s6.get("total_payment")), right_bold)],
        [Paragraph("Best Available Cashback (Separate Post-Purchase Benefit)", body), Paragraph(_pdf_inr(s6.get("best_available_cashback")), right_b)],
        [Paragraph("<b>Effective Final Cost (Selected Plan)</b>", bold_b), Paragraph(_pdf_inr(s6.get("effective_final_cost")), right_bold)],
        [Paragraph("Difference vs Regular Non-Financed Payment", body), Paragraph(_pdf_inr(s6.get("difference_compared_with_regular_payment")), right_b)],
        [Paragraph("<b>Lowest Effective Total Cost Option</b>", bold_b), Paragraph(f"{_pdf_esc(s6.get('lowest_effective_cost_option'))} ({_pdf_inr(s6.get('lowest_effective_cost_amount'))})", right_bold)],
    ], (320, 220)))

    # Section G - 10 Questions
    elements.append(Paragraph("YOUR EXPECTED PURCHASE COST – BEFORE VISITING THE SHOP", h2_style))
    for item in invoice_data.get("shop_checklist_10", []):
        elements.append(Paragraph(f"<b>{_pdf_esc(item.get('q'))}</b> {_pdf_esc(item.get('a'))}", body))

    # Official Sources
    if invoice_data.get("official_sources"):
        elements.append(Paragraph("OFFICIAL SOURCE REFERENCES", h2_style))
        for src in invoice_data["official_sources"]:
            elements.append(Paragraph(
                f"• {_pdf_esc(src.get('provider'))} — {_pdf_esc(src.get('title'))} (Verified: {_pdf_esc(src.get('last_verified_date'))}): {_pdf_esc(src.get('url'))}",
                small,
            ))

    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1, color=green))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f"<b>IMPORTANT DISCLAIMER:</b> {_pdf_esc(invoice_data.get('disclaimer'))}", small))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def generate_transparency_report_v2_pdf(report_data: Dict[str, Any]) -> bytes:
    """
    Generate the ClearEMI 2.0 Final Financial Transparency Report PDF (Sections A-H).
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0B192C")
    blue = colors.HexColor("#1E3E62")
    accent_blue = colors.HexColor("#2563EB")
    light_bg = colors.HexColor("#F8FAFC")
    gray = colors.HexColor("#64748B")

    title_style = ParagraphStyle("R2Title", parent=styles["Heading1"], fontSize=18, leading=22, textColor=navy, fontName="Helvetica-Bold")
    h2_style = ParagraphStyle("R2H2", parent=styles["Heading2"], fontSize=12, leading=15, textColor=blue, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle("R2Body", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.HexColor("#1E293B"))
    bold_body = ParagraphStyle("R2Bold", parent=body_style, fontName="Helvetica-Bold")
    small_gray = ParagraphStyle("R2Small", parent=styles["Normal"], fontSize=8, leading=10, textColor=gray)

    elements = [
        Paragraph("<b>ClearEMI 2.0 – Final Financial Transparency Report</b>", title_style),
        Paragraph("<font color='#2563EB'><b>Every Rupee Explained. Know the full cost before you sign the EMI.</b></font>", small_gray),
        HRFlowable(width="100%", thickness=1.5, color=accent_blue, spaceBefore=6, spaceAfter=10)
    ]

    sec_a = report_data.get("A_customer_product_info", {})
    sec_b = report_data.get("B_selected_finance_company", {})
    sec_c = report_data.get("C_credit_card_info", {})
    sec_d = report_data.get("D_charge_breakdown", {})
    sec_e = report_data.get("E_financial_calculations", {})
    sec_f = report_data.get("F_offer_comparison", {})
    sec_g = report_data.get("G_verification_report", {})
    sec_h = report_data.get("H_final_explanation", {})

    # A & B Summary
    elements.append(Paragraph("A. CUSTOMER PRODUCT & B. SELECTED FINANCE COMPANY", h2_style))
    ab_rows = [
        [Paragraph("<b>Product</b>", bold_body), Paragraph(f"{sec_a.get('product_name', '')} ({sec_a.get('product_category', '')})", body_style)],
        [Paragraph("<b>Product Cash Price</b>", bold_body), Paragraph(f"₹{sec_a.get('product_cash_price', 0):,.2f}", body_style)],
        [Paragraph("<b>Finance Company</b>", bold_body), Paragraph(f"{sec_b.get('company_name', 'None')} — {sec_b.get('scheme_name', '')}", body_style)],
        [Paragraph("<b>Interest / Method / Min DP</b>", bold_body), Paragraph(f"{sec_b.get('interest_rate', 'N/A')}% p.a. | {sec_b.get('interest_method', '')} | Min DP: ₹{sec_b.get('minimum_down_payment', 0):,.2f}", body_style)],
    ]
    t_ab = Table(ab_rows, colWidths=[160, 380])
    t_ab.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), light_bg),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_ab)

    # C. Credit Card Info
    elements.append(Paragraph("C. CREDIT CARD INFORMATION", h2_style))
    if sec_c.get("has_credit_card"):
        cards_str = ", ".join([f"{c.get('bank_name')} ({c.get('variant_category')})" for c in sec_c.get("cards", [])])
        elements.append(Paragraph(f"<b>Selected Cards:</b> {cards_str}", body_style))
        for off in sec_c.get("available_offers", []):
            elements.append(Paragraph(f"• {off.get('offer_title')} — <b>{off.get('eligibility_status')}</b>", small_gray))
    else:
        elements.append(Paragraph("Customer indicated no credit card for comparison.", body_style))

    # D & E. Charges & Calculations
    elements.append(Paragraph("D. CHARGE BREAKDOWN & E. FINANCIAL CALCULATIONS", h2_style))
    de_rows = [
        [Paragraph("<b>Financed Amount</b>", bold_body), Paragraph(f"₹{sec_e.get('financed_amount', 0):,.2f}", body_style),
         Paragraph("<b>Processing Fee</b>", bold_body), Paragraph(f"₹{sec_d.get('processing_fee', 0):,.2f}", body_style)],
        [Paragraph("<b>Monthly EMI</b>", bold_body), Paragraph(f"₹{sec_e.get('monthly_emi', 0):,.2f}", body_style),
         Paragraph("<b>GST (18%)</b>", bold_body), Paragraph(f"₹{sec_d.get('gst', 0):,.2f}", body_style)],
        [Paragraph("<b>Total Interest</b>", bold_body), Paragraph(f"₹{sec_e.get('total_interest', 0):,.2f}", body_style),
         Paragraph("<b>Dealer / Agent / Extra</b>", bold_body), Paragraph(f"₹{(sec_d.get('dealer_charges', 0) + sec_d.get('agent_charges', 0) + sec_d.get('other_additional_costs', 0)):,.2f}", body_style)],
        [Paragraph("<b>Total Customer Payment</b>", bold_body), Paragraph(f"<b>₹{sec_e.get('total_customer_payment', 0):,.2f}</b>", bold_body),
         Paragraph("<b>Additional Over Cash Price</b>", bold_body), Paragraph(f"₹{sec_e.get('additional_amount_over_cash_price', 0):,.2f}", body_style)],
    ]
    t_de = Table(de_rows, colWidths=[135, 135, 135, 135])
    t_de.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), light_bg),
        ('BACKGROUND', (2, 0), (2, -1), light_bg),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_de)

    # F. Offer Comparison
    elements.append(Paragraph("F. OFFER COMPARISON MATRIX", h2_style))
    comp_rows = [[
        Paragraph("<b>Payment Option</b>", bold_body),
        Paragraph("<b>Discount / Cashback</b>", bold_body),
        Paragraph("<b>Interest + Fees + GST</b>", bold_body),
        Paragraph("<b>Monthly EMI</b>", bold_body),
        Paragraph("<b>Net Total Cost</b>", bold_body),
    ]]
    for opt in sec_f.get("options", []):
        fees_int = opt.get("interest", 0) + opt.get("processing_fee", 0) + opt.get("gst", 0) + opt.get("other_lender_charges", 0) + opt.get("agent_dealer_charges", 0)
        comp_rows.append([
            Paragraph(opt.get("option_label", ""), small_gray),
            Paragraph(f"Disc: ₹{opt.get('discount', 0):,.0f}<br/>CB: ₹{opt.get('cashback', 0):,.0f}", small_gray),
            Paragraph(f"₹{fees_int:,.2f}", small_gray),
            Paragraph(f"₹{opt.get('monthly_emi', 0):,.2f}" if opt.get("monthly_emi", 0) > 0 else "Full Swipe", small_gray),
            Paragraph(f"<b>₹{opt.get('net_effective_cost', 0):,.2f}</b>", body_style),
        ])
    t_comp = Table(comp_rows, colWidths=[180, 90, 95, 80, 95])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), light_bg),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_comp)

    # G & H Verification & Final Explanation
    elements.append(Paragraph("G. VERIFICATION REPORT & H. FINAL EXPLANATION", h2_style))
    elements.append(Paragraph(f"<b>Recommendation:</b> {sec_h.get('summary_headline', '')}", body_style))
    for tk in sec_h.get("key_takeaways", []):
        elements.append(Paragraph(f"• {tk}", body_style))
    if sec_g.get("unverified_information"):
        elements.append(Paragraph("<b>Items Requiring Verification:</b>", bold_body))
        for u in sec_g["unverified_information"]:
            elements.append(Paragraph(f"• {u}", small_gray))
    if sec_g.get("official_source_links"):
        elements.append(Paragraph("<b>Official Source References:</b>", bold_body))
        for s in sec_g["official_source_links"][:6]:
            elements.append(Paragraph(f"• {s.get('title')} ({s.get('last_verified_date')}): {s.get('url')}", small_gray))

    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E2E8F0")))
    elements.append(Paragraph("ClearEMI 2.0 – Understand Before You Pay. Deterministic Decimal calculations with verified lender & RBI disclosures.", small_gray))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def generate_complaint_pdf(draft_text: str, company_or_bank: str = "Financial Institution") -> bytes:
    """Generate a formal consumer complaint draft PDF ready for user submission."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=48,
        leftMargin=48,
        topMargin=48,
        bottomMargin=48,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CompTitle", parent=styles["Heading1"], fontSize=15, leading=19,
        textColor=colors.HexColor("#172033"), fontName="Helvetica-Bold"
    )
    sub_style = ParagraphStyle(
        "CompSub", parent=styles["Normal"], fontSize=8.5, leading=11,
        textColor=colors.HexColor("#64748B")
    )
    body_style = ParagraphStyle(
        "CompBody", parent=styles["Normal"], fontSize=10, leading=14,
        textColor=colors.HexColor("#172033")
    )

    elements = [
        Paragraph(f"<b>Consumer Grievance Draft – {company_or_bank}</b>", title_style),
        Paragraph("Prepared using ClearEMI – Every Rupee Explained (Draft for customer review & submission)", sub_style),
        HRFlowable(width="100%", thickness=1.2, color=colors.HexColor("#2563EB"), spaceBefore=6, spaceAfter=12),
    ]

    for line in (draft_text or "").splitlines():
        safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if not safe_line.strip():
            elements.append(Spacer(1, 6))
        else:
            elements.append(Paragraph(safe_line, body_style))

    elements.append(Spacer(1, 14))
    elements.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#E2E8F0")))
    elements.append(Paragraph("Note: This draft has NOT been submitted automatically. Please send it directly to the lender's Grievance Redressal Officer or escalate on https://cms.rbi.org.in after 30 days.", sub_style))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def _pdf_esc(val: Any) -> str:
    return str(val or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("₹", "Rs. ")


def _pdf_inr(val: Any) -> str:
    if val is None:
        return "Verification Required"
    try:
        return f"Rs. {float(val):,.2f}"
    except Exception:
        return _pdf_esc(val)


def generate_purchase_invoice_pdf(invoice_data: Dict[str, Any], comparison_data: Dict[str, Any] = None) -> bytes:
    """
    Generate the ClearEMI Estimated Purchase Cost Invoice PDF preserving Sections 1-6,
    EMI schedule summary, 10-question Shop Checklist, official sources, and disclaimer.
    Labeled strictly as 'Estimated Purchase Cost / Quotation', not a seller tax invoice.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=32,
        bottomMargin=32,
    )
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#172033")
    blue = colors.HexColor("#2563EB")
    green = colors.HexColor("#16A34A")
    light_bg = colors.HexColor("#F5F7FA")
    border_clr = colors.HexColor("#CBD5E1")
    gray = colors.HexColor("#64748B")

    title_style = ParagraphStyle("InvTitle", parent=styles["Heading1"], fontSize=17, leading=21, textColor=navy, fontName="Helvetica-Bold")
    sub_style = ParagraphStyle("InvSub", parent=styles["Normal"], fontSize=9, leading=12, textColor=blue, fontName="Helvetica-Bold")
    h2_style = ParagraphStyle("InvH2", parent=styles["Heading2"], fontSize=10.5, leading=14, textColor=navy, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("InvBody", parent=styles["Normal"], fontSize=8.5, leading=11, textColor=navy)
    bold_b = ParagraphStyle("InvBold", parent=body, fontName="Helvetica-Bold")
    right_b = ParagraphStyle("InvRight", parent=body, alignment=2)
    right_bold = ParagraphStyle("InvRightBold", parent=bold_b, alignment=2)
    small = ParagraphStyle("InvSmall", parent=styles["Normal"], fontSize=7.5, leading=10, textColor=gray)

    def _tbl(rows, widths=(340, 200)):
        t = Table(rows, colWidths=list(widths))
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), light_bg),
            ('BOX', (0, 0), (-1, -1), 0.6, border_clr),
            ('INNERGRID', (0, 0), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        return t

    s1 = invoice_data.get("section_1_product_info", {})
    s2 = invoice_data.get("section_2_price_breakdown", {})
    s3 = invoice_data.get("section_3_finance_charges", {})
    s4 = invoice_data.get("section_4_emi_details", {})
    s5 = invoice_data.get("section_5_credit_card_details", {})
    s6 = invoice_data.get("section_6_final_summary", {})

    elements = [
        Paragraph("<b>ClearEMI</b> — Every Rupee Explained", title_style),
        Paragraph(f"CLEAREMI – ESTIMATED PURCHASE COST INVOICE ({_pdf_esc(invoice_data.get('document_label', 'Estimated Purchase Cost / Quotation'))})", sub_style),
        Spacer(1, 4),
        Paragraph(
            f"<b>Invoice Ref:</b> {_pdf_esc(invoice_data.get('invoice_ref', ''))} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Generated Date:</b> {_pdf_esc(invoice_data.get('generated_date', ''))} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Verification Status:</b> {_pdf_esc(invoice_data.get('verification_status', 'Provisional'))}",
            small,
        ),
        HRFlowable(width="100%", thickness=1.5, color=blue, spaceBefore=6, spaceAfter=8),
    ]

    # Section 1
    elements.append(Paragraph("SECTION 1 – PRODUCT INFORMATION", h2_style))
    elements.append(_tbl([
        [Paragraph("<b>Field</b>", bold_b), Paragraph("<b>Value</b>", bold_b)],
        [Paragraph("Product Name", body), Paragraph(_pdf_esc(s1.get("product_name")), body)],
        [Paragraph("Product Category", body), Paragraph(_pdf_esc(s1.get("product_category")), body)],
        [Paragraph("Product Price", body), Paragraph(_pdf_inr(s1.get("product_price")), bold_b)],
        [Paragraph("Finance Company", body), Paragraph(_pdf_esc(s1.get("finance_company")), body)],
        [Paragraph("Credit Card Availability", body), Paragraph(_pdf_esc(s1.get("credit_card_availability")), body)],
        [Paragraph("Selected Bank / Card", body), Paragraph(_pdf_esc(s1.get("selected_bank_card")), body)],
        [Paragraph("Selected Scheme", body), Paragraph(_pdf_esc(s1.get("selected_scheme")), body)],
    ], (200, 340)))

    # Section 2
    elements.append(Paragraph("SECTION 2 – PURCHASE PRICE BREAKDOWN", h2_style))
    s2_rows = [
        [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount</b>", right_bold)],
        [Paragraph("Original Product Price", body), Paragraph(_pdf_inr(s2.get("original_product_price")), right_b)],
    ]
    if s2.get("eligible_instant_discount", 0) > 0:
        s2_rows.append([Paragraph("Eligible Instant Discount", body), Paragraph(f"- {_pdf_inr(s2.get('eligible_instant_discount'))}", right_b)])
        s2_rows.append([Paragraph("Discounted Product Price", body), Paragraph(_pdf_inr(s2.get("discounted_product_price")), right_bold)])
    s2_rows.append([
        Paragraph(f"Minimum Down Payment ({s2.get('minimum_down_payment_pct') or 0}%)", body),
        Paragraph(_pdf_inr(s2.get("minimum_down_payment")), right_b),
    ])
    s2_rows.append([Paragraph("Selected Down Payment", body), Paragraph(_pdf_inr(s2.get("selected_down_payment")), right_b)])
    s2_rows.append([Paragraph("<b>Financed Amount</b>", bold_b), Paragraph(_pdf_inr(s2.get("financed_amount")), right_bold)])
    elements.append(_tbl(s2_rows, (360, 180)))
    if s2.get("price_tax_note"):
        elements.append(Paragraph(_pdf_esc(s2.get("price_tax_note")), small))

    # Section 3
    elements.append(Paragraph("SECTION 3 – FINANCE CHARGES", h2_style))
    if s3.get("calculation_available"):
        elements.append(_tbl([
            [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount / Value</b>", right_bold)],
            [Paragraph("Interest Rate", body), Paragraph(f"{s3.get('interest_rate', 0)}% p.a.", right_b)],
            [Paragraph("Interest Method", body), Paragraph(_pdf_esc(str(s3.get("interest_method", "")).replace("_", " ").title()), right_b)],
            [Paragraph("Loan Tenure", body), Paragraph(f"{s3.get('loan_tenure', 0)} Months", right_b)],
            [Paragraph("Total Interest", body), Paragraph(_pdf_inr(s3.get("total_interest")), right_b)],
            [Paragraph("Processing Fee", body), Paragraph(_pdf_inr(s3.get("processing_fee")), right_b)],
            [Paragraph("GST on Processing Fee & Interest", body), Paragraph(_pdf_inr(s3.get("gst_total")), right_b)],
            [Paragraph("Other Compulsory Lender Charges", body), Paragraph(_pdf_inr(s3.get("other_compulsory_lender_charges")), right_b)],
            [Paragraph("<b>Total Finance Charges</b>", bold_b), Paragraph(_pdf_inr(s3.get("total_finance_charges")), right_bold)],
        ], (360, 180)))
    else:
        elements.append(Paragraph("Finance charge calculation requires verification of minimum down payment / lender scheme details.", body))

    # Section 4
    elements.append(Paragraph("SECTION 4 – EMI DETAILS", h2_style))
    if s4.get("calculation_available"):
        elements.append(_tbl([
            [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount</b>", right_bold)],
            [Paragraph("Monthly EMI", body), Paragraph(_pdf_inr(s4.get("monthly_emi")), right_bold)],
            [Paragraph("Number of EMIs", body), Paragraph(f"{s4.get('number_of_emis', 0)} Months", right_b)],
            [Paragraph("Total EMI Repayment", body), Paragraph(_pdf_inr(s4.get("total_emi_repayment")), right_b)],
            [Paragraph("Down Payment", body), Paragraph(_pdf_inr(s4.get("down_payment")), right_b)],
            [Paragraph("<b>Total Customer Payment</b>", bold_b), Paragraph(_pdf_inr(s4.get("total_customer_payment")), right_bold)],
        ], (360, 180)))
        sched = s4.get("schedule_summary") or []
        if sched:
            elements.append(Spacer(1, 4))
            sched_rows = [[Paragraph("<b>Month</b>", bold_b), Paragraph("<b>EMI</b>", right_bold), Paragraph("<b>Principal</b>", right_bold), Paragraph("<b>Interest</b>", right_bold), Paragraph("<b>Closing Bal</b>", right_bold)]]
            for row in sched[:6]:
                sched_rows.append([
                    Paragraph(f"Month {row.get('month')}", small),
                    Paragraph(_pdf_inr(row.get('emi')), ParagraphStyle("sr1", parent=small, alignment=2)),
                    Paragraph(_pdf_inr(row.get('principal')), ParagraphStyle("sr2", parent=small, alignment=2)),
                    Paragraph(_pdf_inr(row.get('interest')), ParagraphStyle("sr3", parent=small, alignment=2)),
                    Paragraph(_pdf_inr(row.get('closing_balance')), ParagraphStyle("sr4", parent=small, alignment=2)),
                ])
            elements.append(_tbl(sched_rows, (80, 110, 115, 115, 120)))
    else:
        elements.append(Paragraph("EMI schedule unavailable until scheme details are verified.", body))

    # Section 5
    if s5.get("applicable"):
        elements.append(Paragraph("SECTION 5 – CREDIT CARD OFFER DETAILS", h2_style))
        elements.append(_tbl([
            [Paragraph("<b>Description</b>", bold_b), Paragraph("<b>Amount</b>", right_bold)],
            [Paragraph("Best Matched Card Option", body), Paragraph(_pdf_esc(s5.get("best_card_option")), right_b)],
            [Paragraph("Eligible Instant Discount", body), Paragraph(_pdf_inr(s5.get("eligible_instant_discount")), right_b)],
            [Paragraph("Qualifying Cashback (Post-Purchase)", body), Paragraph(_pdf_inr(s5.get("cashback")), right_b)],
            [Paragraph("Card EMI Interest", body), Paragraph(_pdf_inr(s5.get("emi_interest")), right_b)],
            [Paragraph("Card Processing Fee", body), Paragraph(_pdf_inr(s5.get("processing_fee")), right_b)],
            [Paragraph("GST & Taxes", body), Paragraph(_pdf_inr(s5.get("gst_and_taxes")), right_b)],
            [Paragraph("<b>Final Card Payment Cost</b>", bold_b), Paragraph(_pdf_inr(s5.get("final_card_payment_cost")), right_bold)],
        ], (320, 220)))

    # Section 6
    elements.append(Paragraph("SECTION 6 – FINAL COST SUMMARY", h2_style))
    elements.append(_tbl([
        [Paragraph("<b>Summary Metric</b>", bold_b), Paragraph("<b>Calculated Figure</b>", right_bold)],
        [Paragraph("Immediate Amount Required Before Visit", body), Paragraph(_pdf_inr(s6.get("immediate_amount_required")), right_bold)],
        [Paragraph("Down Payment Required", body), Paragraph(_pdf_inr(s6.get("down_payment_required")), right_b)],
        [Paragraph("Monthly EMI", body), Paragraph(_pdf_inr(s6.get("monthly_emi")), right_b)],
        [Paragraph("Total Interest", body), Paragraph(_pdf_inr(s6.get("total_interest")), right_b)],
        [Paragraph("Total Compulsory Additional Charges (PF + GST + Other)", body), Paragraph(_pdf_inr(s6.get("total_compulsory_charges")), right_b)],
        [Paragraph("Total Payment (Financing Plan)", body), Paragraph(_pdf_inr(s6.get("total_payment")), right_bold)],
        [Paragraph("Best Available Cashback (Separate Post-Purchase Benefit)", body), Paragraph(_pdf_inr(s6.get("best_available_cashback")), right_b)],
        [Paragraph("<b>Effective Final Cost (Selected Plan)</b>", bold_b), Paragraph(_pdf_inr(s6.get("effective_final_cost")), right_bold)],
        [Paragraph("Difference vs Regular Non-Financed Payment", body), Paragraph(_pdf_inr(s6.get("difference_compared_with_regular_payment")), right_b)],
        [Paragraph("<b>Lowest Effective Total Cost Option</b>", bold_b), Paragraph(f"{_pdf_esc(s6.get('lowest_effective_cost_option'))} ({_pdf_inr(s6.get('lowest_effective_cost_amount'))})", right_bold)],
    ], (320, 220)))

    # Section G - 10 Questions
    elements.append(Paragraph("YOUR EXPECTED PURCHASE COST – BEFORE VISITING THE SHOP", h2_style))
    for item in invoice_data.get("shop_checklist_10", []):
        elements.append(Paragraph(f"<b>{_pdf_esc(item.get('q'))}</b> {_pdf_esc(item.get('a'))}", body))

    # Official Sources
    if invoice_data.get("official_sources"):
        elements.append(Paragraph("OFFICIAL SOURCE REFERENCES", h2_style))
        for src in invoice_data["official_sources"]:
            elements.append(Paragraph(
                f"• {_pdf_esc(src.get('provider'))} — {_pdf_esc(src.get('title'))} (Verified: {_pdf_esc(src.get('last_verified_date'))}): {_pdf_esc(src.get('url'))}",
                small,
            ))

    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1, color=green))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f"<b>IMPORTANT DISCLAIMER:</b> {_pdf_esc(invoice_data.get('disclaimer'))}", small))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

