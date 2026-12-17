import { useState, useEffect } from 'react';
import {
  GitCompare, CheckCircle2, AlertTriangle, RefreshCw, ClipboardList,
  TrendingDown, DollarSign, Sparkles, ArrowRight, Download, Eye, ExternalLink, X, Award
} from 'lucide-react';
import { comparePurchaseV2, exportTransparencyPdfV2 } from '../api';
import type { PurchaseWorkflowState, ComparisonOptionV2 } from '../api';
import type { AppTab } from './Navbar';

interface Props {
  workflow: PurchaseWorkflowState;
  setWorkflow: React.Dispatch<React.SetStateAction<PurchaseWorkflowState>>;
  onNavigate: (tab: AppTab) => void;
}

export const CompareOptionsView = ({ workflow, setWorkflow, onNavigate }: Props) => {
  const [loading, setLoading] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [inspectedOption, setInspectedOption] = useState<ComparisonOptionV2 | null>(null);

  const runComparison = async () => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const res = await comparePurchaseV2({
        product_name: workflow.productName || 'Consumer Product',
        category_slug: workflow.categorySlug,
        product_price: workflow.productPrice,
        down_payment: workflow.downPayment,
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
      setErrorMsg(err.message || 'Comparison failed.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (workflow.productPrice > 0) {
      runComparison();
    }
  }, []);

  const handleExportPdf = async () => {
    if (!workflow.transparencyReport) return;
    setDownloadingPdf(true);
    try {
      await exportTransparencyPdfV2(workflow.transparencyReport);
    } catch (err: any) {
      alert('Failed to download PDF: ' + err.message);
    } finally {
      setDownloadingPdf(false);
    }
  };

  const comp = workflow.comparison;
  const maxCost = comp ? Math.max(...comp.options.map((o) => o.net_effective_cost), 1) : 1;

  return (
    <div className="max-w-7xl mx-auto space-y-8 py-4">
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-5">
        <div className="space-y-1.5">
          <div className="inline-flex items-center space-x-2 text-[#2563EB] text-xs font-semibold bg-blue-50 px-3 py-1 rounded-full border border-blue-200">
            <GitCompare className="w-4 h-4" />
            <span>Complete Multi-Bank & Credit Card Comparison Engine</span>
          </div>
          <h1 className="text-3xl font-extrabold text-[#172033]">Compare Payment Options</h1>
          <p className="text-sm text-[#64748B]">
            Comparing all available verified banks, finance companies, credit card offers, and non-financed purchase for{' '}
            <strong className="text-[#172033]">{workflow.productName}</strong> at ₹{workflow.productPrice.toLocaleString('en-IN')}.
          </p>
        </div>

        <div className="flex flex-wrap gap-2.5">
          <button
            type="button"
            onClick={runComparison}
            disabled={loading}
            className="px-4 py-2.5 rounded-xl bg-[#F5F7FA] hover:bg-slate-200 border border-[#E2E8F0] text-xs font-bold text-[#172033] flex items-center space-x-2"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            <span>{loading ? 'Comparing All Banks...' : 'Refresh All Options'}</span>
          </button>

          {workflow.transparencyReport && (
            <button
              type="button"
              onClick={handleExportPdf}
              disabled={downloadingPdf}
              className="px-4 py-2.5 rounded-xl bg-[#16A34A] hover:bg-emerald-700 text-xs font-bold text-white flex items-center space-x-2 shadow-sm"
            >
              <Download className="w-4 h-4" />
              <span>{downloadingPdf ? 'Exporting...' : 'Export Comparison PDF'}</span>
            </button>
          )}

          {comp && (
            <button
              type="button"
              onClick={() => onNavigate('reports')}
              className="px-5 py-2.5 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-xs font-bold text-white flex items-center space-x-2 shadow-sm"
            >
              <ClipboardList className="w-4 h-4" />
              <span>Full Transparency Report</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center space-x-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {comp && (
        <div className="space-y-8">
          {comp.summary.is_provisional && (
            <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-[#D97706] text-xs space-y-1.5">
              <div className="flex items-center space-x-2 font-bold">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>Provisional Comparison: One or more options contain missing or unverified conditions.</span>
              </div>
              {comp.summary.missing_information && comp.summary.missing_information.length > 0 && (
                <ul className="list-disc list-inside text-[#172033] pl-2">
                  {comp.summary.missing_information.map((m, idx) => (
                    <li key={idx}>{m}</li>
                  ))}
                </ul>
              )}
            </div>
          )}

          {/* Key Highlights Row (Lowest Cost, Lowest EMI, Highest Cost, Highest Savings, Best Offer) */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-4 space-y-1">
              <span className="text-[11px] font-bold text-[#16A34A] uppercase flex items-center">
                <TrendingDown className="w-3.5 h-3.5 mr-1" /> Lowest Verified Total Cost
              </span>
              <div className="text-xl font-extrabold text-[#16A34A]">
                ₹{comp.summary.lowest_total_cost_amount.toLocaleString('en-IN')}
              </div>
              <div className="text-xs text-[#172033] font-medium truncate">{comp.summary.lowest_total_cost_option}</div>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-2xl p-4 space-y-1">
              <span className="text-[11px] font-bold text-[#2563EB] uppercase flex items-center">
                <DollarSign className="w-3.5 h-3.5 mr-1" /> Lowest Monthly EMI
              </span>
              <div className="text-xl font-extrabold text-[#2563EB]">
                {comp.summary.lowest_monthly_emi_amount > 0
                  ? `₹${comp.summary.lowest_monthly_emi_amount.toLocaleString('en-IN')}/mo`
                  : 'N/A'}
              </div>
              <div className="text-xs text-[#172033] truncate">
                {comp.summary.lowest_monthly_emi_option || 'No EMI option'}
              </div>
            </div>

            <div className="bg-rose-50 border border-rose-200 rounded-2xl p-4 space-y-1">
              <span className="text-[11px] font-bold text-rose-700 uppercase">Highest Total Cost</span>
              <div className="text-xl font-extrabold text-rose-700">
                ₹{(comp.summary.highest_total_cost_amount || comp.summary.lowest_total_cost_amount).toLocaleString('en-IN')}
              </div>
              <div className="text-xs text-[#172033] truncate">{comp.summary.highest_total_cost_option || '—'}</div>
            </div>

            <div className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-2xl p-4 space-y-1">
              <span className="text-[11px] font-bold text-[#64748B] uppercase">Highest Savings</span>
              <div className="text-xl font-extrabold text-[#172033]">
                ₹{comp.summary.estimated_max_savings.toLocaleString('en-IN')}
              </div>
              <div className="text-xs text-[#64748B]">Savings vs costliest option</div>
            </div>

            <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 space-y-1">
              <span className="text-[11px] font-bold text-[#D97706] uppercase flex items-center">
                <Award className="w-3.5 h-3.5 mr-1" /> Best Eligible Offer
              </span>
              <div className="text-sm font-extrabold text-[#172033] line-clamp-2">
                {comp.summary.best_eligible_offer || comp.summary.lowest_total_cost_option || 'Verified Base Option'}
              </div>
              <div className="text-[11px] text-[#64748B]">Ranked by net total cost</div>
            </div>
          </div>

          {/* Recommendation Banner */}
          <div className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-2xl p-5 space-y-1.5">
            <div className="flex items-center space-x-2 text-[#2563EB] font-bold text-sm">
              <Sparkles className="w-4 h-4" />
              <span>Why One Option Costs Less or More (Not Ranked by Lowest EMI Alone)</span>
            </div>
            <p className="text-sm text-[#172033] leading-relaxed">{comp.summary.recommendation}</p>
          </div>

          {/* Visual Cost Comparison Bars */}
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
            <h2 className="text-base font-bold text-[#172033]">Out-of-Pocket Net Cost Across All Banks, Cards & Payment Methods</h2>
            <div className="space-y-3">
              {comp.options.map((opt) => {
                const widthPct = Math.max(8, Math.round((opt.net_effective_cost / maxCost) * 100));
                const isBest = opt.option_label === comp.summary.lowest_total_cost_option;
                return (
                  <div key={opt.option_key} className="space-y-1">
                    <div className="flex flex-wrap justify-between gap-2 text-xs">
                      <span className="font-semibold text-[#172033] flex items-center gap-2">
                        {opt.option_label}
                        {opt.is_selected_provider && (
                          <span className="px-2 py-0.5 rounded bg-blue-50 text-[#2563EB] border border-blue-200 text-[10px] font-bold">
                            Your Selected Lender
                          </span>
                        )}
                        {isBest && (
                          <span className="px-2 py-0.5 rounded bg-emerald-50 text-[#16A34A] border border-emerald-200 text-[10px] font-bold">
                            Lowest Verified Total Cost
                          </span>
                        )}
                        {opt.is_provisional && (
                          <span className="px-2 py-0.5 rounded bg-amber-50 text-[#D97706] border border-amber-200 text-[10px] font-bold">
                            Provisional
                          </span>
                        )}
                      </span>
                      <span className="font-mono font-bold text-[#172033]">
                        ₹{opt.net_effective_cost.toLocaleString('en-IN')}
                        {(opt.savings_vs_highest || 0) > 0 && (
                          <span className="text-[#16A34A] ml-2 font-sans text-[11px]">
                            (Save ₹{opt.savings_vs_highest!.toLocaleString('en-IN')})
                          </span>
                        )}
                      </span>
                    </div>
                    <div className="w-full h-3 bg-[#F5F7FA] border border-[#E2E8F0] rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full ${isBest ? 'bg-[#16A34A]' : opt.is_provisional ? 'bg-[#D97706]' : 'bg-[#2563EB]'}`}
                        style={{ width: `${widthPct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* 16-Column Comprehensive Comparison Matrix */}
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E2E8F0] pb-3">
              <h2 className="text-lg font-bold text-[#172033]">
                Complete 16-Column Bank & Payment Comparison Matrix
              </h2>
              <span className="text-xs text-[#64748B]">Click "Details" on any row to inspect full calculations & official source</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-[11px] text-left border-collapse">
                <thead className="bg-[#F5F7FA] text-[#64748B] uppercase font-semibold border-b border-[#E2E8F0]">
                  <tr>
                    <th className="py-2.5 px-2 whitespace-nowrap">Bank / Finance Co.</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Scheme / Card</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Product Price</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Discount</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Cashback</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Down Payment</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Financed Amt</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Interest Rate</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Processing Fee</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">GST & Taxes</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Dealer / Agent</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Monthly EMI</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Tenure</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Total Interest</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Total Payment</th>
                    <th className="py-2.5 px-2 whitespace-nowrap">Savings / Diff</th>
                    <th className="py-2.5 px-2 whitespace-nowrap text-right">Breakdown</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E2E8F0] font-mono text-[#172033]">
                  {comp.options.map((opt) => (
                    <tr key={opt.option_key} className={`hover:bg-[#F5F7FA] ${opt.is_selected_provider ? 'bg-blue-50/40' : ''}`}>
                      <td className="py-3 px-2 font-sans font-bold whitespace-nowrap">
                        <div className="flex items-center gap-1.5">
                          {opt.is_eligible && !opt.is_provisional ? (
                            <CheckCircle2 className="w-3.5 h-3.5 text-[#16A34A] shrink-0" />
                          ) : (
                            <AlertTriangle className="w-3.5 h-3.5 text-[#D97706] shrink-0" />
                          )}
                          <span>{opt.provider_name || opt.option_label}</span>
                        </div>
                      </td>
                      <td className="py-3 px-2 font-sans text-[#64748B] max-w-[160px] truncate" title={opt.scheme_or_card || opt.option_label}>
                        {opt.scheme_or_card || opt.option_label}
                      </td>
                      <td className="py-3 px-2">₹{opt.product_price.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2 text-[#16A34A]">₹{opt.discount.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2 text-[#2563EB]">₹{opt.cashback.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2">₹{opt.down_payment.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2">₹{opt.financed_amount.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2 font-sans whitespace-nowrap">
                        {opt.interest_rate !== undefined && opt.interest_rate !== null ? `${opt.interest_rate}% (${opt.interest_method || ''})` : '—'}
                      </td>
                      <td className="py-3 px-2">₹{opt.processing_fee.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2">₹{opt.gst.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2">₹{(opt.agent_dealer_charges + opt.other_lender_charges).toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2 font-bold text-[#2563EB]">
                        {opt.monthly_emi > 0 ? `₹${opt.monthly_emi.toLocaleString('en-IN')}` : '—'}
                      </td>
                      <td className="py-3 px-2">{opt.tenure_months > 0 ? `${opt.tenure_months}m` : 'Upfront'}</td>
                      <td className="py-3 px-2 text-[#D97706]">₹{opt.interest.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2 font-extrabold text-[#172033]">₹{opt.total_payment.toLocaleString('en-IN')}</td>
                      <td className="py-3 px-2 text-[#16A34A] font-semibold">
                        {(opt.savings_vs_highest || 0) > 0 ? `₹${opt.savings_vs_highest!.toLocaleString('en-IN')}` : '₹0'}
                      </td>
                      <td className="py-3 px-2 text-right font-sans">
                        <button
                          type="button"
                          onClick={() => setInspectedOption(opt)}
                          className="px-2.5 py-1 rounded-lg bg-[#F5F7FA] hover:bg-blue-50 border border-[#E2E8F0] text-[#2563EB] font-semibold inline-flex items-center space-x-1"
                        >
                          <Eye className="w-3 h-3" />
                          <span>Details</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Breakdown Inspection Modal */}
      {inspectedOption && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white border border-[#E2E8F0] rounded-2xl max-w-lg w-full p-6 shadow-xl space-y-4">
            <div className="flex items-start justify-between border-b border-[#E2E8F0] pb-3">
              <div>
                <span className="text-[11px] font-bold text-[#2563EB] uppercase">{inspectedOption.provider_name || inspectedOption.category}</span>
                <h3 className="text-lg font-extrabold text-[#172033]">{inspectedOption.option_label}</h3>
              </div>
              <button type="button" onClick={() => setInspectedOption(null)} className="text-[#64748B] hover:text-[#172033]">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">Product Price</span>
                <strong>₹{inspectedOption.product_price.toLocaleString('en-IN')}</strong>
              </div>
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">Instant Discount</span>
                <strong className="text-[#16A34A]">₹{inspectedOption.discount.toLocaleString('en-IN')}</strong>
              </div>
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">Down Payment / Financed</span>
                <strong>₹{inspectedOption.down_payment.toLocaleString('en-IN')} / ₹{inspectedOption.financed_amount.toLocaleString('en-IN')}</strong>
              </div>
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">Interest Rate & Method</span>
                <strong>{inspectedOption.interest_rate ?? 0}% ({inspectedOption.interest_method || 'n/a'})</strong>
              </div>
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">PF + GST</span>
                <strong>₹{inspectedOption.processing_fee.toLocaleString('en-IN')} + ₹{inspectedOption.gst.toLocaleString('en-IN')}</strong>
              </div>
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">Cashback (Post-Purchase)</span>
                <strong className="text-[#2563EB]">₹{inspectedOption.cashback.toLocaleString('en-IN')}</strong>
              </div>
              <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                <span className="text-[#64748B] block">Total Payment Payable</span>
                <strong className="text-[#172033]">₹{inspectedOption.total_payment.toLocaleString('en-IN')}</strong>
              </div>
              <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200">
                <span className="text-[#16A34A] block font-semibold">Net Effective Cost</span>
                <strong className="text-[#16A34A] text-sm">₹{inspectedOption.net_effective_cost.toLocaleString('en-IN')}</strong>
              </div>
            </div>

            <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs space-y-1">
              <div className="font-semibold text-[#172033]">Verification & Calculation Notes:</div>
              <p className="text-[#64748B]">{inspectedOption.notes}</p>
              {inspectedOption.source_url && (
                <div className="pt-1 flex justify-between items-center text-[11px]">
                  <span className="text-[#64748B]">Verified: {inspectedOption.last_verified_date || 'Checked'}</span>
                  <a href={inspectedOption.source_url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                    Official Source <ExternalLink className="w-3 h-3 ml-1" />
                  </a>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
