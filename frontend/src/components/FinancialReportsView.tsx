import { useState, useEffect } from 'react';
import {
  ClipboardList, Download, ExternalLink, CheckCircle2, AlertTriangle, HelpCircle, History
} from 'lucide-react';
import {
  fetchSavedAnalysesV2, fetchSavedAnalysisByIdV2, exportTransparencyPdfV2
} from '../api';
import type { PurchaseWorkflowState, TransparencyReportV2 } from '../api';

interface Props {
  workflow: PurchaseWorkflowState;
}

export const FinancialReportsView = ({ workflow }: Props) => {
  const [report, setReport] = useState<TransparencyReportV2 | null>(workflow.transparencyReport);
  const [savedList, setSavedList] = useState<any[]>([]);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    if (workflow.transparencyReport) {
      setReport(workflow.transparencyReport);
    }
    fetchSavedAnalysesV2().then(setSavedList).catch(console.error);
  }, [workflow.transparencyReport]);

  const handleLoadSaved = async (id: number) => {
    try {
      const res = await fetchSavedAnalysisByIdV2(id);
      setReport(res.transparency_report);
    } catch (err) {
      console.error(err);
    }
  };

  const handleDownloadPdf = async () => {
    if (!report) return;
    setDownloading(true);
    try {
      await exportTransparencyPdfV2(report);
    } catch (err: any) {
      alert('PDF export failed: ' + err.message);
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-4">
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-5">
        <div className="space-y-1">
          <div className="inline-flex items-center space-x-2 text-[#2563EB] text-xs font-semibold bg-blue-50 px-3 py-1 rounded-full border border-blue-200">
            <ClipboardList className="w-4 h-4" />
            <span>Final Financial Transparency Report (Sections A–H)</span>
          </div>
          <h1 className="text-3xl font-extrabold text-[#172033]">Financial Reports</h1>
        </div>

        {report && (
          <button
            type="button"
            onClick={handleDownloadPdf}
            disabled={downloading}
            className="px-5 py-2.5 rounded-xl bg-[#16A34A] hover:bg-emerald-700 text-white font-bold text-xs flex items-center space-x-2 shadow-sm"
          >
            <Download className="w-4 h-4" />
            <span>{downloading ? 'Generating PDF...' : 'Download Official Transparency PDF'}</span>
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-4 bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-sm space-y-3">
          <h2 className="text-xs font-bold text-[#64748B] uppercase tracking-wider flex items-center">
            <History className="w-3.5 h-3.5 mr-1.5" /> Saved Transparency Reports
          </h2>
          {savedList.length === 0 ? (
            <p className="text-xs text-[#64748B]">Run an analysis in "Finance Company Analysis" to save your first report.</p>
          ) : (
            <div className="space-y-2 max-h-[500px] overflow-y-auto">
              {savedList.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => handleLoadSaved(item.id)}
                  className="w-full text-left p-3 rounded-xl bg-[#F5F7FA] hover:bg-blue-50 border border-[#E2E8F0] transition-colors space-y-1"
                >
                  <div className="flex justify-between items-center">
                    <span className="text-xs font-bold text-[#172033] truncate">{item.product_name}</span>
                    <span className="text-xs font-mono font-bold text-[#16A34A]">₹{item.product_price.toLocaleString('en-IN')}</span>
                  </div>
                  <div className="text-[10px] text-[#64748B]">
                    #{item.id} • {item.tenure_months}M • {item.has_credit_card ? 'With Card Comparison' : 'Lender Only'}
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="lg:col-span-8 space-y-5">
          {!report ? (
            <div className="bg-white border border-[#E2E8F0] rounded-2xl p-10 text-center space-y-2">
              <ClipboardList className="w-10 h-10 mx-auto text-[#64748B]" />
              <p className="text-sm font-semibold text-[#172033]">No report selected yet.</p>
              <p className="text-xs text-[#64748B]">Complete "Finance Company Analysis" or select a saved report on the left.</p>
            </div>
          ) : (
            <>
              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <h3 className="text-sm font-bold text-[#2563EB] uppercase">A. Customer Product & B. Selected Finance Company</h3>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Product</span>
                    <strong className="text-[#172033]">{report.A_customer_product_info.product_name}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Category</span>
                    <strong className="text-[#172033]">{report.A_customer_product_info.product_category}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Cash Price</span>
                    <strong className="text-[#172033]">₹{report.A_customer_product_info.product_cash_price.toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Finance Company</span>
                    <strong className="text-[#172033]">{report.B_selected_finance_company.company_name}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Scheme & Method</span>
                    <strong className="text-[#172033]">{report.B_selected_finance_company.scheme_name || 'N/A'}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Rate / Min DP</span>
                    <strong className="text-[#172033]">
                      {report.B_selected_finance_company.interest_rate ?? 'Unverified'}% | Min DP ₹{(report.B_selected_finance_company.minimum_down_payment || 0).toLocaleString('en-IN')}
                    </strong>
                  </div>
                </div>
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-3">
                <h3 className="text-sm font-bold text-[#2563EB] uppercase">C. Credit Card Information</h3>
                {report.C_credit_card_info.has_credit_card ? (
                  <div className="space-y-2 text-xs">
                    <div className="text-[#172033]">
                      Cards Evaluated: {report.C_credit_card_info.cards.map((c) => `${c.bank_name} (${c.variant_category})`).join(', ')}
                    </div>
                    {report.C_credit_card_info.available_offers.map((o, i) => (
                      <div key={i} className="p-2.5 rounded-lg bg-[#F5F7FA] border border-[#E2E8F0] flex flex-wrap justify-between gap-2">
                        <span className="text-[#172033] font-semibold">{o.offer_title}</span>
                        <span className={o.is_eligible ? 'text-[#16A34A] font-semibold' : 'text-[#D97706] font-semibold'}>{o.eligibility_status}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-[#64748B]">No credit card added for this analysis.</p>
                )}
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <h3 className="text-sm font-bold text-[#2563EB] uppercase">D. Charge Breakdown & E. Financial Calculations</h3>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Financed Amount</span>
                    <strong className="text-[#172033]">₹{report.E_financial_calculations.financed_amount.toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-emerald-50 border border-emerald-200 p-3 rounded-xl">
                    <span className="text-[#64748B] block">Monthly EMI</span>
                    <strong className="text-[#16A34A]">₹{report.E_financial_calculations.monthly_emi.toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Total Interest</span>
                    <strong className="text-[#172033]">₹{report.E_financial_calculations.total_interest.toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Processing + GST</span>
                    <strong className="text-[#172033]">₹{(report.D_charge_breakdown.processing_fee + report.D_charge_breakdown.gst).toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Dealer Charges</span>
                    <strong className="text-[#D97706]">₹{report.D_charge_breakdown.dealer_charges.toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Agent Charges</span>
                    <strong className="text-[#D97706]">₹{report.D_charge_breakdown.agent_charges.toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-[#F5F7FA] border border-[#E2E8F0] p-3 rounded-xl">
                    <span className="text-[#64748B] block">Doc & Other Extra</span>
                    <strong className="text-[#172033]">₹{(report.D_charge_breakdown.documentation_charges + report.D_charge_breakdown.other_additional_costs).toLocaleString('en-IN')}</strong>
                  </div>
                  <div className="bg-blue-50 border border-blue-200 p-3 rounded-xl">
                    <span className="text-[#2563EB] block">Total Customer Payment</span>
                    <strong className="text-[#172033]">₹{report.E_financial_calculations.total_customer_payment.toLocaleString('en-IN')}</strong>
                  </div>
                </div>
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-3">
                <h3 className="text-sm font-bold text-[#2563EB] uppercase">F. Offer Comparison Summary</h3>
                <div className="space-y-2 text-xs">
                  {report.F_offer_comparison.options.map((o) => (
                    <div key={o.option_key} className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] flex flex-wrap justify-between items-center gap-2">
                      <div>
                        <strong className="text-[#172033]">{o.option_label}</strong>
                        <div className="text-[11px] text-[#64748B]">{o.notes}</div>
                      </div>
                      <div className="text-right font-mono">
                        <div className="font-bold text-[#172033]">Net Cost: ₹{o.net_effective_cost.toLocaleString('en-IN')}</div>
                        {o.monthly_emi > 0 && <div className="text-[#16A34A] font-semibold">EMI: ₹{o.monthly_emi.toLocaleString('en-IN')}/mo</div>}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <h3 className="text-sm font-bold text-[#2563EB] uppercase">G. Verification Report & H. Final Explanation</h3>
                <p className="text-sm text-[#172033] font-semibold bg-blue-50 border border-blue-200 p-3.5 rounded-xl">
                  {report.H_final_explanation.summary_headline}
                </p>

                <ul className="space-y-1.5 text-xs text-[#172033] list-disc list-inside">
                  {report.H_final_explanation.key_takeaways.map((tk, i) => (
                    <li key={i}>{tk}</li>
                  ))}
                </ul>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs pt-2">
                  <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 space-y-1">
                    <span className="font-bold text-[#16A34A] flex items-center">
                      <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> Verified Information
                    </span>
                    {report.G_verification_report.verified_information.map((v, i) => (
                      <div key={i} className="text-[#172033]">• {v}</div>
                    ))}
                  </div>
                  <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 space-y-1">
                    <span className="font-bold text-[#D97706] flex items-center">
                      <AlertTriangle className="w-3.5 h-3.5 mr-1" /> Unverified / Missing Information
                    </span>
                    {[...report.G_verification_report.unverified_information, ...report.G_verification_report.missing_information].length === 0 ? (
                      <div className="text-[#64748B] flex items-center"><HelpCircle className="w-3 h-3 mr-1" /> None flagged.</div>
                    ) : (
                      [...report.G_verification_report.unverified_information, ...report.G_verification_report.missing_information].map((u, i) => (
                        <div key={i} className="text-[#172033]">• {u}</div>
                      ))
                    )}
                  </div>
                </div>

                {report.G_verification_report.official_source_links.length > 0 && (
                  <div className="pt-2 border-t border-[#E2E8F0] space-y-1 text-xs">
                    <span className="font-bold text-[#64748B] block">Official Source Links:</span>
                    {report.G_verification_report.official_source_links.map((s, i) => (
                      <div key={i} className="flex flex-wrap items-center justify-between text-[#172033]">
                        <span>{s.title} (Last verified: {s.last_verified_date})</span>
                        <a href={s.url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                          Source <ExternalLink className="w-3 h-3 ml-1" />
                        </a>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
