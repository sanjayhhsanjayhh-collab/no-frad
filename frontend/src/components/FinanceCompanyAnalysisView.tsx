import { useState, useEffect } from 'react';
import {
  Building2, Search, CheckCircle2, AlertTriangle, ExternalLink, Plus, Trash2,
  CreditCard, ShieldCheck, XCircle, GitCompare, RefreshCw, Download, Printer,
  FileSpreadsheet, Shield, ArrowRight, Receipt, Banknote, Sparkles, Clock
} from 'lucide-react';
import {
  fetchCategoriesV2, fetchFinanceCompaniesV2, fetchCardIssuersV2,
  analyzeCreditCardsV2, comparePurchaseV2, exportTransparencyPdfV2,
  exportPurchaseInvoicePdfV2
} from '../api';
import type {
  ProductCategoryV2, FinanceCompanyV2, CreditCardIssuerV2, PurchaseWorkflowState,
  SelectedCardInputV2, OfferEvaluationV2
} from '../api';
import type { AppTab } from './Navbar';

interface Props {
  workflow: PurchaseWorkflowState;
  setWorkflow: React.Dispatch<React.SetStateAction<PurchaseWorkflowState>>;
  onNavigate: (tab: AppTab) => void;
}

const VARIANT_CATEGORIES = [
  'Regular credit card',
  'Premium credit card',
  'Shopping or co-branded card',
  'Other / Unknown',
];

