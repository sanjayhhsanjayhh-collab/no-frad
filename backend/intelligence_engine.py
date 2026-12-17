"""
ClearEMI 2.0 - Intelligent Finance Company, Credit Card Offer Eligibility,
Payment Comparison, and Transparency Report Engine.
"""

from datetime import date
from decimal import Decimal
import uuid
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from models import (
    FinanceCompany, FinanceScheme, LenderFeeRule,
    CreditCardIssuer, CreditCardOffer, ProductCategory
)
from calculator_engine import (
    _d, _qd, calculate_minimum_down_payment, validate_purchase_inputs,
    calculate_smart_emi, calculate_instant_discount, calculate_cashback,
    calculate_reducing_balance, calculate_no_cost_emi
)

STATUS_ELIGIBLE = "Eligible based on verified published conditions"
STATUS_NOT_ELIGIBLE = "Not eligible – condition not satisfied"
STATUS_CANNOT_CONFIRM = "Eligibility cannot be confirmed – additional verification required"


def _is_offer_expired(expiry_date_str: Optional[str], ref_date: Optional[str] = None) -> bool:
    """Return True if offer_expiry_date is strictly before reference date (today)."""
    if not expiry_date_str:
        return False
    try:
        today_iso = ref_date or date.today().isoformat()
        return expiry_date_str.strip() < today_iso
    except Exception:
        return False


