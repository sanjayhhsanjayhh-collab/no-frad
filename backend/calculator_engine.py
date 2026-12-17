"""
ClearEMI 2.0 - Currency-Safe Deterministic Financial Calculation Engine
Uses Python Decimal with ROUND_HALF_UP for all monetary arithmetic to prevent
floating-point rounding errors.
Supports Reducing-balance, Flat interest, No-cost EMI, Zero-interest promotional EMI,
Merchant-subsidised EMI, Instant discounts, Cashback, Processing fees, GST, and
Additional dealer/agent charge classification.
"""

from decimal import Decimal, ROUND_HALF_UP, getcontext
from typing import Dict, Any, Optional, List, Tuple

getcontext().prec = 28

TWO_PLACES = Decimal("0.01")
GST_RATE_DEC = Decimal("0.18")
GST_RATE = 0.18


def _d(val: Any) -> Decimal:
    if val is None or val == "":
        return Decimal("0")
    return Decimal(str(val))


def _q(val: Decimal) -> float:
    return float(val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP))


def _qd(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def calculate_minimum_down_payment(
    product_price: float,
    min_down_payment_pct: float = 0.0,
    min_down_payment_flat: float = 0.0,
) -> float:
    """Compute compulsory minimum down payment as max(pct of price, flat amount), capped at product price."""
    price = max(Decimal("0"), _d(product_price))
    pct_val = _qd(price * (_d(min_down_payment_pct) / Decimal("100")))
    flat_val = max(Decimal("0"), _d(min_down_payment_flat))
    compulsory = max(pct_val, flat_val)
    if compulsory > price:
        compulsory = price
    return _q(compulsory)


def validate_purchase_inputs(
    product_price: float,
    down_payment: float,
    min_down_payment: float = 0.0,
    tenure_months: int = 12,
) -> Tuple[bool, Optional[str]]:
    """Validate price, down payment bounds, minimum down payment rule, and tenure."""
    if product_price is None or product_price <= 0:
        return False, "Product price must be greater than zero."
    if down_payment is None or down_payment < 0:
        return False, "Down payment cannot be negative."
    if down_payment > product_price:
        return False, "Down payment cannot exceed the product price."
    if down_payment < min_down_payment:
        return False, f"Down payment (₹{down_payment:,.2f}) cannot be below the scheme minimum of ₹{min_down_payment:,.2f}."
    if tenure_months is None or int(tenure_months) <= 0:
        return False, "Repayment tenure must be at least 1 month."
    return True, None


def calculate_reducing_balance(principal: float, annual_rate: float, tenure_months: int) -> Dict[str, float]:
    """
    Standard Equated Monthly Installment (EMI) on a reducing balance basis using Decimal precision.
    Formula: EMI = P * r * (1+r)^n / ((1+r)^n - 1)
    """
    p = _d(principal)
    n = int(tenure_months)
    if p <= 0 or n <= 0:
        return {"monthly_emi": 0.0, "total_interest": 0.0, "total_repayment": 0.0}

    r_ann = _d(annual_rate)
    if r_ann <= 0:
        monthly_emi = _qd(p / Decimal(n))
        total_repayment = _qd(monthly_emi * Decimal(n))
        return {
            "monthly_emi": float(monthly_emi),
            "total_interest": 0.0,
            "total_repayment": float(total_repayment),
        }

    r = (r_ann / Decimal("100")) / Decimal("12")
    factor = (Decimal("1") + r) ** n
    emi_raw = (p * r * factor) / (factor - Decimal("1"))
    monthly_emi = _qd(emi_raw)
    total_repayment = _qd(monthly_emi * Decimal(n))
    total_interest = _qd(max(Decimal("0"), total_repayment - p))

    return {
        "monthly_emi": float(monthly_emi),
        "total_interest": float(total_interest),
        "total_repayment": float(total_repayment),
    }


def calculate_flat_rate(principal: float, annual_rate: float, tenure_months: int) -> Dict[str, float]:
    """
    Flat rate interest calculation using Decimal precision.
    Formula: Total Interest = P * (r/100) * (n / 12)
    """
    p = _d(principal)
    n = int(tenure_months)
    if p <= 0 or n <= 0:
        return {"monthly_emi": 0.0, "total_interest": 0.0, "total_repayment": 0.0}

    r_ann = max(Decimal("0"), _d(annual_rate))
    total_interest = _qd(p * (r_ann / Decimal("100")) * (Decimal(n) / Decimal("12")))
    total_repayment = _qd(p + total_interest)
    monthly_emi = _qd(total_repayment / Decimal(n))

    return {
        "monthly_emi": float(monthly_emi),
        "total_interest": float(total_interest),
        "total_repayment": float(total_repayment),
    }


def calculate_no_cost_emi(principal: float, bank_annual_rate: float, tenure_months: int) -> Dict[str, Any]:
    """
    No-Cost EMI (Merchant Subvention / Upfront Interest Discount).
    Per RBI 2013 Circular, true 0% interest loans do not exist.
    The merchant provides an upfront discount equal to the bank's interest so EMI * n = Principal.
    18% GST applies on the interest component billed monthly by the lender.
    """
    p = _d(principal)
    n = int(tenure_months)
    if p <= 0 or n <= 0:
        return {
            "monthly_emi": 0.0,
            "merchant_discount": 0.0,
            "net_loan_booked": 0.0,
            "bank_interest_subsidized": 0.0,
            "interest_gst": 0.0,
            "total_repayment": 0.0,
        }

    monthly_emi = _qd(p / Decimal(n))
    r_ann = max(Decimal("0"), _d(bank_annual_rate))
    if r_ann > 0:
        r = (r_ann / Decimal("100")) / Decimal("12")
        factor = (Decimal("1") + r) ** n
        # Exact discounted loan principal whose reducing-balance EMI equals monthly_emi
        net_loan_booked = _qd(monthly_emi * (factor - Decimal("1")) / (r * factor))
        interest_discount = _qd(max(Decimal("0"), p - net_loan_booked))
    else:
        net_loan_booked = _qd(p)
        interest_discount = Decimal("0.00")

    total_repayment = _qd(monthly_emi * Decimal(n))
    interest_gst = _qd(interest_discount * GST_RATE_DEC)

    return {
        "monthly_emi": float(monthly_emi),
        "merchant_discount": float(interest_discount),
        "net_loan_booked": float(net_loan_booked),
        "bank_interest_subsidized": float(interest_discount),
        "interest_gst": float(interest_gst),
        "total_repayment": float(total_repayment),
    }


def build_amortization_schedule(
    principal: float,
    annual_rate: float,
    tenure_months: int,
    scheme_type: str = "reducing_balance",
) -> List[Dict[str, float]]:
    """Generate first 12 months of currency-safe amortization schedule."""
    p = _d(principal)
    n = max(1, int(tenure_months))
    if p <= 0:
        return []

    schedule: List[Dict[str, float]] = []
    if scheme_type == "flat":
        res = calculate_flat_rate(float(p), annual_rate, n)
        m_prin = _qd(p / Decimal(n))
        m_int = _qd(_d(res["total_interest"]) / Decimal(n))
        m_emi = _d(res["monthly_emi"])
        bal = p
        for m in range(1, min(n, 12) + 1):
            open_b = _qd(bal)
            bal = max(Decimal("0"), _qd(bal - m_prin))
            schedule.append({
                "month": m,
                "opening_balance": float(open_b),
                "emi": float(m_emi),
                "principal": float(m_prin),
                "interest": float(m_int),
                "closing_balance": float(bal),
            })
        return schedule

    if scheme_type == "zero_interest_promotional" or _d(annual_rate) <= 0:
        m_emi = _qd(p / Decimal(n))
        bal = p
        for m in range(1, min(n, 12) + 1):
            open_b = _qd(bal)
            prin = min(open_b, m_emi)
            bal = max(Decimal("0"), _qd(open_b - prin))
            schedule.append({
                "month": m,
                "opening_balance": float(open_b),
                "emi": float(prin),
                "principal": float(prin),
                "interest": 0.0,
                "closing_balance": float(bal),
            })
        return schedule

    # Reducing balance or No-Cost underlying bank schedule
    eff_p = p
    if scheme_type == "no_cost_emi":
        nc = calculate_no_cost_emi(float(p), annual_rate, n)
        eff_p = _d(nc["net_loan_booked"])

    res = calculate_reducing_balance(float(eff_p), annual_rate, n)
    m_emi = _d(res["monthly_emi"])
    r = (_d(annual_rate) / Decimal("100")) / Decimal("12")
    bal = eff_p
    for m in range(1, min(n, 12) + 1):
        open_b = _qd(bal)
        int_part = _qd(bal * r)
        prin_part = _qd(m_emi - int_part) if m < n else open_b
        if prin_part > open_b:
            prin_part = open_b
        bal = max(Decimal("0"), _qd(open_b - prin_part))
        schedule.append({
            "month": m,
            "opening_balance": float(open_b),
            "emi": float(_qd(prin_part + int_part)),
            "principal": float(prin_part),
            "interest": float(int_part),
            "closing_balance": float(bal),
        })
    return schedule


def calculate_smart_emi(
    product_name: str,
    product_price: float,
    down_payment: float = 0.0,
    tenure_months: int = 12,
    scheme_type: str = "reducing_balance",
    interest_rate: Optional[float] = None,
    processing_fee_flat: float = 0.0,
    processing_fee_pct: float = 0.0,
    documentation_charges: float = 0.0,
    convenience_fee: float = 0.0,
    company_name: str = "Finance Company",
    additional_dealer_charges: float = 0.0,
    gst_rate_pct: float = 18.0,
) -> Dict[str, Any]:
    """
    Complete deterministic Decimal-safe financial calculation pipeline.
    """
    p_price = max(Decimal("0"), _d(product_price))
    dp = max(Decimal("0"), _d(down_payment))
    if dp > p_price:
        dp = p_price

    financed_principal = _qd(p_price - dp)
    n = max(1, int(tenure_months))

    if interest_rate is None or interest_rate < 0:
        if scheme_type == "no_cost_emi":
            interest_rate = 15.0
        elif scheme_type == "zero_interest_promotional":
            interest_rate = 0.0
        elif scheme_type == "flat":
            interest_rate = 8.5
        elif scheme_type == "merchant_subsidised":
            interest_rate = 6.0
        else:
            interest_rate = 14.5

    applied_rate = float(interest_rate)
    merchant_discount = Decimal("0.00")
    interest_gst_charge = Decimal("0.00")

    if scheme_type == "no_cost_emi":
        nc_res = calculate_no_cost_emi(float(financed_principal), applied_rate, n)
        monthly_emi = _d(nc_res["monthly_emi"])
        total_interest = Decimal("0.00")
        subsidized_interest = _d(nc_res["merchant_discount"])
        merchant_discount = _d(nc_res["merchant_discount"])
        interest_gst_charge = _d(nc_res["interest_gst"])
        total_repayment = _d(nc_res["total_repayment"])
        calc_method = f"No-Cost Subvention EMI (Merchant absorbs ₹{float(subsidized_interest):,.2f} interest at {applied_rate}% p.a.)"
    elif scheme_type == "zero_interest_promotional":
        monthly_emi = _qd(financed_principal / Decimal(n))
        total_interest = Decimal("0.00")
        subsidized_interest = Decimal("0.00")
        total_repayment = _qd(monthly_emi * Decimal(n))
        calc_method = "Zero-Interest Promotional Scheme (0.00% APR with upfront charges)"
    elif scheme_type == "flat":
        flat_res = calculate_flat_rate(float(financed_principal), applied_rate, n)
        monthly_emi = _d(flat_res["monthly_emi"])
        total_interest = _d(flat_res["total_interest"])
        subsidized_interest = Decimal("0.00")
        total_repayment = _d(flat_res["total_repayment"])
        calc_method = f"Flat Interest Rate ({applied_rate}% flat p.a.)"
    elif scheme_type == "merchant_subsidised":
        red_res = calculate_reducing_balance(float(financed_principal), applied_rate, n)
        monthly_emi = _d(red_res["monthly_emi"])
        total_interest = _d(red_res["total_interest"])
        subsidized_interest = _qd(financed_principal * Decimal("0.10") * (Decimal(n) / Decimal("12")))
        total_repayment = _d(red_res["total_repayment"])
        calc_method = f"Merchant-Subsidised EMI ({applied_rate}% effective reducing balance)"
    else:
        red_res = calculate_reducing_balance(float(financed_principal), applied_rate, n)
        monthly_emi = _d(red_res["monthly_emi"])
        total_interest = _d(red_res["total_interest"])
        subsidized_interest = Decimal("0.00")
        total_repayment = _d(red_res["total_repayment"])
        calc_method = f"Standard Reducing-Balance ({applied_rate}% p.a.)"

    pf_flat = max(Decimal("0"), _d(processing_fee_flat))
    pf_pct_val = _qd(financed_principal * (max(Decimal("0"), _d(processing_fee_pct)) / Decimal("100")))
    calculated_pf = max(pf_flat, pf_pct_val) if processing_fee_pct > 0 else pf_flat

    doc_fee = max(Decimal("0"), _d(documentation_charges))
    conv_fee = max(Decimal("0"), _d(convenience_fee))
    extra_dealer = max(Decimal("0"), _d(additional_dealer_charges))
    gst_dec = max(Decimal("0"), _d(gst_rate_pct)) / Decimal("100")

    fee_subtotal = _qd(calculated_pf + doc_fee + conv_fee)
    gst_on_fees = _qd(fee_subtotal * gst_dec)
    total_gst = _qd(gst_on_fees + interest_gst_charge)
    other_charges = _qd(doc_fee + conv_fee)

    total_customer_payment = _qd(
        dp + total_repayment + calculated_pf + total_gst + other_charges + extra_dealer
    )
    additional_amount = _qd(total_customer_payment - p_price)
    effective_extra_pct = float(_qd((additional_amount / p_price) * Decimal("100"))) if p_price > 0 else 0.0

    schedule = build_amortization_schedule(float(financed_principal), applied_rate, n, scheme_type)

    return {
        "product_name": product_name,
        "product_price": float(p_price),
        "down_payment": float(dp),
        "financed_amount": float(financed_principal),
        "interest_rate": applied_rate,
        "duration_months": n,
        "monthly_emi": float(monthly_emi),
        "total_interest": float(total_interest),
        "subsidized_interest": float(subsidized_interest),
        "merchant_discount": float(merchant_discount),
        "processing_fee": float(calculated_pf),
        "gst_amount": float(total_gst),
        "gst_on_fees": float(gst_on_fees),
        "gst_on_interest": float(interest_gst_charge),
        "other_charges": float(other_charges),
        "documentation_charges": float(doc_fee),
        "convenience_fee": float(conv_fee),
        "additional_dealer_charges": float(extra_dealer),
        "total_repayment": float(total_repayment),
        "total_customer_payment": float(total_customer_payment),
        "additional_amount": float(additional_amount),
        "effective_extra_pct": effective_extra_pct,
        "scheme_type": scheme_type,
        "calculation_method": calc_method,
        "company_name": company_name,
        "status": "Verified",
        "schedule": schedule,
        "assumptions": [
            f"Method: {calc_method}",
            f"GST rate applied at {gst_rate_pct}% as per Indian Goods & Services Tax Act on banking services.",
            f"Tenure: {n} months equal installments.",
            "Currency-safe Decimal arithmetic (ROUND_HALF_UP).",
        ],
    }


def calculate_instant_discount(product_price: float, discount_pct: float, max_cap: float = 0.0) -> float:
    """Compute instant upfront discount capped by maximum offer cap."""
    price = max(Decimal("0"), _d(product_price))
    pct = max(Decimal("0"), _d(discount_pct))
    raw_disc = _qd(price * (pct / Decimal("100")))
    cap = max(Decimal("0"), _d(max_cap))
    if cap > 0 and raw_disc > cap:
        raw_disc = cap
    return float(min(raw_disc, price))


def calculate_cashback(effective_price: float, cashback_pct: float, cashback_limit: float = 0.0) -> float:
    """Compute statement/post-purchase cashback separately from upfront discount."""
    base = max(Decimal("0"), _d(effective_price))
    pct = max(Decimal("0"), _d(cashback_pct))
    raw_cb = _qd(base * (pct / Decimal("100")))
    cap = max(Decimal("0"), _d(cashback_limit))
    if cap > 0 and raw_cb > cap:
        raw_cb = cap
    return float(min(raw_cb, base))


def classify_additional_charge(
    charge_name: str,
    amount: float,
    collector: str = "Dealer / Shop",
    is_compulsory: bool = False,
    is_optional: bool = False,
    included_in_lender_quote: bool = False,
    supporting_receipt: str = "",
    description: str = "",
) -> Dict[str, Any]:
    """
    Classify shop, dealer, or agent quoted charges into the 8 standardized categories.
    Never automatically accuses fraud; states evidence and verification status transparently.
    """
    low_name = (charge_name or "").lower()
    low_col = (collector or "").lower()
    low_desc = (description or "").lower()
    combined = f"{low_name} {low_col} {low_desc}"

    if any(k in combined for k in ["gst", "cgst", "sgst", "igst", "tax", "stamp duty", "cess"]):
        category = "Government taxes"
    elif any(k in combined for k in ["insurance", "shield", "warranty", "care plan", "protect", "cpp", "health"]):
        category = "Insurance or optional products"
    elif any(k in combined for k in ["documentation", "doc fee", "file charge", "agreement", "hypothecation", "mandate"]):
        category = "Documentation charges"
    elif any(k in combined for k in ["agent", "broker", "commission", "service boy", "consultant", "executive"]):
        category = "Agent service charges"
    elif "dealer" in low_col or "shop" in low_col or "store" in low_col or any(k in combined for k in ["handling", "delivery", "store fee", "counter"]):
        category = "Dealer charges"
    elif "lender" in low_col or "bank" in low_col or "nbfc" in low_col or any(k in combined for k in ["processing", "convenience", "origination", "emi card"]):
        category = "Official lender charges"
    elif included_in_lender_quote or bool(supporting_receipt.strip()):
        category = "Other disclosed charges"
    else:
        category = "Unverified charges"

    # Compulsory / Optional / Unknown string
    if is_compulsory and not is_optional:
        requirement_type = "Compulsory (Quoted)"
    elif is_optional and not is_compulsory:
        requirement_type = "Optional"
    else:
        requirement_type = "Unknown"

    # Verification status & evidence
    if category == "Government taxes":
        verification_status = "Verified"
        evidence = "Statutory tax/duty collected under Indian tax laws. Ensure GST invoice/receipt is provided."
    elif category == "Insurance or optional products":
        verification_status = "Requires Clarification"
        evidence = (
            "Under RBI Circular RBI/2023-24/130, insurance or extended warranty is optional and cannot be forced as mandatory. "
            + ("Quoted as compulsory — request written KFS justification." if is_compulsory else "Confirm affirmative opt-in before signing.")
        )
    elif category in {"Agent service charges", "Unverified charges"}:
        verification_status = "Requires Clarification"
        evidence = "No standard RBI or official lender schedule authorizes third-party agent/unverified fees. Request an official receipt and KFS disclosure."
    elif included_in_lender_quote and supporting_receipt.strip():
        verification_status = "Verified"
        evidence = f"Included in official lender quotation with supporting reference ({supporting_receipt.strip()})."
    elif included_in_lender_quote or supporting_receipt.strip():
        verification_status = "Disclosed"
        evidence = "Disclosed in quotation/receipt. Cross-check against the final 1-page Key Fact Statement (KFS)."
    else:
        verification_status = "Requires Clarification"
        evidence = "Not found in official lender quotation and lacks a supporting receipt. Ask who collects this fee and demand written disclosure."

    return {
        "charge_name": charge_name,
        "amount": float(_qd(max(Decimal("0"), _d(amount)))),
        "collector": collector,
        "source": "Lender Quote" if included_in_lender_quote else (supporting_receipt.strip() or "Dealer / Verbal Quote"),
        "requirement_type": requirement_type,
        "is_compulsory": is_compulsory,
        "is_optional": is_optional,
        "included_in_lender_quote": included_in_lender_quote,
        "supporting_receipt": supporting_receipt,
        "description": description,
        "classification_category": category,
        "verification_status": verification_status,
        "flagged_for_clarification": verification_status == "Requires Clarification",
        "evidence_note": evidence,
    }