const formatINR = (val: number | null | undefined) => {
  if (val === null || val === undefined || Number.isNaN(val)) return 'Verification Required';
  return `₹${Number(val).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
};

export const FinanceCompanyAnalysisView = ({ workflow, setWorkflow, onNavigate }: Props) => {
  const [categories, setCategories] = useState<ProductCategoryV2[]>([]);
  const [companies, setCompanies] = useState<FinanceCompanyV2[]>([]);
  const [issuers, setIssuers] = useState<CreditCardIssuerV2[]>([]);
  const [companySearch, setCompanySearch] = useState('');
  const [loading, setLoading] = useState(false);
  const [cardLoading, setCardLoading] = useState(false);
  const [downloadingInvoicePdf, setDownloadingInvoicePdf] = useState(false);
  const [downloadingComparisonPdf, setDownloadingComparisonPdf] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Step 2: Credit card selector inputs
  const [selectedBank, setSelectedBank] = useState('HDFC Bank');
  const [selectedVariant, setSelectedVariant] = useState('Regular credit card');
  const [cardName, setCardName] = useState('');

  useEffect(() => {
    fetchCategoriesV2().then(setCategories).catch(console.error);
    fetchCardIssuersV2().then(setIssuers).catch(console.error);
  }, []);

  useEffect(() => {
    fetchFinanceCompaniesV2(companySearch, workflow.categorySlug, workflow.productPrice)
      .then((list) => {
        setCompanies(list);
        if (list.length > 0) {
          const activeCompany = list.find((c) => c.id === workflow.financeCompanyId) || list[0];
          const activeScheme = activeCompany.schemes.find((s) => s.id === workflow.schemeId) || activeCompany.schemes[0];
          const minDp =
            activeScheme &&
            activeScheme.verification_status === 'Verified' &&
            activeScheme.min_down_payment_available &&
            activeScheme.min_down_payment !== null
              ? activeScheme.min_down_payment
              : 0;
          if (!workflow.financeCompanyId) {
            setWorkflow((prev) => ({
              ...prev,
              financeCompanyId: activeCompany.id,
              schemeId: activeScheme ? activeScheme.id : null,
              tenureMonths: activeScheme?.available_tenures[0] || 6,
              downPayment: Math.max(prev.downPayment, minDp),
            }));
          }
        }
      })
      .catch(console.error);
  }, [companySearch, workflow.categorySlug, workflow.productPrice]);

  const selectedCompany = companies.find((c) => c.id === workflow.financeCompanyId) || null;
  const selectedScheme = selectedCompany?.schemes.find((s) => s.id === workflow.schemeId) || selectedCompany?.schemes[0] || null;
  const minDpAvailable = Boolean(
    selectedScheme &&
      selectedScheme.verification_status === 'Verified' &&
      selectedScheme.min_down_payment_available &&
      selectedScheme.min_down_payment !== null
  );
  const minDownPayment = minDpAvailable && selectedScheme?.min_down_payment !== null ? selectedScheme!.min_down_payment : 0;
  const financedAmount = Math.max(0, (workflow.productPrice || 0) - (workflow.downPayment || 0));
  const currentIssuer = issuers.find((i) => i.name === selectedBank);

  // Automatically align down payment if company/scheme/category minimum rises above current downPayment
  useEffect(() => {
    if (!minDpAvailable) return;
    if (workflow.downPayment < minDownPayment || workflow.downPayment > workflow.productPrice) {
      setWorkflow((prev) => ({
        ...prev,
        downPayment: Math.max(minDownPayment, Math.min(prev.downPayment, prev.productPrice)),
      }));
    }
  }, [minDpAvailable, minDownPayment, workflow.financeCompanyId, workflow.schemeId, workflow.categorySlug]);

  // Sync card issuer/variant defaults
  useEffect(() => {
    if (workflow.hasCreditCard !== true || workflow.cards.length === 0 || workflow.productPrice <= 0) {
      return;
    }
    setCardLoading(true);
    analyzeCreditCardsV2({
      cards: workflow.cards,
      category_slug: workflow.categorySlug,
      product_price: workflow.productPrice,
      tenure_months: workflow.tenureMonths || 6,
      merchant_name: '',
      additional_dealer_charges: 0,
    })
      .then((res) => setWorkflow((prev) => ({ ...prev, cardAnalysis: res })))
      .catch(console.error)
      .finally(() => setCardLoading(false));
  }, [workflow.hasCreditCard, workflow.cards, workflow.categorySlug, workflow.productPrice, workflow.tenureMonths]);

  const handleSelectCompany = (fc: FinanceCompanyV2) => {
    const preferredScheme = fc.schemes.find((s) => s.matches_selected_category !== false) || fc.schemes[0] || null;
    const isVerifiedDp =
      preferredScheme &&
      preferredScheme.verification_status === 'Verified' &&
      preferredScheme.min_down_payment_available &&
      preferredScheme.min_down_payment !== null;
    const minDp = isVerifiedDp ? preferredScheme!.min_down_payment! : 0;
    setErrorMsg(null);
    setWorkflow((prev) => ({
      ...prev,
      financeCompanyId: fc.id,
      schemeId: preferredScheme ? preferredScheme.id : null,
      tenureMonths: preferredScheme?.available_tenures[0] || 12,
      downPayment: Math.max(minDp, Math.min(prev.downPayment, prev.productPrice)),
    }));
  };

  const handleSelectScheme = (schemeId: number) => {
    const sch = selectedCompany?.schemes.find((s) => s.id === schemeId);
    const isVerifiedDp =
      sch &&
      sch.verification_status === 'Verified' &&
      sch.min_down_payment_available &&
      sch.min_down_payment !== null;
    const minDp = isVerifiedDp ? sch!.min_down_payment! : 0;
    setErrorMsg(null);
    setWorkflow((prev) => ({
      ...prev,
      schemeId,
      tenureMonths: sch?.available_tenures.includes(prev.tenureMonths)
        ? prev.tenureMonths
        : (sch?.available_tenures[0] || 12),
      downPayment: Math.max(minDp, Math.min(prev.downPayment, prev.productPrice)),
    }));
  };

  const handleSetHasCard = (hasCard: boolean) => {
    setWorkflow((prev) => ({
      ...prev,
      hasCreditCard: hasCard,
      cardAnalysis: hasCard ? prev.cardAnalysis : null,
      cards: hasCard
        ? (prev.cards.length > 0
            ? prev.cards
            : [{ bank_name: selectedBank, variant_category: selectedVariant, card_name: cardName.trim() || selectedVariant }])
        : [],
    }));
  };

  const syncPrimaryCardSelection = (nextBank: string, nextVariant: string, nextName: string) => {
    setWorkflow((prev) => {
      const updatedPrimary: SelectedCardInputV2 = {
        bank_name: nextBank,
        variant_category: nextVariant,
        card_name: nextName.trim() || nextVariant,
      };
      const rest = prev.cards.slice(1);
      return {
        ...prev,
        hasCreditCard: true,
        cards: [updatedPrimary, ...rest],
      };
    });
  };

  const handleAddCard = () => {
    const newCard: SelectedCardInputV2 = {
      bank_name: selectedBank,
      variant_category: selectedVariant,
      card_name: cardName.trim() || selectedVariant,
    };
    setWorkflow((prev) => {
      const alreadyExists = prev.cards.some(
        (c) => c.bank_name === newCard.bank_name && c.variant_category === newCard.variant_category && c.card_name === newCard.card_name
      );
      if (alreadyExists) return prev;
      return {
        ...prev,
        hasCreditCard: true,
        cards: [...prev.cards, newCard],
      };
    });
  };

  const handleRemoveCard = (idx: number) => {
    setWorkflow((prev) => ({
      ...prev,
      cards: prev.cards.filter((_, i) => i !== idx),
    }));
  };

  const step3ProductValid = Boolean(
    workflow.categorySlug &&
      workflow.productName.trim().length > 0 &&
      workflow.productPrice > 0
  );

  const downPaymentInvalid = Boolean(
    workflow.downPayment < 0 ||
      workflow.downPayment > workflow.productPrice ||
      (minDpAvailable && workflow.downPayment < minDownPayment)
  );

  const runStep4Calculation = async () => {
    if (!workflow.financeCompanyId) {
      setErrorMsg('Please select a finance company in Step 1.');
      return;
    }
    if (!workflow.productName.trim()) {
      setErrorMsg('Product name is mandatory in Step 3.');
      return;
    }
    if (!workflow.productPrice || workflow.productPrice <= 0) {
      setErrorMsg('Product price must be greater than ₹0 in Step 3.');
      return;
    }
    if (workflow.downPayment < 0) {
      setErrorMsg('Down payment cannot be negative.');
      return;
    }
    if (workflow.downPayment > workflow.productPrice) {
      setErrorMsg('Down payment cannot exceed the product price.');
      return;
    }
    if (minDpAvailable && workflow.downPayment < minDownPayment) {
      setErrorMsg(`Minimum compulsory down payment for this scheme is ${formatINR(minDownPayment)}.`);
      return;
    }

    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await comparePurchaseV2({
        product_name: workflow.productName.trim(),
        category_slug: workflow.categorySlug,
        product_price: workflow.productPrice,
        down_payment: minDpAvailable ? workflow.downPayment : 0,
        finance_company_id: workflow.financeCompanyId,
        scheme_id: workflow.schemeId,
        tenure_months: workflow.tenureMonths || 12,
        has_credit_card: Boolean(workflow.hasCreditCard),
        cards: workflow.hasCreditCard ? workflow.cards : [],
        merchant_name: '',
        additional_charges: [],
      });
      setWorkflow((prev) => ({
        ...prev,
        financeAnalysis: res.finance_analysis,
        cardAnalysis: res.card_analysis,
        comparison: res.comparison,
        purchaseInvoice: res.purchase_invoice || res.transparency_report?.purchase_invoice || null,
        transparencyReport: res.transparency_report,
        analysisId: res.analysis_id,
      }));
    } catch (err: any) {
      setErrorMsg(err.message || 'Step 4 invoice calculation failed.');
    } finally {
      setLoading(false);
    }
  };

  // Automatically recalculate Step 4 whenever Steps 1, 2, 3, DP, or tenure change
  useEffect(() => {
    if (workflow.financeCompanyId && step3ProductValid && !downPaymentInvalid) {
      const timer = setTimeout(() => {
        runStep4Calculation();
      }, 220);
      return () => clearTimeout(timer);
    }
  }, [
    workflow.financeCompanyId,
    workflow.schemeId,
    workflow.categorySlug,
    workflow.productName,
    workflow.productPrice,
    workflow.downPayment,
    workflow.tenureMonths,
    workflow.hasCreditCard,
    workflow.cards,
    minDpAvailable,
  ]);

  const handleDownloadInvoicePdf = async () => {
    if (!workflow.purchaseInvoice) return;
    setDownloadingInvoicePdf(true);
    try {
      await exportPurchaseInvoicePdfV2(workflow.purchaseInvoice, workflow.comparison);
    } catch (err: any) {
      alert('Failed to download Invoice PDF: ' + err.message);
    } finally {
      setDownloadingInvoicePdf(false);
    }
  };

  const handleDownloadComparisonPdf = async () => {
    if (!workflow.transparencyReport) return;
    setDownloadingComparisonPdf(true);
    try {
      await exportTransparencyPdfV2(workflow.transparencyReport);
    } catch (err: any) {
      alert('Failed to download Comparison PDF: ' + err.message);
    } finally {
      setDownloadingComparisonPdf(false);
    }
  };

  const handlePrintInvoice = () => {
    window.print();
  };

  const renderOfferStatusBadge = (ev: OfferEvaluationV2) => {
    if (ev.is_expired || ev.display_status === 'Expired') {
      return (
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-slate-100 text-[#64748B] border border-slate-300">
          <Clock className="w-3.5 h-3.5 mr-1" /> Expired
        </span>
      );
    }
    if (ev.is_eligible || ev.display_status === 'Eligible') {
      return (
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-50 text-[#16A34A] border border-emerald-200">
          <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> Eligible
        </span>
      );
    }
    if (ev.display_status === 'Requires verification' || ev.eligibility_status.startsWith('Eligibility cannot')) {
      return (
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-amber-50 text-[#D97706] border border-amber-200">
          <AlertTriangle className="w-3.5 h-3.5 mr-1" /> Requires verification
        </span>
      );
    }
    return (
      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-rose-50 text-rose-700 border border-rose-200">
        <XCircle className="w-3.5 h-3.5 mr-1" /> Not eligible
      </span>
    );
  };

  const allCardOffersForDisplay: OfferEvaluationV2[] = [
    ...(workflow.cardAnalysis?.offer_evaluations || []),
    ...(workflow.cardAnalysis?.expired_offers_filtered || []),
  ];

  const inv = workflow.purchaseInvoice;
  const comp = workflow.comparison;

  return (
    <div className="max-w-7xl mx-auto space-y-8 py-4">
      {/* Page Header & 4-Step Connected Pipeline Bar */}
      <div className="space-y-4 border-b border-[#E2E8F0] pb-6 no-print">
        <div className="inline-flex items-center space-x-2 text-[#2563EB] text-xs font-semibold bg-blue-50 px-3 py-1 rounded-full border border-blue-200">
          <Building2 className="w-4 h-4" />
          <span>Connected 4-Step Finance Analysis, Comparison & Purchase Invoice System</span>
        </div>
        <h1 className="text-3xl font-extrabold text-[#172033]">Finance Company Analysis</h1>
        <p className="text-sm text-[#64748B] max-w-3xl">
          Complete Steps 1, 2, and 3 below. ClearEMI automatically connects all your selections in Step 4 to calculate your exact EMI, compare every bank and card option, and generate your printable Estimated Purchase Cost Invoice before visiting the shop.
        </p>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 pt-2">
          <div className={`p-3 rounded-xl border text-xs ${workflow.financeCompanyId ? 'bg-blue-50/60 border-[#2563EB]' : 'bg-[#F5F7FA] border-[#E2E8F0]'}`}>
            <span className="font-bold text-[#2563EB] block">STEP 1</span>
            <span className="font-semibold text-[#172033]">Finance Company Selection</span>
          </div>
          <div className={`p-3 rounded-xl border text-xs ${workflow.hasCreditCard !== null ? 'bg-blue-50/60 border-[#2563EB]' : 'bg-[#F5F7FA] border-[#E2E8F0]'}`}>
            <span className="font-bold text-[#2563EB] block">STEP 2</span>
            <span className="font-semibold text-[#172033]">Credit Card & Offer Check</span>
          </div>
          <div className={`p-3 rounded-xl border text-xs ${step3ProductValid ? 'bg-blue-50/60 border-[#2563EB]' : 'bg-[#F5F7FA] border-[#E2E8F0]'}`}>
            <span className="font-bold text-[#2563EB] block">STEP 3</span>
            <span className="font-semibold text-[#172033]">Product Category & Price</span>
          </div>
          <div className={`p-3 rounded-xl border text-xs ${inv ? 'bg-emerald-50 border-[#16A34A]' : 'bg-[#F5F7FA] border-[#E2E8F0]'}`}>
            <span className="font-bold text-[#16A34A] block">STEP 4</span>
            <span className="font-semibold text-[#172033]">Final Calculation & Invoice</span>
          </div>
        </div>
      </div>

      {/* ================================================================ */}
      {/* STEP 1 – FINANCE COMPANY SELECTION */}
      {/* ================================================================ */}
      <section className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-5 no-print">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-4">
          <div>
            <span className="text-xs font-bold text-[#2563EB] uppercase tracking-wider block">
              Step 1 – Finance Company Selection
            </span>
            <h2 className="text-xl font-bold text-[#172033]">
              Select a Finance Company or Bank
            </h2>
          </div>
          {selectedCompany && (
            <a
              href={selectedCompany.official_website}
              target="_blank"
              rel="noreferrer"
              className="text-xs font-semibold text-[#2563EB] hover:underline flex items-center"
            >
              {selectedCompany.name} Official Website <ExternalLink className="w-3.5 h-3.5 ml-1" />
            </a>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left: Searchable Lenders */}
          <div className="lg:col-span-5 space-y-3">
            <div className="relative">
              <Search className="w-4 h-4 text-[#64748B] absolute left-3 top-3" />
              <input
                type="text"
                value={companySearch}
                onChange={(e) => setCompanySearch(e.target.value)}
                placeholder="Search Bajaj, HDFC, SBI, ICICI, Axis, IDFC, Kotak..."
                className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl pl-9 pr-3 py-2.5 text-xs text-[#172033] placeholder-[#64748B] focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
              />
            </div>

            <div className="grid grid-cols-2 gap-2.5 max-h-72 overflow-y-auto pr-1">
              {companies.map((fc) => (
                <button
                  key={fc.id}
                  type="button"
                  onClick={() => handleSelectCompany(fc)}
                  className={`p-3 rounded-xl text-left border transition-all ${
                    workflow.financeCompanyId === fc.id
                      ? 'bg-blue-50 border-[#2563EB] text-[#172033] shadow-sm'
                      : 'bg-[#F5F7FA] border-[#E2E8F0] text-[#172033] hover:bg-slate-100'
                  }`}
                >
                  <div className="text-xs font-bold truncate">{fc.name}</div>
                  <div className="text-[10px] text-[#64748B] truncate">{fc.rbi_category}</div>
                  <div className="text-[10px] text-[#2563EB] font-semibold mt-0.5">
                    {fc.schemes.length} scheme(s)
                  </div>
                </button>
              ))}
            </div>

            {selectedCompany && (
              <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs space-y-1">
                <div className="font-bold text-[#172033]">{selectedCompany.verified_entity_name}</div>
                <div className="text-[#64748B]">
                  Verification Status: <strong>{selectedCompany.verification_status}</strong> • Last Verified: {selectedCompany.last_verified_date}
                </div>
              </div>
            )}
          </div>

          {/* Right: Retrieved Schemes & Verified Financial Rules */}
          <div className="lg:col-span-7 space-y-3">
            <div className="text-xs font-bold text-[#64748B] uppercase tracking-wider">
              Verified Financing Schemes & Disclosures – {selectedCompany?.name || 'Select a lender'}
            </div>

            {selectedCompany && selectedCompany.schemes.length > 0 ? (
              <div className="space-y-3 max-h-[26rem] overflow-y-auto pr-1">
                {selectedCompany.schemes.map((sch) => {
                  const isSelected = selectedScheme?.id === sch.id;
                  const unverified = sch.verification_status !== 'Verified' || sch.interest_rate_annual === null || !sch.min_down_payment_available;
                  const pfFlat = sch.fee_rule?.processing_fee_flat ?? null;
                  const pfPct = sch.fee_rule?.processing_fee_pct ?? null;
                  const gstPct = sch.fee_rule?.gst_rate_pct ?? 18.0;
                  const otherCharges = (sch.fee_rule?.documentation_fee || 0) + (sch.fee_rule?.other_disclosed_charges || 0);
                  return (
                    <div
                      key={sch.id}
                      onClick={() => handleSelectScheme(sch.id)}
                      className={`p-4 rounded-xl border cursor-pointer transition-all space-y-2.5 ${
                        isSelected
                          ? 'bg-blue-50/70 border-[#2563EB] shadow-sm'
                          : 'bg-[#F5F7FA] border-[#E2E8F0] hover:border-slate-300'
                      }`}
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="space-y-0.5">
                          <div className="font-bold text-sm text-[#172033]">{sch.scheme_name}</div>
                          <div className="flex flex-wrap items-center gap-1.5 text-[10px]">
                            <span className="px-2 py-0.5 rounded bg-white border border-[#E2E8F0] text-[#64748B] font-semibold uppercase">
                              Category: {sch.category_slug.replace(/_/g, ' ')}
                            </span>
                            {sch.matches_selected_category && (
                              <span className="px-2 py-0.5 rounded bg-blue-50 border border-blue-200 text-[#2563EB] font-semibold">
                                Applicable to Selected Product Category
                              </span>
                            )}
                          </div>
                        </div>
                        {unverified ? (
                          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-amber-50 text-[#D97706] border border-amber-200">
                            {sch.verification_status === 'Expired' ? 'Expired' : 'Verification Required'}
                          </span>
                        ) : (
                          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-50 text-[#16A34A] border border-emerald-200 flex items-center">
                            <CheckCircle2 className="w-3 h-3 mr-1" /> Verified ({sch.last_verified_date})
                          </span>
                        )}
                      </div>

                      <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5 text-xs text-[#172033] bg-white p-3 rounded-lg border border-[#E2E8F0]">
                        <div>
                          <span className="text-[#64748B] block text-[10px]">Interest Rate & Method</span>
                          <strong>
                            {sch.interest_rate_annual !== null ? `${sch.interest_rate_annual}% p.a.` : 'Unavailable'}{' '}
                            ({sch.interest_method.replace(/_/g, ' ')})
                          </strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block text-[10px]">Min Down-Payment Rule</span>
                          <strong>
                            {sch.min_down_payment_available
                              ? `${sch.min_down_payment_pct || 0}% / ₹${sch.min_down_payment_flat || 0}`
                              : 'Requires Verification'}
                          </strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block text-[10px]">EMI Tenures</span>
                          <strong>{sch.available_tenures.join(', ')} months</strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block text-[10px]">Processing Fee</span>
                          <strong>
                            {pfFlat !== null
                              ? `₹${pfFlat} min / ${pfPct || 0}%`
                              : 'Unavailable'}
                          </strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block text-[10px]">GST on Fees</span>
                          <strong>{gstPct}%</strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block text-[10px]">Other Compulsory Charges</span>
                          <strong>₹{otherCharges.toLocaleString('en-IN')}</strong>
                        </div>
                      </div>

                      <div className="text-[11px] text-[#64748B] space-y-0.5">
                        {sch.special_offers && <div><strong>Promotional Offer:</strong> {sch.special_offers} (Validity: {sch.offer_validity})</div>}
                        <div><strong>Eligibility Conditions:</strong> {sch.eligibility_conditions}</div>
                      </div>

                      <div className="flex flex-wrap items-center justify-between text-[11px] text-[#64748B] pt-1 border-t border-[#E2E8F0]">
                        <span>Source Doc: {sch.source_document_ref}</span>
                        <a href={sch.official_source_url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                          Official Source <ExternalLink className="w-3 h-3 ml-1" />
                        </a>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-[#D97706] text-xs font-medium">
                Information unavailable for this lender – check directly with the lender.
              </div>
            )}
          </div>
        </div>
      </section>

      {/* ================================================================ */}
      {/* STEP 2 – CREDIT CARD AVAILABILITY & ELIGIBLE OFFER ANALYSIS */}
      {/* ================================================================ */}
      <section className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-5 no-print">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
          <div className="space-y-1">
            <span className="text-xs font-bold text-[#2563EB] uppercase tracking-wider block">
              Step 2 – Credit Card Availability & Eligible Offer Analysis
            </span>
            <h2 className="text-xl font-bold text-[#172033]">Do you have a credit card?</h2>
            <p className="text-xs text-[#64748B]">
              Select YES to check bank offers (instant discount, cashback, credit card EMI, No-Cost EMI), or NO to continue with Finance Company & Regular Payment options.
            </p>
          </div>
          <div className="flex space-x-3 shrink-0">
            <button
              type="button"
              onClick={() => handleSetHasCard(true)}
              className={`px-6 py-2.5 rounded-xl text-sm font-bold border transition-all ${
                workflow.hasCreditCard === true
                  ? 'bg-[#2563EB] border-[#2563EB] text-white shadow-sm'
                  : 'bg-[#F5F7FA] border-[#E2E8F0] text-[#172033] hover:bg-slate-200'
              }`}
            >
              YES
            </button>
            <button
              type="button"
              onClick={() => handleSetHasCard(false)}
              className={`px-6 py-2.5 rounded-xl text-sm font-bold border transition-all ${
                workflow.hasCreditCard === false
                  ? 'bg-[#172033] border-[#172033] text-white shadow-sm'
                  : 'bg-[#F5F7FA] border-[#E2E8F0] text-[#172033] hover:bg-slate-200'
              }`}
            >
              NO
            </button>
          </div>
        </div>

        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-[#16A34A] flex items-center space-x-2">
          <ShieldCheck className="w-4 h-4 shrink-0" />
          <span>
            <strong>Security Guarantee:</strong> We never ask for your full card number, CVV, PIN, OTP, or banking password.
          </span>
        </div>

        {workflow.hasCreditCard === false && (
          <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs text-[#64748B]">
            Credit card options skipped. Step 4 will compare verified Finance Company EMI schemes and Regular Payment.
          </div>
        )}

        {workflow.hasCreditCard === true && (
          <div className="space-y-5">
            <div className="grid grid-cols-1 sm:grid-cols-12 gap-3 items-end">
              <div className="sm:col-span-3">
                <label className="text-[11px] font-semibold text-[#64748B] block mb-1">1. Bank / Card Issuer</label>
                <select
                  value={selectedBank}
                  onChange={(e) => {
                    const nb = e.target.value;
                    setSelectedBank(nb);
                    setCardName('');
                    syncPrimaryCardSelection(nb, selectedVariant, '');
                  }}
                  className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]"
                >
                  {issuers.map((iss) => (
                    <option key={iss.id} value={iss.name}>{iss.name}</option>
                  ))}
                </select>
              </div>
              <div className="sm:col-span-3">
                <label className="text-[11px] font-semibold text-[#64748B] block mb-1">2. Card Variant</label>
                <select
                  value={selectedVariant}
                  onChange={(e) => {
                    const nv = e.target.value;
                    setSelectedVariant(nv);
                    setCardName('');
                    syncPrimaryCardSelection(selectedBank, nv, '');
                  }}
                  className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]"
                >
                  {VARIANT_CATEGORIES.map((v) => (
                    <option key={v} value={v}>{v}</option>
                  ))}
                </select>
              </div>
              <div className="sm:col-span-3">
                <label className="text-[11px] font-semibold text-[#64748B] block mb-1">3. Actual Credit Card Name</label>
                <select
                  value={cardName}
                  onChange={(e) => {
                    const nn = e.target.value;
                    setCardName(nn);
                    syncPrimaryCardSelection(selectedBank, selectedVariant, nn);
                  }}
                  className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]"
                >
                  <option value="">Any {selectedVariant}</option>
                  {currentIssuer?.variants
                    .filter((v) => v.variant_category === selectedVariant)
                    .map((v) => (
                      <option key={v.id} value={v.card_name}>{v.card_name}</option>
                    ))}
                </select>
              </div>
              <div className="sm:col-span-3">
                <button
                  type="button"
                  onClick={handleAddCard}
                  className="w-full py-2 px-4 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white font-bold text-xs flex items-center justify-center space-x-1.5"
                >
                  <Plus className="w-4 h-4" />
                  <span>Add Card to Compare</span>
                </button>
              </div>
            </div>

            {workflow.cards.length > 0 && (
              <div className="flex flex-wrap items-center gap-2">
                {workflow.cards.map((c, idx) => (
                  <div
                    key={idx}
                    className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs text-[#172033]"
                  >
                    <CreditCard className="w-3.5 h-3.5 text-[#2563EB]" />
                    <span><strong>{c.bank_name}</strong> ({c.card_name || c.variant_category})</span>
                    <button type="button" onClick={() => handleRemoveCard(idx)} className="text-rose-600 hover:text-rose-800">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}

            {/* Published Offers checked against Step 3 category & price */}
            <div className="space-y-3 pt-1">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <span className="font-bold text-[#172033]">
                  Credit Card Offer Eligibility Check {cardLoading ? '(Updating...)' : ''}
                </span>
                <span className="text-[#64748B]">
                  Checked against Step 3 Product Category ({workflow.categorySlug.replace(/_/g, ' ')}) & Price ({formatINR(workflow.productPrice)})
                </span>
              </div>

              {allCardOffersForDisplay.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {allCardOffersForDisplay.map((ev) => (
                    <div key={`${ev.offer_id}-${ev.issuer_name}`} className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-2 text-xs">
                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <div>
                          <span className="text-[10px] font-bold text-[#2563EB] uppercase">{ev.issuer_name}</span>
                          <div className="font-bold text-[#172033]">{ev.offer_title}</div>
                        </div>
                        {renderOfferStatusBadge(ev)}
                      </div>
                      <div className="grid grid-cols-4 gap-2 bg-white p-2 rounded-lg border border-[#E2E8F0] text-[11px]">
                        <div>
                          <span className="text-[#64748B] block">Discount</span>
                          <strong className="text-[#16A34A]">{ev.instant_discount_pct ? `${ev.instant_discount_pct}% (₹${ev.max_discount_amount || 0})` : '—'}</strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block">Cashback</span>
                          <strong className="text-[#2563EB]">{ev.cashback_pct ? `${ev.cashback_pct}% (₹${ev.cashback_limit || 0})` : '—'}</strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block">Card EMI / NCE</span>
                          <strong>{ev.no_cost_emi_eligible ? 'No-Cost EMI' : `${ev.emi_interest_rate || 15}% p.a.`}</strong>
                        </div>
                        <div>
                          <span className="text-[#64748B] block">Min Spend</span>
                          <strong>₹{(ev.min_transaction_value || 0).toLocaleString('en-IN')}</strong>
                        </div>
                      </div>
                      <p className="text-[#64748B]">{ev.reasons.join(' ')}</p>
                      <div className="flex flex-wrap items-center justify-between text-[11px] text-[#64748B] pt-1 border-t border-[#E2E8F0]">
                        <span>Expiry: {ev.offer_expiry_date} • Verified: {ev.last_verified_date}</span>
                        <a href={ev.official_offer_url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                          Official Bank Source <ExternalLink className="w-3 h-3 ml-1" />
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs text-[#64748B]">
                  No published credit card offers matched for the selected issuer. Standard card EMI terms apply in Step 4 if used.
                </div>
              )}
            </div>
          </div>
        )}
      </section>

      {/* ================================================================ */}
      {/* STEP 3 – SELECT PRODUCT CATEGORY AND PRICE (SIMPLE & MANDATORY) */}
      {/* ================================================================ */}
      <section className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-5 no-print">
        <div className="border-b border-[#E2E8F0] pb-4">
          <span className="text-xs font-bold text-[#2563EB] uppercase tracking-wider block">
            Step 3 – Select Product Category and Price
          </span>
          <h2 className="text-xl font-bold text-[#172033]">Enter Product Details</h2>
          <p className="text-xs text-[#64748B]">
            Your product category, name, and quoted price feed directly into Step 4’s automatic down payment, EMI, comparison, and purchase invoice.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          <div>
            <label className="text-xs font-bold text-[#172033] block mb-1.5">
              1. Product Category <span className="text-rose-600">*</span>
            </label>
            <select
              value={workflow.categorySlug}
              onChange={(e) => setWorkflow((prev) => ({ ...prev, categorySlug: e.target.value }))}
              className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-4 py-3 text-sm font-medium text-[#172033] focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
              required
            >
              {categories.map((cat) => (
                <option key={cat.slug} value={cat.slug}>{cat.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-xs font-bold text-[#172033] block mb-1.5">
              2. Product Name <span className="text-rose-600">*</span>
            </label>
            <input
              type="text"
              value={workflow.productName}
              onChange={(e) => setWorkflow((prev) => ({ ...prev, productName: e.target.value }))}
              placeholder="e.g. Apple iPhone 16, LG 55-inch OLED TV"
              className={`w-full bg-[#F5F7FA] border rounded-xl px-4 py-3 text-sm text-[#172033] focus:outline-none focus:ring-2 ${
                !workflow.productName.trim() ? 'border-rose-500 focus:ring-rose-500' : 'border-[#E2E8F0] focus:ring-[#2563EB]'
              }`}
              required
            />
            {!workflow.productName.trim() && (
              <p className="text-[11px] text-rose-600 mt-1">Product name is required.</p>
            )}
          </div>

          <div>
            <label className="text-xs font-bold text-[#172033] block mb-1.5">
              3. Product Price (₹) <span className="text-rose-600">*</span>
            </label>
            <input
              type="number"
              min={1}
              step="1"
              value={workflow.productPrice || ''}
              onChange={(e) => {
                const raw = parseFloat(e.target.value);
                const newPrice = Number.isNaN(raw) ? 0 : Math.max(0, raw);
                setWorkflow((prev) => {
                  const pctDp = minDpAvailable ? Math.round((newPrice * (selectedScheme?.min_down_payment_pct || 0)) / 100) : 0;
                  const flatDp = minDpAvailable ? (selectedScheme?.min_down_payment_flat || 0) : 0;
                  const nextMinDp = minDpAvailable ? Math.min(newPrice, Math.max(pctDp, flatDp)) : 0;
                  return {
                    ...prev,
                    productPrice: newPrice,
                    downPayment: minDpAvailable ? Math.max(nextMinDp, Math.min(prev.downPayment, newPrice)) : 0,
                  };
                });
              }}
              placeholder="e.g. 65000"
              className={`w-full bg-[#F5F7FA] border rounded-xl px-4 py-3 text-sm font-extrabold text-[#172033] focus:outline-none focus:ring-2 ${
                workflow.productPrice <= 0 ? 'border-rose-500 focus:ring-rose-500' : 'border-[#E2E8F0] focus:ring-[#2563EB]'
              }`}
              required
            />
            {workflow.productPrice <= 0 && (
              <p className="text-[11px] text-rose-600 mt-1">Enter a valid positive product price greater than ₹0.</p>
            )}
          </div>
        </div>
      </section>

      {/* ================================================================ */}
      {/* STEP 4 – AUTOMATIC FINANCIAL CALCULATION & FINAL PURCHASE INVOICE */}
      {/* ================================================================ */}
      <section className="space-y-8">
        {/* Step 4 Controls Bar (DP Adjustment + Tenure Selection) */}
        <div className="bg-white border-2 border-[#2563EB]/30 rounded-2xl p-6 shadow-sm space-y-5 no-print">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-4">
            <div>
              <span className="text-xs font-bold text-[#16A34A] uppercase tracking-wider block">
                Step 4 – Automatic Financial Calculation & Final Purchase Invoice
              </span>
              <h2 className="text-2xl font-extrabold text-[#172033]">
                Automatic Minimum Down Payment, Full Comparison & Purchase Cost Invoice
              </h2>
            </div>
            <button
              type="button"
              onClick={runStep4Calculation}
              disabled={loading || !step3ProductValid || downPaymentInvalid}
              className="px-4 py-2 rounded-xl bg-[#2563EB] hover:bg-blue-700 disabled:opacity-50 text-white text-xs font-bold flex items-center space-x-1.5"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>{loading ? 'Recalculating...' : 'Recalculate Step 4'}</span>
            </button>
          </div>

          {/* 4A: Automatic Minimum Down-Payment Control */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
            <div className="lg:col-span-6 space-y-3">
              <div className="text-xs font-bold text-[#172033] uppercase tracking-wider">
                A. Automatic Minimum Down-Payment Calculation
              </div>
              {minDpAvailable ? (
                <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 text-xs space-y-1.5 text-[#172033]">
                  <div className="flex justify-between">
                    <span className="text-[#64748B]">Selected Lender & Scheme:</span>
                    <strong>{selectedCompany?.name} • {selectedScheme?.scheme_name}</strong>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-[#64748B]">Compulsory Minimum Down Payment:</span>
                    <strong className="text-[#16A34A]">
                      {formatINR(minDownPayment)} ({selectedScheme?.min_down_payment_pct || 0}%)
                    </strong>
                  </div>
                  <div className="flex justify-between pt-1 border-t border-emerald-200/70 text-[11px] text-[#64748B]">
                    <span>Verified: {selectedScheme?.last_verified_date}</span>
                    <a href={selectedScheme?.official_source_url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                      Official Rule Source <ExternalLink className="w-3 h-3 ml-1" />
                    </a>
                  </div>
                </div>
              ) : (
                <div className="p-4 rounded-xl bg-amber-50 border border-amber-300 text-[#D97706] text-xs space-y-1.5">
                  <div className="flex items-center space-x-2 font-bold">
                    <AlertTriangle className="w-4 h-4 shrink-0" />
                    <span>Minimum down payment requires verification.</span>
                  </div>
                  <p className="text-[#172033]">
                    The selected scheme ({selectedScheme?.scheme_name || 'N/A'}) lacks verified minimum down payment or rate details, so Step 4 will not invent a value and marks the invoice Provisional while still comparing all verified banks & cards.
                  </p>
                </div>
              )}

              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-xs font-semibold text-[#172033]">
                    Selected Down Payment (₹) {minDpAvailable ? `— Min ₹${minDownPayment.toLocaleString('en-IN')}` : ''}
                  </label>
                  {minDpAvailable && workflow.downPayment < minDownPayment && (
                    <button
                      type="button"
                      onClick={() => setWorkflow((prev) => ({ ...prev, downPayment: minDownPayment }))}
                      className="text-[11px] font-bold text-[#2563EB] hover:underline"
                    >
                      Reset to Min ₹{minDownPayment.toLocaleString('en-IN')}
                    </button>
                  )}
                </div>
                <input
                  type="number"
                  min={minDpAvailable ? minDownPayment : 0}
                  max={workflow.productPrice}
                  disabled={!minDpAvailable}
                  value={workflow.downPayment}
                  onChange={(e) => {
                    const v = parseFloat(e.target.value);
                    setWorkflow((prev) => ({ ...prev, downPayment: Number.isNaN(v) ? 0 : v }));
                  }}
                  className={`w-full bg-[#F5F7FA] border rounded-xl px-4 py-2.5 text-sm font-bold text-[#172033] focus:outline-none focus:ring-2 ${
                    downPaymentInvalid ? 'border-rose-500 focus:ring-rose-500' : 'border-[#E2E8F0] focus:ring-[#2563EB]'
                  }`}
                />
                {minDpAvailable && workflow.downPayment < minDownPayment && (
                  <p className="text-[11px] text-rose-600 mt-1">
                    Down payment cannot be less than the verified scheme minimum of ₹{minDownPayment.toLocaleString('en-IN')}.
                  </p>
                )}
                {workflow.downPayment > workflow.productPrice && (
                  <p className="text-[11px] text-rose-600 mt-1">
                    Down payment cannot exceed the product price (₹{workflow.productPrice.toLocaleString('en-IN')}).
                  </p>
                )}
              </div>
            </div>

            <div className="lg:col-span-6 space-y-4">
              {selectedScheme && (
                <div>
                  <label className="text-xs font-bold text-[#172033] uppercase tracking-wider block mb-2">
                    Select Repayment Tenure
                  </label>
                  <div className="flex flex-wrap gap-2">
                    {selectedScheme.available_tenures.map((m) => (
                      <button
                        key={m}
                        type="button"
                        onClick={() => setWorkflow((prev) => ({ ...prev, tenureMonths: m }))}
                        className={`px-3.5 py-2 rounded-xl text-xs font-bold border transition-all ${
                          workflow.tenureMonths === m
                            ? 'bg-[#2563EB] border-[#2563EB] text-white shadow-sm'
                            : 'bg-[#F5F7FA] border-[#E2E8F0] text-[#172033] hover:bg-slate-200'
                        }`}
                      >
                        {m} Months
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="grid grid-cols-2 gap-3">
                <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                  <span className="text-[11px] text-[#64748B] block">Financed Principal (Price − DP)</span>
                  <div className="text-xl font-extrabold text-[#2563EB]">{formatINR(financedAmount)}</div>
                </div>
                <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                  <span className="text-[11px] text-[#64748B] block">Regular Cash / UPI Cost</span>
                  <div className="text-xl font-extrabold text-[#172033]">{formatINR(workflow.productPrice)}</div>
                </div>
              </div>

              {errorMsg && (
                <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center space-x-2">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{errorMsg}</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* 4C & 4D: Separate Credit Card Offer Breakdown Cards + Regular Payment Card */}
        {inv && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 no-print">
            {/* Credit Card Offers Breakdown (only if Step 2 = YES) */}
            {inv.section_5_credit_card_details.applicable && (
              <div className="lg:col-span-8 bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <div className="border-b border-[#E2E8F0] pb-3">
                  <h3 className="text-base font-bold text-[#172033] flex items-center space-x-2">
                    <CreditCard className="w-4 h-4 text-[#2563EB]" />
                    <span>C. Credit Card Offer Calculations (Each Eligible Option Separately)</span>
                  </h3>
                  <p className="text-xs text-[#64748B]">
                    Instant discounts, cashback received later, No-Cost EMI, and standard Card EMI are kept strictly separate.
                  </p>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {inv.section_5_credit_card_details.all_card_options
                    .filter((o) => o.option_key.startsWith('card_'))
                    .map((opt) => (
                      <div key={opt.option_key} className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-2 text-xs">
                        <div className="font-bold text-[#172033]">{opt.option_label}</div>
                        <div className="grid grid-cols-2 gap-1.5 text-[11px]">
                          <div><span className="text-[#64748B]">Orig Price:</span> <strong>{formatINR(opt.original_price)}</strong></div>
                          <div><span className="text-[#64748B]">Instant Disc:</span> <strong className="text-[#16A34A]">{formatINR(opt.instant_discount)}</strong></div>
                          <div><span className="text-[#64748B]">EMI Principal:</span> <strong>{formatINR(opt.financed_amount)}</strong></div>
                          <div><span className="text-[#64748B]">Interest:</span> <strong className="text-[#D97706]">{formatINR(opt.interest)}</strong></div>
                          <div><span className="text-[#64748B]">PF + GST:</span> <strong>{formatINR(opt.processing_fee + opt.applicable_taxes)}</strong></div>
                          <div><span className="text-[#64748B]">Monthly EMI:</span> <strong className="text-[#2563EB]">{opt.monthly_emi > 0 ? `${formatINR(opt.monthly_emi)} (${opt.tenure_months}m)` : 'Full Swipe'}</strong></div>
                          <div><span className="text-[#64748B]">Total Payable:</span> <strong>{formatINR(opt.total_amount_payable)}</strong></div>
                          <div><span className="text-[#64748B]">Cashback Later:</span> <strong className="text-[#2563EB]">{formatINR(opt.cashback)}</strong></div>
                        </div>
                        <div className="pt-1.5 border-t border-[#E2E8F0] flex justify-between font-bold text-[#16A34A]">
                          <span>Effective Final Cost (After Cashback):</span>
                          <span>{formatINR(opt.net_effective_cost)}</span>
                        </div>
                        <p className="text-[11px] text-[#64748B]">{opt.notes}</p>
                      </div>
                    ))}
                </div>
              </div>
            )}

            {/* Regular Payment Without Financing */}
            <div className={`${inv.section_5_credit_card_details.applicable ? 'lg:col-span-4' : 'lg:col-span-12'} bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4`}>
              <div className="border-b border-[#E2E8F0] pb-3">
                <h3 className="text-base font-bold text-[#172033] flex items-center space-x-2">
                  <Banknote className="w-4 h-4 text-[#16A34A]" />
                  <span>D. Regular Payment (No Financing)</span>
                </h3>
              </div>
              <div className="space-y-2 text-xs">
                <div className="flex justify-between"><span className="text-[#64748B]">Product Price:</span><strong>{formatINR(inv.regular_payment_summary.product_price)}</strong></div>
                <div className="flex justify-between"><span className="text-[#64748B]">Verified Instant Discount:</span><strong className="text-[#16A34A]">{formatINR(inv.regular_payment_summary.instant_discount)}</strong></div>
                <div className="flex justify-between"><span className="text-[#64748B]">Immediate Amount Payable:</span><strong>{formatINR(inv.regular_payment_summary.immediate_payable)}</strong></div>
                <div className="text-[11px] text-[#64748B] bg-[#F5F7FA] p-2.5 rounded-lg border border-[#E2E8F0]">
                  {inv.regular_payment_summary.taxes_note}
                </div>
                <div className="flex justify-between pt-2 border-t border-[#E2E8F0] text-sm font-extrabold text-[#172033]">
                  <span>Final Total Cost:</span>
                  <span>{formatINR(inv.regular_payment_summary.final_total_cost)}</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 4E: Final Comparison of All Available Payment Options (Sorted by Effective Final Cost) */}
        {comp && (
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4 no-print">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-3">
              <div>
                <h3 className="text-lg font-bold text-[#172033] flex items-center space-x-2">
                  <GitCompare className="w-5 h-5 text-[#2563EB]" />
                  <span>E. Final Comparison of All Available Payment Options (Sorted by Lowest Effective Cost)</span>
                </h3>
                <p className="text-xs text-[#64748B]">
                  All verified lenders, schemes, eligible card options, and regular payment ranked by effective total cost — never solely by lowest EMI.
                </p>
              </div>
              <button
                type="button"
                onClick={() => onNavigate('compare')}
                className="px-3.5 py-2 rounded-xl bg-[#F5F7FA] hover:bg-slate-200 border border-[#E2E8F0] text-xs font-bold text-[#2563EB] flex items-center space-x-1.5"
              >
                <span>Open Full Comparison Page</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>

            <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1">
              <div className="text-xs font-bold text-[#2563EB] flex items-center">
                <Sparkles className="w-4 h-4 mr-1.5" />
                <span>Lowest Effective Cost vs Lowest Monthly EMI Analysis</span>
              </div>
              <p className="text-xs sm:text-sm text-[#172033]">{comp.summary.recommendation}</p>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-[11px] text-left border-collapse">
                <thead className="bg-[#F5F7FA] text-[#64748B] uppercase font-semibold border-b border-[#E2E8F0]">
                  <tr>
                    <th className="py-2.5 px-2 whitespace-nowrap">Payment Method</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Bank / Finance Co.</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Scheme / Card Offer</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Price</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Discount</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Down Pmt</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Financed</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Interest</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">PF</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">GST & Taxes</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Other Charges</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Monthly EMI</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Tenure</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Total Payable</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Cashback</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Effective Final Cost</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Savings vs Regular</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E8F0] font-mono text-[#172033]">
                  {comp.options.map((opt) => {
                    const savReg = opt.savings_vs_regular ?? (opt.product_price - opt.net_effective_cost);
                    return (
                      <tr key={opt.option_key} className={`hover:bg-[#F5F7FA] ${opt.is_selected_provider ? 'bg-blue-50/40' : ''}`}>
                        <td className="py-2.5 px-2 font-sans font-semibold whitespace-nowrap">{opt.payment_method || opt.category}</td>
                        <td className="py-2.5 px-2 font-sans font-bold whitespace-nowrap">{opt.provider_name || opt.option_label}</td>
                        <td className="py-2.5 px-2 font-sans text-[#64748B] max-w-[150px] truncate" title={opt.scheme_or_card}>{opt.scheme_or_card || opt.option_label}</td>
                        <td className="py-2.5 px-2">₹{opt.product_price.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2 text-[#16A34A]">₹{opt.discount.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2">₹{opt.down_payment.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2">₹{opt.financed_amount.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2 text-[#D97706]">₹{opt.interest.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2">₹{opt.processing_fee.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2">₹{opt.gst.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2">₹{(opt.other_lender_charges + opt.agent_dealer_charges).toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2 font-bold text-[#2563EB]">{opt.monthly_emi > 0 ? `₹${opt.monthly_emi.toLocaleString('en-IN')}` : '—'}</td>
                        <td className="py-2.5 px-2">{opt.tenure_months > 0 ? `${opt.tenure_months}m` : 'Upfront'}</td>
                        <td className="py-2.5 px-2">₹{opt.total_payment.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2 text-[#2563EB]">₹{opt.cashback.toLocaleString('en-IN')}</td>
                        <td className="py-2.5 px-2 font-extrabold text-[#172033]">₹{opt.net_effective_cost.toLocaleString('en-IN')}</td>
                        <td className={`py-2.5 px-2 font-bold ${savReg >= 0 ? 'text-[#16A34A]' : 'text-rose-700'}`}>
                          {savReg >= 0 ? `+₹${savReg.toLocaleString('en-IN')}` : `-₹${Math.abs(savReg).toLocaleString('en-IN')}`}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ================================================================ */}
        {/* 4F & 4G & 4H – FINAL BILL-STYLE INVOICE, 10-POINT SUMMARY, PDF & PRINT */}
        {/* ================================================================ */}
        {inv && (
          <div className="bg-white border-2 border-[#E2E8F0] rounded-2xl p-6 sm:p-8 shadow-md space-y-6 print-invoice-container">
            {/* Download & Print Action Header */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#E2E8F0] pb-4 no-print">
              <div className="flex items-center space-x-2 text-xs font-bold text-[#2563EB]">
                <Receipt className="w-4 h-4" />
                <span>H. Export & Print Your Estimated Purchase Quotation</span>
              </div>
              <div className="flex flex-wrap gap-2.5">
                <button
                  type="button"
                  onClick={handleDownloadInvoicePdf}
                  disabled={downloadingInvoicePdf}
                  className="px-4 py-2.5 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-bold flex items-center space-x-1.5 shadow-sm"
                >
                  <Download className="w-4 h-4" />
                  <span>{downloadingInvoicePdf ? 'Generating...' : 'Download Final Invoice as PDF'}</span>
                </button>
                <button
                  type="button"
                  onClick={handlePrintInvoice}
                  className="px-4 py-2.5 rounded-xl bg-[#172033] hover:bg-slate-800 text-white text-xs font-bold flex items-center space-x-1.5 shadow-sm"
                >
                  <Printer className="w-4 h-4" />
                  <span>Print Invoice</span>
                </button>
                <button
                  type="button"
                  onClick={handleDownloadComparisonPdf}
                  disabled={downloadingComparisonPdf || !workflow.transparencyReport}
                  className="px-4 py-2.5 rounded-xl bg-[#16A34A] hover:bg-emerald-700 text-white text-xs font-bold flex items-center space-x-1.5 shadow-sm"
                >
                  <FileSpreadsheet className="w-4 h-4" />
                  <span>{downloadingComparisonPdf ? 'Generating...' : 'Download Payment Comparison as PDF'}</span>
                </button>
              </div>
            </div>

            {/* INVOICE BRANDED LETTERHEAD */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-[#F5F7FA] border border-[#E2E8F0] rounded-2xl p-5">
              <div className="flex items-center space-x-3">
                <div className="w-12 h-12 rounded-xl bg-[#2563EB] flex items-center justify-center text-white shadow-sm">
                  <Shield className="w-6 h-6" />
                </div>
                <div>
                  <div className="text-xs font-bold text-[#2563EB] uppercase tracking-wider">
                    {inv.document_label} (Not a seller-issued tax invoice)
                  </div>
                  <h2 className="text-xl sm:text-2xl font-extrabold text-[#172033]">
                    CLEAREMI – ESTIMATED PURCHASE COST INVOICE
                  </h2>
                  <p className="text-xs text-[#64748B]">Every Rupee Explained. Understand total purchase cost before visiting the shop.</p>
                </div>
              </div>
              <div className="text-xs space-y-1 sm:text-right">
                <div><span className="text-[#64748B]">Invoice Ref:</span> <strong className="font-mono text-[#172033]">{inv.invoice_ref}</strong></div>
                <div><span className="text-[#64748B]">Generated Date:</span> <strong className="text-[#172033]">{inv.generated_date}</strong></div>
                <div>
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${
                    inv.verification_status === 'Verified'
                      ? 'bg-emerald-50 text-[#16A34A] border-emerald-200'
                      : 'bg-amber-50 text-[#D97706] border-amber-200'
                  }`}>
                    Verification Status: {inv.verification_status}
                  </span>
                </div>
              </div>
            </div>

            {inv.is_provisional && (
              <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-[#D97706] flex items-center space-x-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>
                  <strong>Provisional Quotation:</strong> Some scheme rates, minimum down payment rules, or card merchant terms require verification before finalising purchase.
                </span>
              </div>
            )}

            {/* Section 1 & Section 2 side by side */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Section 1 – Product Information */}
              <div className="border border-[#E2E8F0] rounded-xl overflow-hidden">
                <div className="bg-[#F5F7FA] px-4 py-2.5 border-b border-[#E2E8F0] text-xs font-extrabold text-[#172033] uppercase">
                  Section 1 – Product Information
                </div>
                <table className="w-full text-xs">
                  <tbody className="divide-y divide-[#E2E8F0]">
                    <tr><td className="py-2 px-4 text-[#64748B]">Product Name</td><td className="py-2 px-4 font-bold text-right">{inv.section_1_product_info.product_name}</td></tr>
                    <tr><td className="py-2 px-4 text-[#64748B]">Product Category</td><td className="py-2 px-4 font-semibold text-right">{inv.section_1_product_info.product_category}</td></tr>
                    <tr><td className="py-2 px-4 text-[#64748B]">Product Price</td><td className="py-2 px-4 font-mono font-bold text-right">{formatINR(inv.section_1_product_info.product_price)}</td></tr>
                    <tr><td className="py-2 px-4 text-[#64748B]">Finance Company</td><td className="py-2 px-4 font-bold text-right">{inv.section_1_product_info.finance_company}</td></tr>
                    <tr><td className="py-2 px-4 text-[#64748B]">Credit Card Availability</td><td className="py-2 px-4 font-bold text-right">{inv.section_1_product_info.credit_card_availability}</td></tr>
                    {inv.section_1_product_info.credit_card_availability === 'YES' && (
                      <tr><td className="py-2 px-4 text-[#64748B]">Selected Bank / Card</td><td className="py-2 px-4 font-semibold text-right">{inv.section_1_product_info.selected_bank_card}</td></tr>
                    )}
                    <tr><td className="py-2 px-4 text-[#64748B]">Selected Scheme</td><td className="py-2 px-4 font-semibold text-right">{inv.section_1_product_info.selected_scheme}</td></tr>
                  </tbody>
                </table>
              </div>

              {/* Section 2 – Purchase Price Breakdown */}
              <div className="border border-[#E2E8F0] rounded-xl overflow-hidden">
                <div className="bg-[#F5F7FA] px-4 py-2.5 border-b border-[#E2E8F0] text-xs font-extrabold text-[#172033] uppercase">
                  Section 2 – Purchase Price Breakdown
                </div>
                <table className="w-full text-xs">
                  <tbody className="divide-y divide-[#E2E8F0]">
                    <tr><td className="py-2 px-4 text-[#64748B]">Original Product Price</td><td className="py-2 px-4 font-mono font-bold text-right">{formatINR(inv.section_2_price_breakdown.original_product_price)}</td></tr>
                    {inv.section_2_price_breakdown.eligible_instant_discount > 0 && (
                      <>
                        <tr><td className="py-2 px-4 text-[#16A34A]">Eligible Instant Discount</td><td className="py-2 px-4 font-mono font-bold text-[#16A34A] text-right">- {formatINR(inv.section_2_price_breakdown.eligible_instant_discount)}</td></tr>
                        <tr><td className="py-2 px-4 text-[#64748B]">Discounted Product Price</td><td className="py-2 px-4 font-mono font-bold text-right">{formatINR(inv.section_2_price_breakdown.discounted_product_price)}</td></tr>
                      </>
                    )}
                    <tr>
                      <td className="py-2 px-4 text-[#64748B]">
                        Minimum Down Payment {inv.section_2_price_breakdown.minimum_down_payment_pct !== null ? `(${inv.section_2_price_breakdown.minimum_down_payment_pct}%)` : ''}
                      </td>
                      <td className="py-2 px-4 font-mono font-semibold text-right">
                        {inv.section_2_price_breakdown.minimum_down_payment_available
                          ? formatINR(inv.section_2_price_breakdown.minimum_down_payment)
                          : 'Verification Required'}
                      </td>
                    </tr>
                    <tr><td className="py-2 px-4 text-[#64748B]">Selected Down Payment</td><td className="py-2 px-4 font-mono font-bold text-right">{formatINR(inv.section_2_price_breakdown.selected_down_payment)}</td></tr>
                    <tr className="bg-blue-50/50"><td className="py-2.5 px-4 font-bold text-[#172033]">Financed Amount</td><td className="py-2.5 px-4 font-mono font-extrabold text-[#2563EB] text-right">{formatINR(inv.section_2_price_breakdown.financed_amount)}</td></tr>
                  </tbody>
                </table>
                <div className="px-4 py-2 bg-[#F5F7FA] border-t border-[#E2E8F0] text-[11px] text-[#64748B]">
                  {inv.section_2_price_breakdown.price_tax_note}
                </div>
              </div>
            </div>

            {/* Section 3 & Section 4 side by side */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Section 3 – Finance Charges */}
              <div className="border border-[#E2E8F0] rounded-xl overflow-hidden">
                <div className="bg-[#F5F7FA] px-4 py-2.5 border-b border-[#E2E8F0] text-xs font-extrabold text-[#172033] uppercase">
                  Section 3 – Finance Charges
                </div>
                {inv.section_3_finance_charges.calculation_available ? (
                  <table className="w-full text-xs">
                    <tbody className="divide-y divide-[#E2E8F0]">
                      <tr><td className="py-2 px-4 text-[#64748B]">Interest Rate</td><td className="py-2 px-4 font-semibold text-right">{inv.section_3_finance_charges.interest_rate}% p.a.</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Interest Method</td><td className="py-2 px-4 font-semibold capitalize text-right">{inv.section_3_finance_charges.interest_method.replace(/_/g, ' ')}</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Loan Tenure</td><td className="py-2 px-4 font-semibold text-right">{inv.section_3_finance_charges.loan_tenure} Months</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Total Interest</td><td className="py-2 px-4 font-mono text-[#D97706] font-bold text-right">{formatINR(inv.section_3_finance_charges.total_interest)}</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Processing Fee</td><td className="py-2 px-4 font-mono text-right">{formatINR(inv.section_3_finance_charges.processing_fee)}</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">GST on Processing Fee & Interest</td><td className="py-2 px-4 font-mono text-right">{formatINR(inv.section_3_finance_charges.gst_total)}</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Other Compulsory Lender Charges</td><td className="py-2 px-4 font-mono text-right">{formatINR(inv.section_3_finance_charges.other_compulsory_lender_charges)}</td></tr>
                      <tr className="bg-amber-50/50"><td className="py-2.5 px-4 font-bold text-[#172033]">Total Finance Charges</td><td className="py-2.5 px-4 font-mono font-extrabold text-[#D97706] text-right">{formatINR(inv.section_3_finance_charges.total_finance_charges)}</td></tr>
                    </tbody>
                  </table>
                ) : (
                  <div className="p-4 text-xs text-[#D97706]">
                    Finance charge calculation unavailable – verification of minimum down payment / lender scheme required.
                  </div>
                )}
              </div>

              {/* Section 4 – EMI Details */}
              <div className="border border-[#E2E8F0] rounded-xl overflow-hidden">
                <div className="bg-[#F5F7FA] px-4 py-2.5 border-b border-[#E2E8F0] text-xs font-extrabold text-[#172033] uppercase">
                  Section 4 – EMI Details
                </div>
                {inv.section_4_emi_details.calculation_available ? (
                  <table className="w-full text-xs">
                    <tbody className="divide-y divide-[#E2E8F0]">
                      <tr><td className="py-2 px-4 text-[#64748B]">Monthly EMI</td><td className="py-2 px-4 font-mono font-extrabold text-[#2563EB] text-right text-sm">{formatINR(inv.section_4_emi_details.monthly_emi)}</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Number of EMIs</td><td className="py-2 px-4 font-semibold text-right">{inv.section_4_emi_details.number_of_emis} Months</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Total EMI Repayment</td><td className="py-2 px-4 font-mono text-right">{formatINR(inv.section_4_emi_details.total_emi_repayment)}</td></tr>
                      <tr><td className="py-2 px-4 text-[#64748B]">Down Payment</td><td className="py-2 px-4 font-mono text-right">{formatINR(inv.section_4_emi_details.down_payment)}</td></tr>
                      <tr className="bg-emerald-50/70"><td className="py-2.5 px-4 font-bold text-[#172033]">Total Customer Payment</td><td className="py-2.5 px-4 font-mono font-extrabold text-[#16A34A] text-right text-sm">{formatINR(inv.section_4_emi_details.total_customer_payment)}</td></tr>
                    </tbody>
                  </table>
                ) : (
                  <div className="p-4 text-xs text-[#64748B]">
                    EMI repayment details require a verified finance scheme. Compare verified lenders or card options above.
                  </div>
                )}
              </div>
            </div>

            {/* Section 5 – Credit Card Offer Details (If applicable) */}
            {inv.section_5_credit_card_details.applicable && (
              <div className="border border-[#E2E8F0] rounded-xl overflow-hidden">
                <div className="bg-[#F5F7FA] px-4 py-2.5 border-b border-[#E2E8F0] text-xs font-extrabold text-[#172033] uppercase">
                  Section 5 – Credit Card Offer Details ({inv.section_5_credit_card_details.best_card_option})
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-6 divide-y sm:divide-y-0 sm:divide-x divide-[#E2E8F0] text-xs">
                  <div className="p-3.5"><span className="text-[10px] text-[#64748B] block">Eligible Instant Discount</span><strong className="font-mono text-[#16A34A]">{formatINR(inv.section_5_credit_card_details.eligible_instant_discount)}</strong></div>
                  <div className="p-3.5"><span className="text-[10px] text-[#64748B] block">Cashback (Post-Purchase)</span><strong className="font-mono text-[#2563EB]">{formatINR(inv.section_5_credit_card_details.cashback)}</strong></div>
                  <div className="p-3.5"><span className="text-[10px] text-[#64748B] block">EMI Interest</span><strong className="font-mono text-[#D97706]">{formatINR(inv.section_5_credit_card_details.emi_interest)}</strong></div>
                  <div className="p-3.5"><span className="text-[10px] text-[#64748B] block">Processing Fee</span><strong className="font-mono">{formatINR(inv.section_5_credit_card_details.processing_fee)}</strong></div>
                  <div className="p-3.5"><span className="text-[10px] text-[#64748B] block">GST & Taxes</span><strong className="font-mono">{formatINR(inv.section_5_credit_card_details.gst_and_taxes)}</strong></div>
                  <div className="p-3.5 bg-blue-50/50"><span className="text-[10px] text-[#2563EB] font-bold block">Final Card Payment Cost</span><strong className="font-mono text-[#2563EB]">{formatINR(inv.section_5_credit_card_details.final_card_payment_cost)}</strong></div>
                </div>
              </div>
            )}

            {/* Section 6 – Final Cost Summary */}
            <div className="border-2 border-[#2563EB]/40 rounded-xl overflow-hidden bg-blue-50/20">
              <div className="bg-[#2563EB] px-4 py-2.5 text-xs font-extrabold text-white uppercase">
                Section 6 – Final Cost Summary
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 p-4 text-xs">
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Immediate Amount Required</span>
                  <strong className="text-base font-extrabold text-[#172033]">{formatINR(inv.section_6_final_summary.immediate_amount_required)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Down Payment Required</span>
                  <strong className="text-base font-extrabold text-[#172033]">{formatINR(inv.section_6_final_summary.down_payment_required)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Monthly EMI</span>
                  <strong className="text-base font-extrabold text-[#2563EB]">{formatINR(inv.section_6_final_summary.monthly_emi)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Total Interest</span>
                  <strong className="text-base font-extrabold text-[#D97706]">{formatINR(inv.section_6_final_summary.total_interest)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Total Compulsory Charges</span>
                  <strong className="text-base font-extrabold text-[#172033]">{formatINR(inv.section_6_final_summary.total_compulsory_charges)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Total Payment (Selected Plan)</span>
                  <strong className="text-base font-extrabold text-[#172033]">{formatINR(inv.section_6_final_summary.total_payment)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0]">
                  <span className="text-[10px] text-[#64748B] block">Best Qualifying Cashback (Separate)</span>
                  <strong className="text-base font-extrabold text-[#2563EB]">{formatINR(inv.section_6_final_summary.best_available_cashback)}</strong>
                </div>
                <div className="bg-emerald-50 p-3 rounded-xl border border-emerald-300">
                  <span className="text-[10px] text-[#16A34A] font-bold block">Effective Final Cost</span>
                  <strong className="text-lg font-extrabold text-[#16A34A]">{formatINR(inv.section_6_final_summary.effective_final_cost)}</strong>
                </div>
                <div className="bg-white p-3 rounded-xl border border-[#E2E8F0] sm:col-span-2 lg:col-span-2">
                  <span className="text-[10px] text-[#64748B] block">Difference vs Regular Payment ({formatINR(inv.section_6_final_summary.regular_payment_cost)})</span>
                  <strong className={`text-base font-extrabold ${inv.section_6_final_summary.difference_compared_with_regular_payment <= 0 ? 'text-[#16A34A]' : 'text-[#D97706]'}`}>
                    {inv.section_6_final_summary.difference_compared_with_regular_payment > 0
                      ? `+${formatINR(inv.section_6_final_summary.difference_compared_with_regular_payment)} more than cash`
                      : `${formatINR(Math.abs(inv.section_6_final_summary.difference_compared_with_regular_payment))} saved vs cash`}
                  </strong>
                </div>
              </div>
            </div>

            {/* Section G – YOUR EXPECTED PURCHASE COST (10 Questions Summary) */}
            <div className="border border-[#E2E8F0] rounded-2xl p-5 bg-[#F5F7FA] space-y-4">
              <div>
                <span className="text-xs font-bold text-[#16A34A] uppercase tracking-wider block">
                  G. Final Result – Before Visiting the Shop
                </span>
                <h3 className="text-xl font-extrabold text-[#172033]">YOUR EXPECTED PURCHASE COST</h3>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                {inv.shop_checklist_10.map((item, idx) => (
                  <div key={idx} className="bg-white p-3.5 rounded-xl border border-[#E2E8F0] space-y-1">
                    <div className="font-bold text-[#172033]">{item.q}</div>
                    <div className="text-[#2563EB] font-semibold">{item.a}</div>
                  </div>
                ))}
              </div>

              <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-[#172033]">
                <strong>Disclaimer:</strong> {inv.disclaimer}
              </div>

              {inv.official_sources.length > 0 && (
                <div className="pt-2 border-t border-[#E2E8F0] space-y-1.5 text-[11px] text-[#64748B]">
                  <strong className="text-[#172033] block">Official Source References:</strong>
                  <div className="flex flex-wrap gap-3">
                    {inv.official_sources.map((src, i) => (
                      <a key={i} href={src.url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                        <span>{src.provider}: {src.title} (Verified {src.last_verified_date})</span>
                        <ExternalLink className="w-3 h-3 ml-1" />
                      </a>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </section>
    </div>
  );
};