def evaluate_credit_card_offer_eligibility(
    offer: CreditCardOffer,
    issuer_name: str,
    variant_category: str,
    card_name: str,
    category_slug: str,
    product_price: float,
    merchant_name: str = "",
    ref_date: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Evaluate an individual credit card offer strictly against published rules.
    Expired offers are filtered/flagged as not eligible and never marked active.
    """
    reasons: List[str] = []
    expired = _is_offer_expired(offer.offer_expiry_date, ref_date)

    if expired or not offer.is_active:
        return {
            "offer_id": offer.id,
            "issuer_name": issuer_name,
            "offer_title": offer.offer_title,
            "offer_type": offer.offer_type,
            "is_expired": True,
            "eligibility_status": "Expired",
            "display_status": "Expired",
            "is_eligible": False,
            "reasons": [f"Offer expired on {offer.offer_expiry_date}."],
            "instant_discount_pct": offer.instant_discount_pct,
            "max_discount_amount": offer.max_discount_amount,
            "cashback_pct": offer.cashback_pct,
            "cashback_limit": offer.cashback_limit,
            "min_transaction_value": offer.min_transaction_value,
            "emi_interest_rate": offer.emi_interest_rate,
            "no_cost_emi_eligible": offer.no_cost_emi_eligible,
            "processing_fee": offer.processing_fee,
            "offer_start_date": offer.offer_start_date,
            "offer_expiry_date": offer.offer_expiry_date,
            "eligible_products_merchants": offer.eligible_products_merchants,
            "verification_status": "Expired" if expired else offer.verification_status,
            "official_offer_url": offer.official_offer_url,
            "source_document": offer.source_document,
            "last_verified_date": offer.last_verified_date,
        }

    # 1. Category check
    if offer.category_slug != "all" and offer.category_slug != category_slug:
        reasons.append(f"Offer applies only to '{offer.category_slug}', not '{category_slug}'.")

    # 2. Card variant & exclusions check
    if offer.variant_category != "all" and offer.variant_category.lower() != variant_category.lower():
        reasons.append(f"Offer restricted to '{offer.variant_category}' (selected: '{variant_category}').")

    excluded_low = (offer.excluded_card_types or "").lower()
    card_low = (card_name or "").lower()
    if offer.offer_type == "instant_discount" and "amazon pay" in excluded_low and "amazon pay" in card_low:
        reasons.append("Selected co-branded card (Amazon Pay ICICI) is excluded from instant bank discounts.")
    if offer.offer_type == "instant_discount" and "cashback sbi" in excluded_low and "cashback sbi" in card_low:
        reasons.append("Cashback SBI Card is excluded from instant merchant bank discounts.")
    if variant_category == "Other / Unknown" and offer.variant_category != "all":
        reasons.append("Exact card variant unknown; cannot confirm exclusion rules.")

    # 3. Minimum / maximum transaction value
    if product_price < (offer.min_transaction_value or 0.0):
        reasons.append(
            f"Product price ₹{product_price:,.2f} is below minimum required spend of ₹{offer.min_transaction_value:,.2f}."
        )
    if offer.max_transaction_value and product_price > offer.max_transaction_value:
        reasons.append(
            f"Product price ₹{product_price:,.2f} exceeds maximum eligible limit of ₹{offer.max_transaction_value:,.2f}."
        )

    # Determine status
    if reasons:
        if variant_category == "Other / Unknown" and len(reasons) == 1:
            status = STATUS_CANNOT_CONFIRM
        else:
            status = STATUS_NOT_ELIGIBLE
        is_eligible = False
    elif offer.verification_status != "Verified":
        status = STATUS_CANNOT_CONFIRM
        is_eligible = False
        reasons.append("Offer terms are currently unverified; confirm directly on issuer portal.")
    elif offer.requires_merchant_confirmation and not merchant_name.strip():
        status = STATUS_CANNOT_CONFIRM
        is_eligible = False
        reasons.append(f"Merchant-specific offer ({offer.eligible_products_merchants}). Confirm seller participation.")
    else:
        status = STATUS_ELIGIBLE
        is_eligible = True
        reasons.append("All published transaction value, category, card variant, and validity conditions satisfied.")

    display_status = "Eligible" if status == STATUS_ELIGIBLE else ("Requires verification" if status == STATUS_CANNOT_CONFIRM else "Not eligible")

    return {
        "offer_id": offer.id,
        "issuer_name": issuer_name,
        "offer_title": offer.offer_title,
        "offer_type": offer.offer_type,
        "is_expired": False,
        "eligibility_status": status,
        "display_status": display_status,
        "is_eligible": is_eligible,
        "reasons": reasons,
        "instant_discount_pct": offer.instant_discount_pct,
        "max_discount_amount": offer.max_discount_amount,
        "cashback_pct": offer.cashback_pct,
        "cashback_limit": offer.cashback_limit,
        "min_transaction_value": offer.min_transaction_value,
        "emi_interest_rate": offer.emi_interest_rate,
        "no_cost_emi_eligible": offer.no_cost_emi_eligible,
        "processing_fee": offer.processing_fee,
        "gst_rate_pct": offer.gst_rate_pct,
        "available_tenures": offer.get_tenures(),
        "offer_start_date": offer.offer_start_date,
        "offer_expiry_date": offer.offer_expiry_date,
        "eligible_products_merchants": offer.eligible_products_merchants,
        "excluded_card_types": offer.excluded_card_types,
        "other_conditions": offer.other_conditions,
        "official_offer_url": offer.official_offer_url,
        "source_document": offer.source_document,
        "last_verified_date": offer.last_verified_date,
        "verification_status": offer.verification_status,
    }


def analyze_credit_card_for_purchase(
    db: Session,
    cards: List[Dict[str, str]],
    category_slug: str,
    product_price: float,
    tenure_months: int = 6,
    merchant_name: str = "",
    additional_dealer_charges: float = 0.0,
) -> Dict[str, Any]:
    """
    Evaluate all selected cards and compute payment options A-E:
      A. Instant discount + normal card payment
      B. Credit card EMI with interest
      C. No-cost EMI (only when eligible)
      D. Cashback offer (cashback separated from upfront price)
      E. Regular card payment without financing
    """
    price_dec = _d(product_price)
    extra_dec = _d(additional_dealer_charges)
    evaluated_cards = []
    all_offer_evaluations = []

    best_instant_discount = 0.0
    best_discount_offer = None
    best_cashback = 0.0
    best_cashback_offer = None
    best_nocost_offer = None
    default_emi_rate = 15.0
    default_pf = 199.0
    selected_issuer_name = "Credit Card"
    selected_variant = "Regular credit card"
    has_unconfirmed = False

    for card in cards:
        bank_name = card.get("bank_name", "").strip()
        variant_category = card.get("variant_category", "Regular credit card").strip()
        card_name = card.get("card_name", "").strip()

        issuer = db.query(CreditCardIssuer).filter(
            (CreditCardIssuer.name.ilike(bank_name)) | (CreditCardIssuer.code.ilike(bank_name))
        ).first()

        if not issuer:
            evaluated_cards.append({
                "bank_name": bank_name,
                "variant_category": variant_category,
                "card_name": card_name,
                "offers": [],
                "warning": "Information not verified – check with the card issuer."
            })
            has_unconfirmed = True
            continue

        selected_issuer_name = issuer.name
        selected_variant = variant_category
        default_emi_rate = issuer.default_emi_interest_rate
        default_pf = issuer.default_processing_fee

        offers = db.query(CreditCardOffer).filter(CreditCardOffer.issuer_id == issuer.id).all()
        card_offer_results = []
        for off in offers:
            ev = evaluate_credit_card_offer_eligibility(
                offer=off,
                issuer_name=issuer.name,
                variant_category=variant_category,
                card_name=card_name,
                category_slug=category_slug,
                product_price=product_price,
                merchant_name=merchant_name,
            )
            # Exclude expired offers from active eligible options, keep audit note
            card_offer_results.append(ev)
            all_offer_evaluations.append(ev)

            if ev["eligibility_status"] == STATUS_CANNOT_CONFIRM:
                has_unconfirmed = True

            if ev["is_eligible"]:
                if off.instant_discount_pct > 0:
                    disc = calculate_instant_discount(product_price, off.instant_discount_pct, off.max_discount_amount)
                    if disc > best_instant_discount:
                        best_instant_discount = disc
                        best_discount_offer = ev
                if off.cashback_pct > 0:
                    cb = calculate_cashback(product_price, off.cashback_pct, off.cashback_limit)
                    if cb > best_cashback:
                        best_cashback = cb
                        best_cashback_offer = ev
                if off.no_cost_emi_eligible and (best_nocost_offer is None or off.processing_fee < best_nocost_offer["processing_fee"]):
                    best_nocost_offer = ev

        evaluated_cards.append({
            "bank_name": issuer.name,
            "variant_category": variant_category,
            "card_name": card_name or variant_category,
            "official_offers_url": issuer.official_offers_url,
            "offers": [o for o in card_offer_results if not o["is_expired"]],
            "expired_offers_filtered_count": len([o for o in card_offer_results if o["is_expired"]]),
        })

    options: List[Dict[str, Any]] = []

    # Option A: Instant Discount + Normal Card Payment (Full Swipe)
    if best_instant_discount > 0 and best_discount_offer:
        eff_price = _qd(price_dec - _d(best_instant_discount))
        total_pay = _qd(eff_price + extra_dec)
        options.append({
            "option_key": "card_instant_discount",
            "option_label": f"Credit Card Instant Discount ({best_discount_offer['issuer_name']})",
            "original_price": float(price_dec),
            "instant_discount": best_instant_discount,
            "effective_purchase_price": float(eff_price),
            "down_payment": 0.0,
            "financed_amount": 0.0,
            "interest": 0.0,
            "processing_fee": 0.0,
            "applicable_taxes": 0.0,
            "other_disclosed_charges": float(extra_dec),
            "cashback": 0.0,
            "monthly_emi": 0.0,
            "tenure_months": 0,
            "total_amount_payable": float(total_pay),
            "net_effective_cost": float(total_pay),
            "is_eligible": True,
            "is_provisional": False,
            "notes": f"Upfront instant discount of ₹{best_instant_discount:,.2f} via {best_discount_offer['offer_title']}. Full amount paid on next card statement.",
        })

    # Option B: Credit Card EMI with Interest
    # Apply instant discount ONLY if eligible offer supports EMI; otherwise full price
    emi_discount = best_instant_discount if (best_discount_offer and best_discount_offer.get("offer_type") == "instant_discount") else 0.0
    emi_principal = _qd(max(Decimal("0"), price_dec - _d(emi_discount)))
    cc_rate = best_discount_offer["emi_interest_rate"] if best_discount_offer else default_emi_rate
    cc_pf = best_discount_offer["processing_fee"] if best_discount_offer else default_pf
    cc_red = calculate_reducing_balance(float(emi_principal), cc_rate, tenure_months)
    cc_pf_gst = _qd(_d(cc_pf) * Decimal("0.18"))
    cc_int_gst = _qd(_d(cc_red["total_interest"]) * Decimal("0.18"))
    cc_total_gst = _qd(cc_pf_gst + cc_int_gst)
    cc_total_pay = _qd(_d(cc_red["total_repayment"]) + _d(cc_pf) + cc_total_gst + extra_dec)
    options.append({
        "option_key": "card_emi",
        "option_label": f"Credit Card Standard EMI ({selected_issuer_name}, {tenure_months}m @ {cc_rate}% p.a.)",
        "original_price": float(price_dec),
        "instant_discount": emi_discount,
        "effective_purchase_price": float(emi_principal),
        "down_payment": 0.0,
        "financed_amount": float(emi_principal),
        "interest": cc_red["total_interest"],
        "processing_fee": cc_pf,
        "applicable_taxes": float(cc_total_gst),
        "other_disclosed_charges": float(extra_dec),
        "cashback": 0.0,
        "monthly_emi": cc_red["monthly_emi"],
        "tenure_months": tenure_months,
        "total_amount_payable": float(cc_total_pay),
        "net_effective_cost": float(cc_total_pay),
        "is_eligible": True,
        "is_provisional": has_unconfirmed,
        "notes": f"18% GST applies on processing fee (₹{float(cc_pf_gst):,.2f}) and monthly card EMI interest (₹{float(cc_int_gst):,.2f}).",
    })

    # Option C: Credit Card No-Cost EMI (only when eligible!)
    if best_nocost_offer:
        # Note: No-cost EMI already uses upfront merchant subvention discount equal to interest.
        # Do NOT double-count interest AND instant discount unless explicit; use original price or subvention cleanly.
        nc_pf = best_nocost_offer["processing_fee"]
        nc_rate = best_nocost_offer["emi_interest_rate"]
        nc_calc = calculate_no_cost_emi(float(price_dec), nc_rate, tenure_months)
        nc_pf_gst = _qd(_d(nc_pf) * Decimal("0.18"))
        nc_total_gst = _qd(nc_pf_gst + _d(nc_calc["interest_gst"]))
        nc_total_pay = _qd(_d(nc_calc["total_repayment"]) + _d(nc_pf) + nc_total_gst + extra_dec)
        options.append({
            "option_key": "card_no_cost_emi",
            "option_label": f"Credit Card No-Cost EMI ({best_nocost_offer['issuer_name']}, {tenure_months}m)",
            "original_price": float(price_dec),
            "instant_discount": nc_calc["merchant_discount"],
            "effective_purchase_price": nc_calc["net_loan_booked"],
            "down_payment": 0.0,
            "financed_amount": nc_calc["net_loan_booked"],
            "interest": nc_calc["bank_interest_subsidized"],
            "processing_fee": nc_pf,
            "applicable_taxes": float(nc_total_gst),
            "other_disclosed_charges": float(extra_dec),
            "cashback": 0.0,
            "monthly_emi": nc_calc["monthly_emi"],
            "tenure_months": tenure_months,
            "total_amount_payable": float(nc_total_pay),
            "net_effective_cost": float(nc_total_pay),
            "is_eligible": True,
            "is_provisional": False,
            "notes": f"Merchant subsidises ₹{nc_calc['merchant_discount']:,.2f} interest upfront. Customer still pays ₹{nc_pf:,.2f} processing fee + ₹{float(nc_total_gst):,.2f} mandatory 18% GST.",
        })

    # Option D: Cashback Offer (Cashback tracked separately, NOT subtracted from upfront purchase price)
    if best_cashback > 0 and best_cashback_offer:
        total_upfront = _qd(price_dec + extra_dec)
        net_after_cb = _qd(total_upfront - _d(best_cashback))
        options.append({
            "option_key": "card_cashback",
            "option_label": f"Credit Card Cashback Offer ({best_cashback_offer['issuer_name']})",
            "original_price": float(price_dec),
            "instant_discount": 0.0,  # Cashback is NOT an instant discount!
            "effective_purchase_price": float(price_dec),
            "down_payment": 0.0,
            "financed_amount": 0.0,
            "interest": 0.0,
            "processing_fee": 0.0,
            "applicable_taxes": 0.0,
            "other_disclosed_charges": float(extra_dec),
            "cashback": best_cashback,
            "monthly_emi": 0.0,
            "tenure_months": 0,
            "total_amount_payable": float(total_upfront),
            "net_effective_cost": float(net_after_cb),
            "is_eligible": True,
            "is_provisional": best_cashback_offer["eligibility_status"] != STATUS_ELIGIBLE,
            "notes": f"You pay full ₹{float(total_upfront):,.2f} upfront; ₹{best_cashback:,.2f} cashback is credited later per {best_cashback_offer['offer_title']}.",
        })

    # Option E: Regular Payment without Financing
    reg_total = _qd(price_dec + extra_dec)
    options.append({
        "option_key": "regular_purchase",
        "option_label": "Regular Cash / UPI / Debit Purchase (No Financing)",
        "original_price": float(price_dec),
        "instant_discount": 0.0,
        "effective_purchase_price": float(price_dec),
        "down_payment": float(price_dec),
        "financed_amount": 0.0,
        "interest": 0.0,
        "processing_fee": 0.0,
        "applicable_taxes": 0.0,
        "other_disclosed_charges": float(extra_dec),
        "cashback": 0.0,
        "monthly_emi": 0.0,
        "tenure_months": 0,
        "total_amount_payable": float(reg_total),
        "net_effective_cost": float(reg_total),
        "is_eligible": True,
        "is_provisional": False,
        "notes": "Zero interest, zero processing fee, and zero financing GST.",
    })

    return {
        "evaluated_cards": evaluated_cards,
        "offer_evaluations": [o for o in all_offer_evaluations if not o["is_expired"]],
        "expired_offers_filtered": [o for o in all_offer_evaluations if o["is_expired"]],
        "payment_options": options,
        "best_instant_discount": best_instant_discount,
        "best_cashback": best_cashback,
        "has_unconfirmed_offers": has_unconfirmed,
        "primary_issuer": selected_issuer_name,
        "primary_variant": selected_variant,
    }


def analyze_finance_company_scheme(
    db: Session,
    company_id: int,
    category_slug: str,
    product_name: str,
    product_price: float,
    down_payment: Optional[float] = None,
    scheme_id: Optional[int] = None,
    tenure_months: Optional[int] = None,
    additional_dealer_charges: float = 0.0,
) -> Dict[str, Any]:
    """
    Auto-retrieve verified schemes, fee rules, and minimum down payment for selected company & category.
    Never invents missing interest rates or fees.
    """
    company = db.query(FinanceCompany).filter(FinanceCompany.id == company_id).first()
    if not company:
        return {"error": "Selected finance company was not found in the verified database."}

    all_schemes = db.query(FinanceScheme).filter(FinanceScheme.company_id == company.id).all()
    today_iso = date.today().isoformat()
    active_schemes = [s for s in all_schemes if not _is_offer_expired(s.expiry_date, today_iso)]

    # Category-specific schemes first, then "all"
    matching = [s for s in active_schemes if s.category_slug == category_slug]
    general = [s for s in active_schemes if s.category_slug == "all"]
    available_schemes = matching + general

    if not available_schemes:
        return {
            "company": {
                "id": company.id,
                "name": company.name,
                "verified_entity_name": company.verified_entity_name,
                "rbi_category": company.rbi_category,
                "official_website": company.official_website,
            },
            "status": "Information not verified – check with the lender.",
            "is_provisional": True,
            "schemes": [],
            "calculation": None,
        }

    selected_scheme = None
    if scheme_id:
        selected_scheme = next((s for s in available_schemes if s.id == scheme_id), None)
    if not selected_scheme:
        selected_scheme = available_schemes[0]

    fee_rule = db.query(LenderFeeRule).filter(LenderFeeRule.scheme_id == selected_scheme.id).first()
    if not fee_rule:
        fee_rule = db.query(LenderFeeRule).filter(LenderFeeRule.company_id == company.id).first()

    min_dp_available = (
        selected_scheme.min_down_payment_pct is not None or selected_scheme.min_down_payment_flat is not None
    ) and selected_scheme.verification_status == "Verified"

    min_dp = (
        calculate_minimum_down_payment(
            product_price,
            selected_scheme.min_down_payment_pct or 0.0,
            selected_scheme.min_down_payment_flat or 0.0,
        )
        if min_dp_available
        else 0.0
    )

    applied_dp = min_dp if down_payment is None else float(down_payment)
    tenures = selected_scheme.get_tenures()
    applied_tenure = tenure_months if (tenure_months and tenure_months > 0) else (tenures[0] if tenures else 12)

    valid, val_err = validate_purchase_inputs(product_price, applied_dp, min_dp if min_dp_available else 0.0, applied_tenure)
    if not valid:
        return {"error": val_err, "min_down_payment": min_dp}

    # Check if interest rate, min down payment, or scheme is unverified
    if not min_dp_available or selected_scheme.interest_rate_annual is None or selected_scheme.verification_status != "Verified":
        return {
            "company": {
                "id": company.id,
                "name": company.name,
                "verified_entity_name": company.verified_entity_name,
                "rbi_category": company.rbi_category,
                "official_website": company.official_website,
                "customer_care": company.customer_care,
                "grievance_portal": company.grievance_portal,
            },
            "selected_scheme": {
                "id": selected_scheme.id,
                "scheme_name": selected_scheme.scheme_name,
                "interest_method": selected_scheme.interest_method,
                "interest_rate_annual": selected_scheme.interest_rate_annual,
                "min_down_payment_available": min_dp_available,
                "min_down_payment": min_dp if min_dp_available else None,
                "available_tenures": tenures,
                "effective_date": selected_scheme.effective_date,
                "expiry_date": selected_scheme.expiry_date,
                "verification_status": selected_scheme.verification_status,
                "official_source_url": selected_scheme.official_source_url,
                "source_document_ref": selected_scheme.source_document_ref,
                "last_verified_date": selected_scheme.last_verified_date,
            },
            "available_schemes": [
                {
                    "id": s.id,
                    "scheme_name": s.scheme_name,
                    "category_slug": s.category_slug,
                    "interest_method": s.interest_method,
                    "interest_rate_annual": s.interest_rate_annual,
                    "min_down_payment_available": (s.min_down_payment_pct is not None or s.min_down_payment_flat is not None) and s.verification_status == "Verified",
                    "min_down_payment": calculate_minimum_down_payment(product_price, s.min_down_payment_pct or 0.0, s.min_down_payment_flat or 0.0) if (s.min_down_payment_pct is not None or s.min_down_payment_flat is not None) and s.verification_status == "Verified" else None,
                    "available_tenures": s.get_tenures(),
                    "verification_status": s.verification_status,
                }
                for s in available_schemes
            ],
            "status": "Information not verified – check with the lender.",
            "is_provisional": True,
            "calculation": None,
        }

    pf_flat = fee_rule.processing_fee_flat if fee_rule else 0.0
    pf_pct = fee_rule.processing_fee_pct if fee_rule else 0.0
    doc_fee = fee_rule.documentation_fee if fee_rule else 0.0
    other_fee = fee_rule.other_disclosed_charges if fee_rule else 0.0
    gst_pct = fee_rule.gst_rate_pct if fee_rule else 18.0

    calc = calculate_smart_emi(
        product_name=product_name,
        product_price=product_price,
        down_payment=applied_dp,
        tenure_months=applied_tenure,
        scheme_type=selected_scheme.interest_method,
        interest_rate=selected_scheme.interest_rate_annual,
        processing_fee_flat=pf_flat,
        processing_fee_pct=pf_pct,
        documentation_charges=doc_fee,
        convenience_fee=other_fee,
        company_name=company.name,
        additional_dealer_charges=additional_dealer_charges,
        gst_rate_pct=gst_pct,
    )

    return {
        "company": {
            "id": company.id,
            "name": company.name,
            "verified_entity_name": company.verified_entity_name,
            "rbi_category": company.rbi_category,
            "official_website": company.official_website,
            "customer_care": company.customer_care,
            "grievance_portal": company.grievance_portal,
        },
        "selected_scheme": {
            "id": selected_scheme.id,
            "scheme_name": selected_scheme.scheme_name,
            "category_slug": selected_scheme.category_slug,
            "interest_method": selected_scheme.interest_method,
            "interest_rate_annual": selected_scheme.interest_rate_annual,
            "min_down_payment_pct": selected_scheme.min_down_payment_pct,
            "min_down_payment_flat": selected_scheme.min_down_payment_flat,
            "min_down_payment_available": True,
            "min_down_payment": min_dp,
            "effective_date": selected_scheme.effective_date,
            "expiry_date": selected_scheme.expiry_date,
            "available_tenures": tenures,
            "special_offers": selected_scheme.special_offers,
            "offer_validity": selected_scheme.offer_validity,
            "eligibility_conditions": selected_scheme.eligibility_conditions,
            "official_source_url": selected_scheme.official_source_url,
            "source_document_ref": selected_scheme.source_document_ref,
            "last_verified_date": selected_scheme.last_verified_date,
            "verification_status": selected_scheme.verification_status,
        },
        "fee_rule": {
            "processing_fee_pct": pf_pct,
            "processing_fee_flat": pf_flat,
            "gst_rate_pct": gst_pct,
            "documentation_fee": doc_fee,
            "other_disclosed_charges": other_fee,
            "other_charges_label": fee_rule.other_charges_label if fee_rule else "Standard Charges",
            "is_verified": fee_rule.is_verified if fee_rule else False,
            "official_source_url": fee_rule.official_source_url if fee_rule else selected_scheme.official_source_url,
            "last_verified_date": fee_rule.last_verified_date if fee_rule else selected_scheme.last_verified_date,
        },
        "available_schemes": [
            {
                "id": s.id,
                "scheme_name": s.scheme_name,
                "category_slug": s.category_slug,
                "interest_method": s.interest_method,
                "interest_rate_annual": s.interest_rate_annual,
                "min_down_payment_available": (s.min_down_payment_pct is not None or s.min_down_payment_flat is not None) and s.verification_status == "Verified",
                "min_down_payment": calculate_minimum_down_payment(product_price, s.min_down_payment_pct or 0.0, s.min_down_payment_flat or 0.0) if (s.min_down_payment_pct is not None or s.min_down_payment_flat is not None) and s.verification_status == "Verified" else None,
                "available_tenures": s.get_tenures(),
                "special_offers": s.special_offers,
                "verification_status": s.verification_status,
            }
            for s in available_schemes
        ],
        "status": "Verified",
        "is_provisional": False,
        "calculation": calc,
    }


def analyze_all_finance_companies_for_comparison(
    db: Session,
    category_slug: str,
    product_name: str,
    product_price: float,
    customer_down_payment: float = 0.0,
    tenure_months: int = 12,
    selected_company_id: Optional[int] = None,
    selected_scheme_id: Optional[int] = None,
    additional_dealer_charges: float = 0.0,
) -> List[Dict[str, Any]]:
    """
    Evaluate ALL active finance companies & banks in the verified database
    using each company's own applicable schemes and compulsory minimum down payment.
    """
    companies = db.query(FinanceCompany).filter(FinanceCompany.is_active == True).order_by(FinanceCompany.name.asc()).all()
    today_iso = date.today().isoformat()
    results: List[Dict[str, Any]] = []

    for company in companies:
        all_schemes = db.query(FinanceScheme).filter(FinanceScheme.company_id == company.id).all()
        active_schemes = [s for s in all_schemes if not _is_offer_expired(s.expiry_date, today_iso)]
        matching = [s for s in active_schemes if s.category_slug == category_slug]
        general = [s for s in active_schemes if s.category_slug == "all"]
        available_schemes = matching + general

        if not available_schemes:
            results.append({
                "company": {
                    "id": company.id, "name": company.name,
                    "verified_entity_name": company.verified_entity_name,
                    "rbi_category": company.rbi_category,
                    "official_website": company.official_website,
                },
                "selected_scheme": None,
                "status": "Information not verified – check with the lender.",
                "is_provisional": True,
                "is_selected": company.id == selected_company_id,
                "calculation": None,
                "missing_reason": f"{company.name}: No verified financing scheme for category '{category_slug}'.",
            })
            continue

        # Pick customer's chosen scheme if this is the selected company; else best verified scheme
        chosen_scheme = None
        if company.id == selected_company_id and selected_scheme_id:
            chosen_scheme = next((s for s in available_schemes if s.id == selected_scheme_id), None)
        if not chosen_scheme:
            verified_pool = [s for s in available_schemes if s.verification_status == "Verified" and s.interest_rate_annual is not None]
            chosen_scheme = verified_pool[0] if verified_pool else available_schemes[0]

        min_dp_avail = (
            chosen_scheme.min_down_payment_pct is not None or chosen_scheme.min_down_payment_flat is not None
        ) and chosen_scheme.verification_status == "Verified"

        if not min_dp_avail or chosen_scheme.interest_rate_annual is None or chosen_scheme.verification_status != "Verified":
            results.append({
                "company": {
                    "id": company.id, "name": company.name,
                    "verified_entity_name": company.verified_entity_name,
                    "rbi_category": company.rbi_category,
                    "official_website": company.official_website,
                },
                "selected_scheme": {
                    "id": chosen_scheme.id,
                    "scheme_name": chosen_scheme.scheme_name,
                    "interest_method": chosen_scheme.interest_method,
                    "interest_rate_annual": chosen_scheme.interest_rate_annual,
                    "verification_status": chosen_scheme.verification_status,
                    "official_source_url": chosen_scheme.official_source_url,
                    "last_verified_date": chosen_scheme.last_verified_date,
                },
                "status": "Minimum down payment / rate information unavailable – verification required.",
                "is_provisional": True,
                "is_selected": company.id == selected_company_id,
                "calculation": None,
                "missing_reason": f"{company.name} ({chosen_scheme.scheme_name}): Verification status '{chosen_scheme.verification_status}'.",
            })
            continue

        scheme_min_dp = calculate_minimum_down_payment(
            product_price, chosen_scheme.min_down_payment_pct or 0.0, chosen_scheme.min_down_payment_flat or 0.0
        )
        effective_dp = min(product_price, max(float(customer_down_payment or 0.0), scheme_min_dp))
        tenures = chosen_scheme.get_tenures()
        eff_tenure = tenure_months if tenure_months in tenures else (tenures[0] if tenures else tenure_months)

        res = analyze_finance_company_scheme(
            db=db,
            company_id=company.id,
            category_slug=category_slug,
            product_name=product_name,
            product_price=product_price,
            down_payment=effective_dp,
            scheme_id=chosen_scheme.id,
            tenure_months=eff_tenure,
            additional_dealer_charges=additional_dealer_charges,
        )
        res["is_selected"] = (company.id == selected_company_id)
        results.append(res)

    return results


def build_offer_comparison(
    product_price: float,
    finance_analysis: Optional[Dict[str, Any]],
    card_analysis: Optional[Dict[str, Any]],
    additional_charges: List[Dict[str, Any]],
    all_finance_analyses: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Compare ALL available verified banks/finance companies, schemes, and eligible credit card offers
    alongside regular purchase without financing. Never selects a winner solely on lowest EMI.
    """
    extra_total = float(sum(_d(c.get("amount", 0)) for c in additional_charges))
    has_unverified_charges = any(c.get("verification_status") == "Requires Clarification" for c in additional_charges)

    rows: List[Dict[str, Any]] = []
    missing_information: List[str] = []
    is_provisional = has_unverified_charges

    if has_unverified_charges:
        missing_information.append("One or more dealer/agent additional charges require clarification.")

    finance_list = all_finance_analyses if all_finance_analyses is not None else ([finance_analysis] if finance_analysis else [])

    # 1. All Available Finance Companies & Bank Schemes
    for fa in finance_list:
        if not fa or not fa.get("company"):
            continue
        comp_name = fa["company"]["name"]
        is_selected = bool(fa.get("is_selected", fa is finance_analysis))

        if fa.get("calculation"):
            fc = fa["calculation"]
            sch = fa.get("selected_scheme") or {}
            rows.append({
                "option_key": f"finance_company_{fa['company']['id']}",
                "option_label": f"{comp_name} – {sch.get('scheme_name', 'EMI Scheme')}",
                "payment_method": "Finance Company EMI",
                "provider_name": comp_name,
                "scheme_or_card": sch.get("scheme_name", "EMI Scheme"),
                "category": "Finance Company EMI",
                "product_price": fc["product_price"],
                "discount": fc.get("merchant_discount", 0.0),
                "down_payment": fc["down_payment"],
                "financed_amount": fc["financed_amount"],
                "interest_rate": fc["interest_rate"],
                "interest_method": fc["scheme_type"],
                "interest": fc["total_interest"],
                "processing_fee": fc["processing_fee"],
                "gst": fc["gst_amount"],
                "other_lender_charges": fc["other_charges"],
                "agent_dealer_charges": extra_total,
                "cashback": 0.0,
                "monthly_emi": fc["monthly_emi"],
                "tenure_months": fc["duration_months"],
                "total_payment": fc["total_customer_payment"],
                "net_effective_cost": fc["total_customer_payment"],
                "is_selected": is_selected,
                "is_eligible": True,
                "is_provisional": has_unverified_charges,
                "notes": fc["calculation_method"],
                "source_url": sch.get("official_source_url", fa["company"].get("official_website", "")),
                "last_verified_date": sch.get("last_verified_date", ""),
            })
        elif fa.get("is_provisional"):
            is_provisional = True
            sch = fa.get("selected_scheme") or {}
            missing_information.append(fa.get("missing_reason") or f"{comp_name}: Missing verified rate or minimum down payment.")
            rows.append({
                "option_key": f"finance_company_{fa['company']['id']}",
                "option_label": f"{comp_name} – {sch.get('scheme_name', 'Unverified Scheme')}",
                "payment_method": "Finance Company EMI (Unverified)",
                "provider_name": comp_name,
                "scheme_or_card": sch.get("scheme_name", "Unverified Scheme"),
                "category": "Finance Company EMI",
                "product_price": product_price,
                "discount": 0.0,
                "down_payment": 0.0,
                "financed_amount": product_price,
                "interest_rate": None,
                "interest_method": sch.get("interest_method", "unverified"),
                "interest": 0.0,
                "processing_fee": 0.0,
                "gst": 0.0,
                "other_lender_charges": 0.0,
                "agent_dealer_charges": extra_total,
                "cashback": 0.0,
                "monthly_emi": 0.0,
                "tenure_months": 0,
                "total_payment": float(_qd(_d(product_price) + _d(extra_total))),
                "net_effective_cost": float(_qd(_d(product_price) + _d(extra_total))),
                "is_selected": is_selected,
                "is_eligible": False,
                "is_provisional": True,
                "notes": fa.get("status", "Information not verified – check with the lender."),
                "source_url": sch.get("official_source_url", fa["company"].get("official_website", "")),
                "last_verified_date": sch.get("last_verified_date", ""),
            })

    # 2. Credit Card Options (EMI, Instant Discount, No-Cost EMI, Cashback, Regular)
    if card_analysis and card_analysis.get("payment_options"):
        if card_analysis.get("has_unconfirmed_offers"):
            is_provisional = True
            missing_information.append("One or more credit card offers require merchant or card-variant confirmation.")
        for opt in card_analysis["payment_options"]:
            pm_map = {
                "card_instant_discount": "Credit Card Instant Discount",
                "card_emi": "Credit Card EMI",
                "card_no_cost_emi": "Credit Card No-Cost EMI",
                "card_cashback": "Credit Card Cashback",
                "regular_purchase": "Regular Payment",
            }
            rows.append({
                "option_key": opt["option_key"],
                "option_label": opt["option_label"],
                "payment_method": pm_map.get(opt["option_key"], "Credit Card"),
                "provider_name": card_analysis.get("primary_issuer", "Credit Card") if opt["option_key"].startswith("card_") else "Direct Payment",
                "scheme_or_card": opt["option_label"],
                "category": "Credit Card" if opt["option_key"].startswith("card_") else "Direct Purchase",
                "product_price": opt["original_price"],
                "discount": opt["instant_discount"],
                "down_payment": opt["down_payment"],
                "financed_amount": opt["financed_amount"],
                "interest_rate": None,
                "interest_method": opt["option_key"],
                "interest": opt["interest"],
                "processing_fee": opt["processing_fee"],
                "gst": opt["applicable_taxes"],
                "other_lender_charges": 0.0,
                "agent_dealer_charges": extra_total,
                "cashback": opt["cashback"],
                "monthly_emi": opt["monthly_emi"],
                "tenure_months": opt["tenure_months"],
                "total_payment": opt["total_amount_payable"],
                "net_effective_cost": opt["net_effective_cost"],
                "is_selected": False,
                "is_eligible": opt["is_eligible"],
                "is_provisional": opt["is_provisional"] or has_unverified_charges,
                "notes": opt["notes"],
                "source_url": "",
                "last_verified_date": "",
            })
    else:
        reg_total = float(_qd(_d(product_price) + _d(extra_total)))
        rows.append({
            "option_key": "regular_purchase",
            "option_label": "Regular Cash / UPI / Debit Purchase (No Financing)",
            "payment_method": "Regular Payment",
            "provider_name": "Direct Payment",
            "scheme_or_card": "Full Payment (No EMI)",
            "category": "Direct Purchase",
            "product_price": product_price,
            "discount": 0.0,
            "down_payment": product_price,
            "financed_amount": 0.0,
            "interest_rate": 0.0,
            "interest_method": "direct_purchase",
            "interest": 0.0,
            "processing_fee": 0.0,
            "gst": 0.0,
            "other_lender_charges": 0.0,
            "agent_dealer_charges": extra_total,
            "cashback": 0.0,
            "monthly_emi": 0.0,
            "tenure_months": 0,
            "total_payment": reg_total,
            "net_effective_cost": reg_total,
            "is_selected": False,
            "is_eligible": True,
            "is_provisional": has_unverified_charges,
            "notes": "Zero interest, zero processing fee, zero financing GST.",
            "source_url": "",
            "last_verified_date": "",
        })

    eligible_rows = [r for r in rows if r["is_eligible"]]
    verified_eligible_rows = [r for r in eligible_rows if not r["is_provisional"]]
    emi_rows = [r for r in eligible_rows if r["monthly_emi"] > 0]

    lowest_total_opt = min(verified_eligible_rows or eligible_rows, key=lambda x: x["net_effective_cost"]) if eligible_rows else None
    highest_total_opt = max(eligible_rows, key=lambda x: x["total_payment"]) if eligible_rows else None
    lowest_emi_opt = min(emi_rows, key=lambda x: x["monthly_emi"]) if emi_rows else None

    # Compute per-row savings vs highest total cost AND vs regular payment, then sort comparable options by effective cost
    reg_opt = next((r for r in rows if r["option_key"] == "regular_purchase"), None)
    regular_cost_val = reg_opt["net_effective_cost"] if reg_opt else product_price
    highest_total_val = highest_total_opt["total_payment"] if highest_total_opt else 0.0
    for r in rows:
        r["savings_vs_highest"] = float(_qd(_d(highest_total_val) - _d(r["net_effective_cost"]))) if r["is_eligible"] else 0.0
        r["savings_vs_regular"] = float(_qd(_d(regular_cost_val) - _d(r["net_effective_cost"]))) if r["is_eligible"] else 0.0

    # Sort comparable eligible options by net_effective_cost ascending; keep unverified/provisional at end
    rows.sort(key=lambda x: (0 if x["is_eligible"] else 1, 0 if not x["is_provisional"] else 1, x["net_effective_cost"]))

    fc_opt = next((r for r in rows if r.get("is_selected") and r["category"] == "Finance Company EMI"), None) or next((r for r in rows if r["category"] == "Finance Company EMI" and r["is_eligible"]), None)
    cc_opts = [r for r in eligible_rows if r["option_key"].startswith("card_")]
    best_cc_opt = min(cc_opts, key=lambda x: x["net_effective_cost"]) if cc_opts else None
    best_cc_emi_opt = min([r for r in cc_opts if r["monthly_emi"] > 0], key=lambda x: x["monthly_emi"]) if [r for r in cc_opts if r["monthly_emi"] > 0] else None

    fc_vs_cc_diff = None
    if fc_opt and best_cc_opt:
        fc_vs_cc_diff = float(_qd(_d(fc_opt["net_effective_cost"]) - _d(best_cc_opt["net_effective_cost"])))

    def _extra_fees(r: Dict[str, Any]) -> float:
        return float(_qd(_d(r["interest"]) + _d(r["processing_fee"]) + _d(r["gst"]) + _d(r["other_lender_charges"]) + _d(r["agent_dealer_charges"])))

    highest_charges_opt = max(eligible_rows, key=_extra_fees) if eligible_rows else None

    max_savings = 0.0
    if lowest_total_opt and highest_total_opt:
        max_savings = float(_qd(_d(highest_total_opt["total_payment"]) - _d(lowest_total_opt["net_effective_cost"])))

    # Holistic recommendation (never based solely on lowest EMI)
    if lowest_total_opt:
        rec_parts = [
            f"Lowest verified overall cost option is '{lowest_total_opt['option_label']}' at a net effective cost of ₹{lowest_total_opt['net_effective_cost']:,.2f}"
        ]
        if max_savings > 0 and highest_total_opt:
            rec_parts.append(
                f"saving ₹{max_savings:,.2f} compared to the highest-cost option '{highest_total_opt['option_label']}' (₹{highest_total_opt['total_payment']:,.2f})."
            )
        if lowest_emi_opt and lowest_emi_opt["option_key"] != lowest_total_opt["option_key"]:
            diff_val = float(_qd(_d(lowest_emi_opt["net_effective_cost"]) - _d(lowest_total_opt["net_effective_cost"])))
            rec_parts.append(
                f"Why total cost differs: '{lowest_emi_opt['option_label']}' has the lowest monthly EMI (₹{lowest_emi_opt['monthly_emi']:,.2f}/mo), "
                f"but costs ₹{diff_val:,.2f} more overall due to interest, processing fees, and GST."
            )
        if is_provisional:
            rec_parts.append("PROVISIONAL NOTICE: Some options or charges lack full verification and are flagged in Missing Information.")
        recommendation = " ".join(rec_parts)
    else:
        recommendation = "Insufficient verified options to compute a recommendation."

    return {
        "options": rows,
        "summary": {
            "lowest_total_cost_option": lowest_total_opt["option_label"] if lowest_total_opt else None,
            "lowest_total_cost_amount": lowest_total_opt["net_effective_cost"] if lowest_total_opt else 0.0,
            "lowest_monthly_emi_option": lowest_emi_opt["option_label"] if lowest_emi_opt else None,
            "lowest_monthly_emi_amount": lowest_emi_opt["monthly_emi"] if lowest_emi_opt else 0.0,
            "highest_total_cost_option": highest_total_opt["option_label"] if highest_total_opt else None,
            "highest_total_cost_amount": highest_total_opt["total_payment"] if highest_total_opt else 0.0,
            "highest_additional_charges_option": highest_charges_opt["option_label"] if highest_charges_opt else None,
            "highest_additional_charges_amount": _extra_fees(highest_charges_opt) if highest_charges_opt else 0.0,
            "best_eligible_offer": lowest_total_opt["option_label"] if lowest_total_opt else None,
            "estimated_max_savings": max_savings,
            "is_provisional": is_provisional,
            "missing_information": missing_information,
            "recommendation": recommendation,
            "finance_vs_credit_card": {
                "finance_total_cost": fc_opt["net_effective_cost"] if fc_opt else None,
                "credit_card_best_option": best_cc_opt["option_label"] if best_cc_opt else None,
                "credit_card_best_total_cost": best_cc_opt["net_effective_cost"] if best_cc_opt else None,
                "total_cost_difference": fc_vs_cc_diff,
                "finance_monthly_emi": fc_opt["monthly_emi"] if fc_opt else None,
                "credit_card_best_emi": best_cc_emi_opt["monthly_emi"] if best_cc_emi_opt else None,
                "finance_initial_payment": float(_qd(_d(fc_opt["down_payment"]) + _d(fc_opt["processing_fee"]) + _d(fc_opt["other_lender_charges"]))) if fc_opt else None,
                "credit_card_initial_payment": float(_qd(_d(best_cc_opt["down_payment"]) + _d(best_cc_opt["processing_fee"]))) if best_cc_opt else None,
                "finance_total_interest": fc_opt["interest"] if fc_opt else None,
                "credit_card_best_interest": best_cc_opt["interest"] if best_cc_opt else None,
            },
        },
    }


def build_transparency_report_v2(
    product_name: str,
    category_name: str,
    category_slug: str,
    product_price: float,
    finance_analysis: Optional[Dict[str, Any]],
    card_analysis: Optional[Dict[str, Any]],
    additional_charges: List[Dict[str, Any]],
    comparison: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build the complete 8-section (A through H) ClearEMI 2.0 Final Financial Transparency Report.
    """
    verified_items: List[str] = []
    unverified_items: List[str] = []
    missing_items: List[str] = []
    source_links: List[Dict[str, str]] = []

    # Section A: Customer Product Information
    sec_a = {
        "product_name": product_name,
        "product_category": category_name,
        "category_slug": category_slug,
        "product_cash_price": product_price,
    }

    # Section B: Selected Finance Company
    if finance_analysis and finance_analysis.get("company"):
        comp = finance_analysis["company"]
        sch = finance_analysis.get("selected_scheme") or {}
        sec_b = {
            "company_name": comp["name"],
            "verified_entity_name": comp["verified_entity_name"],
            "rbi_category": comp["rbi_category"],
            "scheme_name": sch.get("scheme_name", "Not Selected"),
            "interest_rate": sch.get("interest_rate_annual"),
            "interest_method": sch.get("interest_method", "Unknown"),
            "minimum_down_payment": sch.get("min_down_payment", 0.0),
            "tenure_months": finance_analysis["calculation"]["duration_months"] if finance_analysis.get("calculation") else 0,
            "verification_status": sch.get("verification_status", "Unverified"),
        }
        if sch.get("official_source_url"):
            source_links.append({
                "title": f"{comp['name']} – {sch.get('scheme_name', 'Schedule')}",
                "url": sch["official_source_url"],
                "document_ref": sch.get("source_document_ref", "Official Lender Schedule"),
                "last_verified_date": sch.get("last_verified_date", "2026-11-15"),
            })
        if sch.get("verification_status") == "Verified" and sch.get("interest_rate_annual") is not None:
            verified_items.append(f"{comp['name']} scheme '{sch.get('scheme_name')}' verified ({sch.get('interest_rate_annual')}% p.a., {sch.get('interest_method')}).")
        else:
            unverified_items.append(f"{comp['name']} scheme '{sch.get('scheme_name')}' lacks verified rate/fee details – verify directly with lender.")
    else:
        sec_b = {"company_name": "None Selected", "verification_status": "Skipped"}
        missing_items.append("No finance company scheme selected.")

    # Section C: Credit Card Information
    if card_analysis and card_analysis.get("evaluated_cards"):
        sec_c = {
            "has_credit_card": True,
            "cards": [
                {
                    "bank_name": c["bank_name"],
                    "variant_category": c["variant_category"],
                    "card_name": c["card_name"],
                }
                for c in card_analysis["evaluated_cards"]
            ],
            "available_offers": card_analysis.get("offer_evaluations", []),
            "expired_offers_excluded": len(card_analysis.get("expired_offers_filtered", [])),
        }
        for ev in card_analysis.get("offer_evaluations", []):
            source_links.append({
                "title": f"{ev['issuer_name']} – {ev['offer_title']}",
                "url": ev["official_offer_url"],
                "document_ref": ev["source_document"],
                "last_verified_date": ev["last_verified_date"],
            })
            if ev["eligibility_status"] == STATUS_ELIGIBLE:
                verified_items.append(f"Credit card offer '{ev['offer_title']}' verified eligible.")
            elif ev["eligibility_status"] == STATUS_CANNOT_CONFIRM:
                unverified_items.append(f"Credit card offer '{ev['offer_title']}' cannot be confirmed without merchant/card confirmation.")
    else:
        sec_c = {"has_credit_card": False, "cards": [], "available_offers": [], "expired_offers_excluded": 0}

    # Section D: Charge Breakdown
    calc_obj = finance_analysis.get("calculation") if finance_analysis else None
    dealer_sum = float(sum(_qd(_d(c["amount"])) for c in additional_charges if c["classification_category"] == "Dealer charges"))
    agent_sum = float(sum(_qd(_d(c["amount"])) for c in additional_charges if c["classification_category"] == "Agent service charges"))
    other_extra_sum = float(sum(_qd(_d(c["amount"])) for c in additional_charges if c["classification_category"] not in {"Dealer charges", "Agent service charges"}))
    sec_d = {
        "processing_fee": calc_obj["processing_fee"] if calc_obj else 0.0,
        "gst": calc_obj["gst_amount"] if calc_obj else 0.0,
        "documentation_charges": calc_obj["documentation_charges"] if calc_obj else 0.0,
        "other_lender_charges": calc_obj["convenience_fee"] if calc_obj else 0.0,
        "dealer_charges": dealer_sum,
        "agent_charges": agent_sum,
        "other_additional_costs": other_extra_sum,
        "itemized_additional_charges": additional_charges,
    }
    for ch in additional_charges:
        if ch["verification_status"] == "Verified":
            verified_items.append(f"Charge '{ch['charge_name']}' (₹{ch['amount']:,.2f}) verified.")
        else:
            unverified_items.append(f"Additional charge '{ch['charge_name']}' (₹{ch['amount']:,.2f}) classified as '{ch['classification_category']}' requires clarification.")

    # Section E: Financial Calculations
    sec_e = {
        "financed_amount": calc_obj["financed_amount"] if calc_obj else 0.0,
        "monthly_emi": calc_obj["monthly_emi"] if calc_obj else 0.0,
        "total_interest": calc_obj["total_interest"] if calc_obj else 0.0,
        "total_repayment": calc_obj["total_repayment"] if calc_obj else 0.0,
        "total_customer_payment": calc_obj["total_customer_payment"] if calc_obj else float(_qd(_d(product_price) + _d(dealer_sum + agent_sum + other_extra_sum))),
        "additional_amount_over_cash_price": calc_obj["additional_amount"] if calc_obj else float(_qd(_d(dealer_sum + agent_sum + other_extra_sum))),
    }

    # Section F: Offer Comparison
    sec_f = comparison

    # Section G: Verification Report
    sec_g = {
        "verified_information": verified_items,
        "unverified_information": unverified_items,
        "missing_information": missing_items,
        "official_source_links": source_links,
        "is_provisional": comparison["summary"]["is_provisional"],
    }

    # Section H: Final Explanation
    comp_sum = comparison["summary"]
    sec_h = {
        "summary_headline": comp_sum["recommendation"],
        "key_takeaways": [
            f"Product cash price is ₹{product_price:,.2f} under '{category_name}'.",
            f"Selected financing cost (if financed via {sec_b.get('company_name')}): Monthly EMI ₹{sec_e['monthly_emi']:,.2f}, Total Customer Payment ₹{sec_e['total_customer_payment']:,.2f}.",
            f"Lowest total cost option: {comp_sum['lowest_total_cost_option']} (₹{comp_sum['lowest_total_cost_amount']:,.2f}).",
            "Before signing any EMI agreement, request the mandatory 1-page Key Fact Statement (KFS) under RBI Circular RBI/2023-24/130 and confirm no optional insurance was bundled without consent.",
        ],
    }

    return {
        "A_customer_product_info": sec_a,
        "B_selected_finance_company": sec_b,
        "C_credit_card_info": sec_c,
        "D_charge_breakdown": sec_d,
        "E_financial_calculations": sec_e,
        "F_offer_comparison": sec_f,
        "G_verification_report": sec_g,
        "H_final_explanation": sec_h,
    }


def build_purchase_invoice(
    product_name: str,
    category_name: str,
    product_price: float,
    finance_analysis: Optional[Dict[str, Any]],
    card_analysis: Optional[Dict[str, Any]],
    comparison: Dict[str, Any],
    has_credit_card: bool = False,
    selected_cards: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """
    Build the ClearEMI 4-Step Final Purchase Cost Invoice (Estimated Purchase Cost / Quotation)
    across Sections 1-6 + the 10-question Shop Checklist Summary using Decimal precision.
    """
    today_iso = date.today().isoformat()
    inv_ref = f"CEMI-EST-{today_iso.replace('-', '')}-{uuid.uuid4().hex[:6].upper()}"

    comp_obj = (finance_analysis or {}).get("company") or {}
    sch_obj = (finance_analysis or {}).get("selected_scheme") or {}
    calc_obj = (finance_analysis or {}).get("calculation")
    comp_sum = comparison.get("summary", {})
    all_opts = comparison.get("options", [])

    p_dec = _qd(_d(product_price))
    fin_available = bool(calc_obj)
    min_dp_available = bool(sch_obj.get("min_down_payment_available", False))

    # Card offers summary
    selected_cards = selected_cards or []
    card_label = (
        ", ".join([f"{c.get('bank_name', '')} — {c.get('card_name') or c.get('variant_category', '')}".strip(" —") for c in selected_cards])
        if has_credit_card and selected_cards
        else "Not Applicable"
    )
    cc_payment_options = (card_analysis or {}).get("payment_options", [])
    cc_only_opts = [o for o in cc_payment_options if o.get("option_key", "").startswith("card_") and o.get("is_eligible")]
    best_cc_opt = min(cc_only_opts, key=lambda x: x["net_effective_cost"]) if cc_only_opts else None
    best_cc_discount = float((card_analysis or {}).get("best_instant_discount", 0.0) or 0.0) if has_credit_card else 0.0
    best_cc_cashback = float((card_analysis or {}).get("best_cashback", 0.0) or 0.0) if has_credit_card else 0.0

    # Regular payment calculation
    reg_opt = next((o for o in all_opts if o.get("option_key") == "regular_purchase"), None)
    reg_total = float(_qd(_d(reg_opt["total_payment"]))) if reg_opt else float(p_dec)

    # Finance metrics (if verified)
    if fin_available:
        min_dp_val = float(sch_obj.get("min_down_payment") or 0.0)
        min_dp_pct = float(sch_obj.get("min_down_payment_pct") or 0.0)
        selected_dp = float(calc_obj["down_payment"])
        financed_amt = float(calc_obj["financed_amount"])
        int_rate = calc_obj["interest_rate"]
        int_method = calc_obj["scheme_type"]
        tenure_m = int(calc_obj["duration_months"])
        total_interest = float(calc_obj["total_interest"])
        pf_amt = float(calc_obj["processing_fee"])
        gst_on_fees = float(calc_obj["gst_on_fees"])
        gst_on_int = float(calc_obj.get("gst_on_interest") or 0.0)
        gst_total = float(calc_obj["gst_amount"])
        other_compulsory = float(calc_obj["other_charges"])
        total_finance_charges = float(_qd(_d(total_interest) + _d(pf_amt) + _d(gst_total) + _d(other_compulsory)))
        monthly_emi = float(calc_obj["monthly_emi"])
        total_emi_repayment = float(calc_obj["total_repayment"])
        total_customer_payment = float(calc_obj["total_customer_payment"])
        immediate_required = float(_qd(_d(selected_dp) + _d(pf_amt) + _d(gst_on_fees) + _d(other_compulsory)))
        compulsory_additional_charges = float(_qd(_d(pf_amt) + _d(gst_total) + _d(other_compulsory)))
    else:
        min_dp_val = None
        min_dp_pct = sch_obj.get("min_down_payment_pct")
        selected_dp = 0.0
        financed_amt = float(p_dec)
        int_rate = sch_obj.get("interest_rate_annual")
        int_method = sch_obj.get("interest_method", "unavailable")
        tenure_m = 0
        total_interest = 0.0
        pf_amt = 0.0
        gst_on_fees = 0.0
        gst_on_int = 0.0
        gst_total = 0.0
        other_compulsory = 0.0
        total_finance_charges = 0.0
        monthly_emi = 0.0
        total_emi_repayment = 0.0
        total_customer_payment = float(_qd(_d(best_cc_opt["total_amount_payable"]))) if best_cc_opt else reg_total
        immediate_required = float(_qd(_d(best_cc_opt["total_amount_payable"]))) if (best_cc_opt and best_cc_opt.get("monthly_emi", 0) == 0) else reg_total
        compulsory_additional_charges = float(_qd(_d(best_cc_opt["processing_fee"]) + _d(best_cc_opt["applicable_taxes"]))) if best_cc_opt else 0.0

    # Invoice effective final cost & comparison vs regular purchase
    effective_final_cost = total_customer_payment
    diff_vs_regular = float(_qd(_d(effective_final_cost) - _d(reg_total)))

    lowest_opt_label = comp_sum.get("lowest_total_cost_option") or "Regular Payment"
    lowest_opt_amt = float(comp_sum.get("lowest_total_cost_amount") or reg_total)
    lowest_emi_label = comp_sum.get("lowest_monthly_emi_option")
    lowest_emi_amt = float(comp_sum.get("lowest_monthly_emi_amount") or 0.0)

    is_provisional = bool(comp_sum.get("is_provisional") or not fin_available)
    inv_status = "Provisional" if is_provisional else "Verified"

    # Official source references
    sources: List[Dict[str, str]] = []
    if sch_obj.get("official_source_url"):
        sources.append({
            "provider": comp_obj.get("name", "Lender"),
            "title": sch_obj.get("scheme_name", "Financing Schedule"),
            "url": sch_obj["official_source_url"],
            "document_ref": sch_obj.get("source_document_ref", "Official Schedule"),
            "last_verified_date": sch_obj.get("last_verified_date", today_iso),
        })
    for ev in (card_analysis or {}).get("offer_evaluations", []):
        if ev.get("is_eligible") and ev.get("official_offer_url"):
            sources.append({
                "provider": ev.get("issuer_name", "Bank"),
                "title": ev.get("offer_title", "Card Offer"),
                "url": ev["official_offer_url"],
                "document_ref": ev.get("source_document", "Official Bank T&C"),
                "last_verified_date": ev.get("last_verified_date", today_iso),
            })

    # Active primary instant discount displayed on invoice Section 2
    invoice_instant_discount = best_cc_discount if (not fin_available and best_cc_discount > 0) else 0.0
    discounted_price = float(_qd(p_dec - _d(invoice_instant_discount)))

    sec_1 = {
        "product_name": product_name,
        "product_category": category_name,
        "product_price": float(p_dec),
        "finance_company": comp_obj.get("name", "Not Selected"),
        "credit_card_availability": "YES" if has_credit_card else "NO",
        "selected_bank_card": card_label,
        "selected_scheme": sch_obj.get("scheme_name", "None Selected"),
    }

    sec_2 = {
        "original_product_price": float(p_dec),
        "eligible_instant_discount": invoice_instant_discount,
        "discounted_product_price": discounted_price,
        "minimum_down_payment": min_dp_val,
        "minimum_down_payment_pct": min_dp_pct,
        "minimum_down_payment_available": min_dp_available,
        "minimum_down_payment_note": "Minimum down payment requires verification." if not min_dp_available else f"Verified rule from {comp_obj.get('name', 'lender')} ({sch_obj.get('last_verified_date', today_iso)})",
        "selected_down_payment": selected_dp,
        "financed_amount": financed_amt,
        "price_tax_note": "Taxes included in quoted product cash price are not added twice; only financing-specific fees & GST apply below.",
    }

    sec_3 = {
        "calculation_available": fin_available,
        "interest_rate": int_rate,
        "interest_method": int_method,
        "loan_tenure": tenure_m,
        "total_interest": total_interest,
        "processing_fee": pf_amt,
        "gst_on_processing_fee": gst_on_fees,
        "gst_on_interest": gst_on_int,
        "gst_total": gst_total,
        "other_compulsory_lender_charges": other_compulsory,
        "total_finance_charges": total_finance_charges,
    }

    sec_4 = {
        "calculation_available": fin_available,
        "monthly_emi": monthly_emi,
        "number_of_emis": tenure_m,
        "total_emi_repayment": total_emi_repayment,
        "down_payment": selected_dp,
        "total_customer_payment": total_customer_payment,
        "schedule_summary": (calc_obj or {}).get("schedule", [])[:6],
    }

    sec_5 = {
        "applicable": bool(has_credit_card),
        "eligible_instant_discount": best_cc_discount,
        "cashback": best_cc_cashback,
        "best_card_option": best_cc_opt["option_label"] if best_cc_opt else "No eligible promotional card offer matched",
        "emi_interest": best_cc_opt["interest"] if best_cc_opt else 0.0,
        "processing_fee": best_cc_opt["processing_fee"] if best_cc_opt else 0.0,
        "gst_and_taxes": best_cc_opt["applicable_taxes"] if best_cc_opt else 0.0,
        "final_card_payment_cost": best_cc_opt["net_effective_cost"] if best_cc_opt else reg_total,
        "all_card_options": cc_payment_options,
    }

    sec_6 = {
        "immediate_amount_required": immediate_required,
        "down_payment_required": selected_dp,
        "monthly_emi": monthly_emi,
        "total_interest": total_interest,
        "total_compulsory_charges": compulsory_additional_charges,
        "total_payment": total_customer_payment,
        "eligible_cashback": best_cc_cashback if (not fin_available and best_cc_cashback > 0) else 0.0,
        "best_available_cashback": best_cc_cashback,
        "effective_final_cost": effective_final_cost,
        "regular_payment_cost": reg_total,
        "difference_compared_with_regular_payment": diff_vs_regular,
        "lowest_effective_cost_option": lowest_opt_label,
        "lowest_effective_cost_amount": lowest_opt_amt,
        "lowest_monthly_emi_option": lowest_emi_label,
        "lowest_monthly_emi_amount": lowest_emi_amt,
    }

    checklist_10 = [
        {
            "q": "1. How much money should you have available immediately?",
            "a": (
                f"₹{immediate_required:,.2f} (Down Payment ₹{selected_dp:,.2f} + Upfront Lender Fees & GST ₹{float(_qd(_d(pf_amt) + _d(gst_on_fees) + _d(other_compulsory))):,.2f})"
                if fin_available
                else f"₹{immediate_required:,.2f} (Estimated immediate payable amount under best available non-provisional option)"
            ),
        },
        {
            "q": "2. What is the minimum down payment?",
            "a": (
                f"₹{min_dp_val:,.2f}" + (f" ({min_dp_pct}% compulsory rule)" if min_dp_pct else " (Zero down payment scheme)")
                if min_dp_available and min_dp_val is not None
                else "Minimum down payment requires verification."
            ),
        },
        {
            "q": "3. What is the expected monthly EMI?",
            "a": f"₹{monthly_emi:,.2f} / month" if fin_available else "Pending scheme verification",
        },
        {
            "q": "4. How many months must you pay?",
            "a": f"{tenure_m} months" if fin_available else "Pending scheme verification",
        },
        {
            "q": "5. What is the total interest?",
            "a": f"₹{total_interest:,.2f}" + (" (Merchant subsidises nominal bank interest under No-Cost EMI)" if int_method == "no_cost_emi" else "") if fin_available else "Pending verification",
        },
        {
            "q": "6. What are the compulsory additional charges?",
            "a": f"₹{compulsory_additional_charges:,.2f} (Processing Fee ₹{pf_amt:,.2f} + GST ₹{gst_total:,.2f} + Documentation/Other Lender Fees ₹{other_compulsory:,.2f})" if fin_available else f"₹{compulsory_additional_charges:,.2f}",
        },
        {
            "q": "7. What is the total amount the customer will pay?",
            "a": f"₹{total_customer_payment:,.2f} (Down Payment ₹{selected_dp:,.2f} + {tenure_m} EMIs totalling ₹{total_emi_repayment:,.2f} + Compulsory Fees & GST ₹{compulsory_additional_charges:,.2f})" if fin_available else f"₹{total_customer_payment:,.2f}",
        },
        {
            "q": "8. Is there a verified eligible discount?",
            "a": (
                f"Yes — up to ₹{best_cc_discount:,.2f} instant card discount on eligible bank card option"
                if best_cc_discount > 0
                else ("No instant discount (merchant interest subvention applies on No-Cost EMI)" if int_method == "no_cost_emi" else "No verified upfront discount matched")
            ),
        },
        {
            "q": "9. Is there any qualifying cashback?",
            "a": (
                f"Yes — ₹{best_cc_cashback:,.2f} post-purchase cashback (credited after statement/cycle; not deducted upfront)"
                if best_cc_cashback > 0
                else "No qualifying cashback matched"
            ),
        },
        {
            "q": "10. Which available payment method has the lowest effective total cost?",
            "a": f"{lowest_opt_label} at ₹{lowest_opt_amt:,.2f}",
        },
    ]

    return {
        "document_label": "Estimated Purchase Cost / Quotation",
        "invoice_ref": inv_ref,
        "generated_date": today_iso,
        "verification_status": inv_status,
        "is_provisional": is_provisional,
        "disclaimer": (
            "Estimated Purchase Cost / Quotation (not a seller-issued tax invoice). "
            "This is an estimated purchase-cost quotation based on the financial information currently available. "
            "Confirm the final amount, scheme eligibility and all charges with the seller and finance provider before making payment."
        ),
        "section_1_product_info": sec_1,
        "section_2_price_breakdown": sec_2,
        "section_3_finance_charges": sec_3,
        "section_4_emi_details": sec_4,
        "section_5_credit_card_details": sec_5,
        "section_6_final_summary": sec_6,
        "regular_payment_summary": {
            "product_price": float(p_dec),
            "instant_discount": reg_opt["discount"] if reg_opt else 0.0,
            "immediate_payable": reg_total,
            "taxes_note": "Included in quoted product price unless seller specifies extra statutory levies.",
            "final_total_cost": reg_total,
        },
        "shop_checklist_10": checklist_10,
        "official_sources": sources,
    }


def build_complaint_draft(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a formal, editable consumer complaint draft for an unexplained or disputed extra charge.
    Never claims the complaint was automatically submitted.
    """
    today_str = date.today().isoformat()
    customer_name = (payload.get("customer_name") or payload.get("full_name") or "").strip()
    customer_email = (payload.get("customer_email") or payload.get("email") or "").strip()
    customer_phone = (payload.get("customer_phone") or payload.get("phone") or "").strip()
    company = (payload.get("company_or_bank") or "").strip()
    dealer = (payload.get("dealer_or_merchant") or "").strip() or "Not specified"
    product = (payload.get("product_name") or "").strip()
    purchase_date = (payload.get("purchase_date") or "").strip() or "Not specified"
    invoice_no = (payload.get("invoice_number") or payload.get("bill_or_invoice_number") or "").strip() or "Not specified"
    txn_amount = float(payload.get("transaction_amount", 0.0) or 0.0)
    charge_name = (payload.get("extra_charge_name") or "").strip()
    charge_amt = float(payload.get("extra_charge_amount", 0.0) or 0.0)
    issue_desc = (payload.get("issue_description") or "").strip()
    was_informed = "Yes" if payload.get("was_informed") else "No"
    was_agreed = "Yes" if (payload.get("was_agreed") or payload.get("did_agree")) else "No"
    resolution_raw = (payload.get("preferred_resolution") or "Clarification").strip()
    resolution_map = {
        "refund_request": "Refund Request",
        "clarification": "Written Clarification & Fee Breakdown",
        "correction": "Loan / Bill Correction",
    }
    resolution = resolution_map.get(resolution_raw, resolution_raw)
    evidence_list = payload.get("supporting_files") or payload.get("supporting_evidence") or []

    evidence_text = "\n".join([f"  - {item}" for item in evidence_list]) if evidence_list else "  - Uploaded Invoice / Loan Statement"

    draft_text = f"""Date: {today_str}

To,
The Grievance Redressal Officer / Nodal Officer,
{company}
(CC: Store / Merchant / Dealer: {dealer})

Subject: Formal Request for {resolution} Regarding Disputed Charge '{charge_name}' (₹{charge_amt:,.2f}) – Invoice/Loan Ref: {invoice_no}

Dear Sir/Madam,

I am writing to formally raise a concern regarding an additional charge billed in my recent financing transaction with {company}.

1. Customer & Transaction Details:
- Customer Name: {customer_name}
- Email Address: {customer_email}{f'{chr(10)}- Contact Number: {customer_phone}' if customer_phone else ''}
- Product Purchased: {product}
- Purchase Date: {purchase_date}
- Dealer / Merchant Name: {dealer}
- Bill / Invoice / Loan Reference: {invoice_no}
- Total Transaction Value: ₹{txn_amount:,.2f}

2. Disputed Extra Charge Details:
- Charge Name: {charge_name}
- Charge Amount: ₹{charge_amt:,.2f}
- Was I informed about this charge before signing? {was_informed}
- Did I explicitly agree/consent to this charge? {was_agreed}
- Description of Issue: {issue_desc}

3. Regulatory & Transparency Reference:
Under Reserve Bank of India (RBI) Harmonised Key Fact Statement (KFS) Guidelines (RBI/2023-24/130), all applicable fees, charges, and optional add-ons must be explicitly disclosed in the Key Fact Statement before execution, and optional insurance or ancillary services require affirmative customer consent.

4. Supporting Evidence Attached / Referenced:
{evidence_text}

5. Requested Resolution:
I kindly request a {resolution} for the above charge of ₹{charge_amt:,.2f} along with a written copy of the signed Key Fact Statement (KFS) and itemized fee schedule within 7 working days. If unresolved within 30 days, I reserve the right to escalate this matter to the RBI Integrated Ombudsman Scheme (cms.rbi.org.in).

Sincerely,
{customer_name}
{customer_email}
"""

    grievance_channel = {
        "company_channel": f"Email or submit this draft directly to {company}'s Official Grievance Redressal Officer / Customer Care portal with your invoice and payment receipt.",
        "rbi_ombudsman": "RBI Integrated Ombudsman Portal: https://cms.rbi.org.in | Toll-Free Helpline: 14448 (if unresolved after 30 days).",
        "consumer_helpline": "National Consumer Helpline (NCH): https://consumerhelpline.gov.in | Toll-Free: 1915.",
        "important_note": "ClearEMI prepares your complaint draft and does NOT automatically submit complaints on your behalf unless you submit it via the lender's official portal.",
    }

    return {
        "complaint_draft": draft_text,
        "draft_text": draft_text,
        "grievance_channel": grievance_channel,
        "generated_date": today_str,
    }
