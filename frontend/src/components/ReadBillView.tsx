import React, { useState } from 'react';
import {
  UploadCloud, CheckCircle2, AlertTriangle, XCircle, HelpCircle, Download,
  FileSearch, ShieldAlert, ExternalLink, Sparkles, AlertCircle, RefreshCw,
  MessageSquareWarning, Copy, Edit3, Eye, ShieldCheck, Check
} from 'lucide-react';
import type { Translations, LanguageCode } from '../translations';
import { uploadBill, fetchSampleBill, downloadReportPdf, prepareComplaintV2, exportComplaintPdfV2 } from '../api';
import type { BillAnalysis, PreparedComplaintV2 } from '../api';

interface ReadBillViewProps {
  t: Translations;
  language: LanguageCode;
}

export const ReadBillView = ({ t, language }: ReadBillViewProps) => {
  const [, setFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [loadingStep, setLoadingStep] = useState<string>('');
  const [analysis, setAnalysis] = useState<BillAnalysis | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [activeSubTab, setActiveSubTab] = useState<'report' | 'raw_details' | 'sources'>('report');
  const [downloadingPdf, setDownloadingPdf] = useState(false);

  // Complaint decision & preparation states
  const [wantsComplaint, setWantsComplaint] = useState<boolean | null>(null);
  const [cFullName, setCFullName] = useState('');
  const [cEmail, setCEmail] = useState('');
  const [cPhone, setCPhone] = useState('');
  const [cCompany, setCCompany] = useState('');
  const [cDealer, setCDealer] = useState('');
  const [cProduct, setCProduct] = useState('');
  const [cPurchaseDate, setCPurchaseDate] = useState('');
  const [cInvoiceNo, setCInvoiceNo] = useState('');
  const [cTxAmount, setCTxAmount] = useState<number>(0);
  const [cExtraChargeName, setCExtraChargeName] = useState('');
  const [cExtraChargeAmt, setCExtraChargeAmt] = useState<number>(0);
  const [cIssueDesc, setCIssueDesc] = useState('');
  const [cInformed, setCInformed] = useState(false);
  const [cAgreed, setCAgreed] = useState(false);
  const [cResolution, setCResolution] = useState<'clarification' | 'refund_request' | 'correction'>('refund_request');
  const [cInvoiceFile, setCInvoiceFile] = useState<File | null>(null);
  const [cReceiptFile, setCReceiptFile] = useState<File | null>(null);
  const [cAgreementFile, setCAgreementFile] = useState<File | null>(null);
  const [preparingComplaint, setPreparingComplaint] = useState(false);
  const [complaintError, setComplaintError] = useState<string | null>(null);
  const [preparedComplaint, setPreparedComplaint] = useState<PreparedComplaintV2 | null>(null);
  const [editableDraft, setEditableDraft] = useState('');
  const [editingDraft, setEditingDraft] = useState(false);
  const [copiedDraft, setCopiedDraft] = useState(false);
  const [exportingComplaintPdf, setExportingComplaintPdf] = useState(false);

  const prefillComplaintFromAnalysis = (res: BillAnalysis) => {
    setWantsComplaint(null);
    setPreparedComplaint(null);
    setComplaintError(null);
    setCCompany(res.actual_summary.detected_lender || '');
    setCProduct(res.actual_summary.product_name || '');
    setCTxAmount(res.actual_summary.total_amount_payable || 0);
    if (res.extra_charges.length > 0) {
      setCExtraChargeName(res.extra_charges[0].title);
      setCExtraChargeAmt(res.extra_charges[0].amount);
      setCIssueDesc(res.extra_charges[0].explanation);
    } else {
      setCExtraChargeName('');
      setCExtraChargeAmt(0);
      setCIssueDesc('');
    }
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") setDragActive(true);
    else if (e.type === "dragleave") setDragActive(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) processFile(e.dataTransfer.files[0]);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) processFile(e.target.files[0]);
  };

  const processFile = async (uploadedFile: File) => {
    setFile(uploadedFile);
    setErrorMsg(null);
    setLoading(true);
    setAnalysis(null);

    try {
      setLoadingStep("Extracting multi-page document text & financial tables...");
      await new Promise(r => setTimeout(r, 400));
      setLoadingStep("Cross-referencing lender fee schedules & tax regulations...");
      const result = await uploadBill(uploadedFile, language);
      setAnalysis(result);
      prefillComplaintFromAnalysis(result);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to analyze document. Ensure file is not password-protected.");
    } finally {
      setLoading(false);
    }
  };

  const handleSampleSelect = async (sampleId: string) => {
    setErrorMsg(null);
    setLoading(true);
    setAnalysis(null);
    try {
      setLoadingStep("Loading official verified test case...");
      const result = await fetchSampleBill(sampleId, language);
      setAnalysis(result);
      prefillComplaintFromAnalysis(result);
    } catch {
      setErrorMsg("Failed to load sample document.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    if (!analysis) return;
    setDownloadingPdf(true);
    try {
      await downloadReportPdf(analysis);
    } catch (err: any) {
      alert("Failed to download PDF report: " + err.message);
    } finally {
      setDownloadingPdf(false);
    }
  };

  const handlePrepareComplaint = async (e: React.FormEvent) => {
    e.preventDefault();
    setComplaintError(null);
    setPreparingComplaint(true);
    try {
      const fd = new FormData();
      fd.append('full_name', cFullName.trim());
      fd.append('email', cEmail.trim());
      fd.append('phone', cPhone.trim());
      fd.append('company_or_bank', cCompany.trim());
      fd.append('dealer_or_merchant', cDealer.trim());
      fd.append('product_name', cProduct.trim());
      fd.append('purchase_date', cPurchaseDate);
      fd.append('bill_or_invoice_number', cInvoiceNo.trim());
      fd.append('transaction_amount', String(cTxAmount || 0));
      fd.append('extra_charge_name', cExtraChargeName.trim());
      fd.append('extra_charge_amount', String(cExtraChargeAmt || 0));
      fd.append('issue_description', cIssueDesc.trim());
      fd.append('was_informed', String(cInformed));
      fd.append('did_agree', String(cAgreed));
      fd.append('preferred_resolution', cResolution);
      if (cInvoiceFile) fd.append('invoice_file', cInvoiceFile);
      if (cReceiptFile) fd.append('receipt_file', cReceiptFile);
      if (cAgreementFile) fd.append('agreement_file', cAgreementFile);

      const res = await prepareComplaintV2(fd);
      setPreparedComplaint(res);
      setEditableDraft(res.complaint_draft);
      setEditingDraft(false);
    } catch (err: any) {
      setComplaintError(err.message || 'Failed to prepare complaint draft.');
    } finally {
      setPreparingComplaint(false);
    }
  };

  const handleCopyComplaint = async () => {
    if (!editableDraft) return;
    await navigator.clipboard.writeText(editableDraft);
    setCopiedDraft(true);
    setTimeout(() => setCopiedDraft(false), 2000);
  };

  const handleDownloadComplaintPdf = async () => {
    if (!editableDraft) return;
    setExportingComplaintPdf(true);
    try {
      await exportComplaintPdfV2(editableDraft, cCompany || 'Financial Institution');
    } catch (err: any) {
      alert('Failed to download complaint PDF: ' + err.message);
    } finally {
      setExportingComplaintPdf(false);
    }
  };

  const renderStatusBadge = (status: string) => {
    switch (status) {
      case 'Verified':
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-[#16A34A] border border-emerald-200">
            <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> {t.status_verified}
          </span>
        );
      case 'Needs attention':
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-[#D97706] border border-amber-200">
            <AlertTriangle className="w-3.5 h-3.5 mr-1" /> {t.status_attention}
          </span>
        );
      case 'Potentially unauthorized':
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <XCircle className="w-3.5 h-3.5 mr-1" /> {t.status_unauthorized}
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#F5F7FA] text-[#64748B] border border-[#E2E8F0]">
            <HelpCircle className="w-3.5 h-3.5 mr-1" /> {t.status_cannot_verify}
          </span>
        );
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-4">
      <div className="space-y-2 border-b border-[#E2E8F0] pb-5">
        <div className="inline-flex items-center space-x-2 text-[#16A34A] text-xs font-semibold bg-emerald-50 px-3 py-1 rounded-full border border-emerald-200">
          <FileSearch className="w-4 h-4" />
          <span>AI Document Reading & Discrepancy Auditing</span>
        </div>
        <h1 className="text-3xl font-extrabold text-[#172033]">{t.bill_title}</h1>
        <p className="text-[#64748B] text-sm sm:text-base max-w-3xl">{t.bill_subtitle}</p>
      </div>

      {/* Upload Zone */}
      <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 sm:p-8 shadow-sm space-y-6">
        <div
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          className={`border-2 border-dashed rounded-2xl p-8 sm:p-12 text-center transition-all cursor-pointer ${
            dragActive
              ? 'border-[#2563EB] bg-blue-50'
              : 'border-[#E2E8F0] hover:border-[#2563EB] bg-[#F5F7FA]'
          }`}
          onClick={() => document.getElementById('bill-file-input')?.click()}
        >
          <input id="bill-file-input" type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={handleFileChange} className="hidden" />
          <div className="max-w-md mx-auto space-y-4">
            <div className="w-16 h-16 mx-auto rounded-2xl bg-blue-50 border border-blue-200 flex items-center justify-center text-[#2563EB]">
              <UploadCloud className="w-8 h-8" />
            </div>
            <div>
              <p className="text-base font-bold text-[#172033]">{t.upload_drag_drop}</p>
              <p className="text-xs text-[#64748B] mt-1">{t.upload_supports}</p>
            </div>
            <div className="inline-flex items-center px-4 py-2 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white font-semibold text-xs shadow-sm">
              <span>{t.btn_upload_analyze}</span>
            </div>
          </div>
        </div>

        {/* Sample Test Cases */}
        <div className="border-t border-[#E2E8F0] pt-5 space-y-3">
          <span className="text-xs font-semibold text-[#64748B] uppercase tracking-wider block">{t.quick_sample_bills}</span>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <button onClick={() => handleSampleSelect('sample_bajaj')} className="text-left p-3.5 rounded-xl bg-[#F5F7FA] hover:bg-blue-50 border border-[#E2E8F0] transition-all space-y-1">
              <div className="text-xs font-bold text-[#172033]">1. Bajaj Finserv Consumer Loan</div>
              <p className="text-[11px] text-[#64748B]">iPhone 15 Pro • Flags unsolicited ₹2,499 bundled device insurance.</p>
            </button>
            <button onClick={() => handleSampleSelect('sample_hdfc')} className="text-left p-3.5 rounded-xl bg-[#F5F7FA] hover:bg-blue-50 border border-[#E2E8F0] transition-all space-y-1">
              <div className="text-xs font-bold text-[#172033]">2. HDFC Bank No-Cost EasyEMI</div>
              <p className="text-[11px] text-[#64748B]">Sony 4K TV • Unveils ₹421 GST on interest & ₹199 convenience fee.</p>
            </button>
            <button onClick={() => handleSampleSelect('sample_home_credit')} className="text-left p-3.5 rounded-xl bg-[#F5F7FA] hover:bg-blue-50 border border-[#E2E8F0] transition-all space-y-1">
              <div className="text-xs font-bold text-[#172033]">3. Home Credit Retail POS Bill</div>
              <p className="text-[11px] text-[#64748B]">Samsung Refrigerator • Exposes 12% Flat interest = ~22.5% true APR.</p>
            </button>
          </div>
        </div>

        {errorMsg && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {loading && (
          <div className="p-6 rounded-xl bg-blue-50 border border-blue-200 text-center space-y-2">
            <RefreshCw className="w-8 h-8 mx-auto text-[#2563EB] animate-spin" />
            <p className="text-sm font-semibold text-[#172033]">{loadingStep || "Reading document pages..."}</p>
          </div>
        )}
      </div>

      {/* Analysis Display */}
      {analysis && (
        <div className="space-y-6">
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-4 sm:p-6 shadow-sm flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="flex items-center space-x-2">
                <span className="text-xs text-[#64748B] uppercase font-semibold">Document:</span>
                <span className="text-sm font-bold text-[#172033] font-mono">{analysis.filename}</span>
              </div>
              <div className="flex items-center space-x-2 mt-1">
                <span className="text-xs text-[#64748B]">Overall Audit Classification:</span>
                {renderStatusBadge(analysis.fraud_risk_check.overall_status)}
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <button
                onClick={handleDownloadPdf}
                disabled={downloadingPdf}
                className="px-4 py-2.5 rounded-xl bg-[#16A34A] hover:bg-emerald-700 text-white font-semibold text-xs flex items-center space-x-2 shadow-sm"
              >
                <Download className="w-4 h-4" />
                <span>{downloadingPdf ? "Generating PDF..." : t.btn_download_pdf}</span>
              </button>

              <div className="flex rounded-xl bg-[#F5F7FA] p-1 border border-[#E2E8F0]">
                <button onClick={() => setActiveSubTab('report')} className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${activeSubTab === 'report' ? 'bg-[#2563EB] text-white' : 'text-[#64748B]'}`}>Full Audit</button>
                <button onClick={() => setActiveSubTab('raw_details')} className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${activeSubTab === 'raw_details' ? 'bg-[#2563EB] text-white' : 'text-[#64748B]'}`}>{t.btn_view_extracted}</button>
                <button onClick={() => setActiveSubTab('sources')} className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${activeSubTab === 'sources' ? 'bg-[#2563EB] text-white' : 'text-[#64748B]'}`}>{t.btn_view_sources}</button>
              </div>
            </div>
          </div>

          {analysis.page_warning && (
            <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-[#D97706] text-xs flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{analysis.page_warning}</span>
            </div>
          )}

          {activeSubTab === 'report' && (
            <div className="space-y-6">
              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <h2 className="text-lg font-bold text-[#2563EB] border-b border-[#E2E8F0] pb-3">{t.sec_a_title}</h2>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">Product Description</span><span className="text-sm font-bold text-[#172033] truncate block">{analysis.actual_summary.product_name}</span></div>
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">Detected Lender</span><span className="text-sm font-bold text-[#2563EB]">{analysis.actual_summary.detected_lender}</span></div>
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">Product Cash Price</span><span className="text-sm font-bold text-[#172033]">₹{analysis.actual_summary.product_price.toLocaleString('en-IN')}</span></div>
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">Down Payment</span><span className="text-sm font-bold text-[#172033]">₹{analysis.actual_summary.down_payment.toLocaleString('en-IN')}</span></div>
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">Financed Amount</span><span className="text-sm font-bold text-[#172033]">₹{analysis.actual_summary.financed_amount.toLocaleString('en-IN')}</span></div>
                  <div className="bg-emerald-50 p-3.5 rounded-xl border border-emerald-200"><span className="text-[11px] text-[#16A34A] uppercase font-semibold block">Monthly EMI</span><span className="text-sm font-bold text-[#16A34A]">₹{analysis.actual_summary.monthly_emi.toLocaleString('en-IN')}</span></div>
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">EMI Duration</span><span className="text-sm font-bold text-[#172033]">{analysis.actual_summary.duration_months} Months</span></div>
                  <div className="bg-[#F5F7FA] p-3.5 rounded-xl border border-[#E2E8F0]"><span className="text-[11px] text-[#64748B] uppercase font-semibold block">Total Amount Payable</span><span className="text-sm font-bold text-[#172033]">₹{analysis.actual_summary.total_amount_payable.toLocaleString('en-IN')}</span></div>
                </div>
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <h2 className="text-lg font-bold text-[#2563EB] border-b border-[#E2E8F0] pb-3">{t.sec_b_title}</h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-[#F5F7FA] text-[#64748B] uppercase font-semibold border-b border-[#E2E8F0]">
                      <tr>
                        <th className="py-2.5 px-3">Charge Name & Category</th>
                        <th className="py-2.5 px-3">Amount</th>
                        <th className="py-2.5 px-3">Collector & Disclosure</th>
                        <th className="py-2.5 px-3">Why Added / Clarification Reason</th>
                        <th className="py-2.5 px-3">Policy Match & Reference</th>
                        <th className="py-2.5 px-3 text-right">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#E2E8F0] text-[#172033]">
                      {analysis.charge_analysis.map((ch, idx) => (
                        <tr key={idx} className="hover:bg-[#F5F7FA]">
                          <td className="py-3 px-3">
                            <div className="font-semibold text-[#172033]">{ch.charge_name}</div>
                            {ch.charge_category && (
                              <span className="inline-block mt-1 px-2 py-0.5 rounded bg-blue-50 text-[#2563EB] text-[10px] font-semibold border border-blue-100">
                                {ch.charge_category}
                              </span>
                            )}
                          </td>
                          <td className="py-3 px-3 font-mono font-bold">₹{ch.amount.toLocaleString('en-IN')}</td>
                          <td className="py-3 px-3 text-[#64748B]">
                            <div>{ch.collector || 'Lender / Dealer'}</div>
                            <div className="text-[11px]">
                              Disclosed: <strong>{ch.was_disclosed === true ? 'Yes' : ch.was_disclosed === false ? 'No / Unclear' : 'Check KFS'}</strong>
                            </div>
                          </td>
                          <td className="py-3 px-3 max-w-xs text-[#64748B]">{ch.why_added}</td>
                          <td className="py-3 px-3 max-w-xs text-[#64748B] text-[11px]">{ch.policy_ref}</td>
                          <td className="py-3 px-3 text-right">{renderStatusBadge(ch.status)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <h2 className="text-lg font-bold text-[#D97706] flex items-center space-x-2 border-b border-[#E2E8F0] pb-3">
                  <AlertTriangle className="w-5 h-5" />
                  <span>{t.sec_c_title}</span>
                </h2>
                {analysis.extra_charges.length > 0 ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {analysis.extra_charges.map((ec, idx) => (
                      <div key={idx} className="p-4 rounded-xl bg-amber-50 border border-amber-200 space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="font-bold text-[#D97706] text-sm">{ec.title}</span>
                          <span className="font-mono font-bold text-[#D97706] text-sm">₹{ec.amount.toLocaleString('en-IN')}</span>
                        </div>
                        <p className="text-xs text-[#172033]">{ec.explanation}</p>
                        <div className="text-[11px] text-[#64748B] font-mono bg-white p-2 rounded border border-[#E2E8F0]">Evidence: {ec.evidence}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-[#16A34A] bg-emerald-50 border border-emerald-200 p-3 rounded-xl">
                    No hidden fees or duplicate charges detected.
                  </p>
                )}
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <div className="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
                  <h2 className="text-lg font-bold text-[#2563EB] flex items-center space-x-2">
                    <ShieldAlert className="w-5 h-5" />
                    <span>{t.sec_d_title}</span>
                  </h2>
                  {renderStatusBadge(analysis.fraud_risk_check.overall_status)}
                </div>
                <div className="space-y-3">
                  {analysis.fraud_risk_check.findings.map((f, idx) => (
                    <div key={idx} className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1">
                      <div className="flex items-center space-x-2">
                        <span className="text-xs font-bold text-[#172033]">{f.category}</span>
                        {renderStatusBadge(f.status)}
                      </div>
                      <p className="text-xs text-[#172033]">{f.detail}</p>
                      <p className="text-[11px] text-[#64748B]">Rule / Benchmark: {f.evidence}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-5">
                <div className="flex items-center space-x-2.5 border-b border-[#E2E8F0] pb-4">
                  <div className="w-9 h-9 rounded-lg bg-blue-50 border border-blue-200 flex items-center justify-center text-[#2563EB]">
                    <Sparkles className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-[#172033]">{t.sec_e_title}</h2>
                    <p className="text-xs text-[#64748B]">Clear language report, lender questions, and regulatory escalation routes</p>
                  </div>
                </div>

                <div className="space-y-4 text-xs sm:text-sm text-[#172033]">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                      <span className="text-[11px] font-bold text-[#64748B] uppercase block mb-1">What you were expected to pay</span>
                      <span className="text-base font-bold text-[#172033]">{analysis.ai_final_explanation.expected_to_pay}</span>
                    </div>
                    <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                      <span className="text-[11px] font-bold text-[#64748B] uppercase block mb-1">What you actually paid / committed</span>
                      <span className="text-base font-bold text-[#D97706]">{analysis.ai_final_explanation.actually_paid}</span>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1">
                    <span className="text-[11px] font-bold text-[#64748B] uppercase block">Which charges need clarification</span>
                    <ul className="list-disc list-inside space-y-1">
                      {analysis.ai_final_explanation.charges_needing_clarification.map((c, i) => <li key={i}>{c}</li>)}
                    </ul>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                    <span className="text-[11px] font-bold text-[#64748B] uppercase block">What you should ask the company</span>
                    {analysis.ai_final_explanation.what_to_ask_company.map((q, i) => (
                      <div key={i} className="flex items-start space-x-2">
                        <CheckCircle2 className="w-3.5 h-3.5 text-[#2563EB] shrink-0 mt-0.5" />
                        <span>{q}</span>
                      </div>
                    ))}
                  </div>

                  <div className="p-4 rounded-xl bg-blue-50 border border-blue-200 space-y-1.5">
                    <span className="text-xs font-bold text-[#2563EB] uppercase flex items-center">
                      <ExternalLink className="w-4 h-4 mr-1.5" /> Official Regulatory Escalation Channel
                    </span>
                    <p className="text-xs font-semibold text-[#172033]">{analysis.ai_final_explanation.official_complaint_channel.authority}</p>
                    <p className="text-xs text-[#172033]">
                      Online Portal: <a href={analysis.ai_final_explanation.official_complaint_channel.portal} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline font-mono">{analysis.ai_final_explanation.official_complaint_channel.portal}</a> | Helpline: <strong>{analysis.ai_final_explanation.official_complaint_channel.toll_free}</strong>
                    </p>
                    <p className="text-[11px] text-[#64748B]">{analysis.ai_final_explanation.official_complaint_channel.advice}</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeSubTab === 'raw_details' && (
            <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
              <h3 className="text-base font-bold text-[#172033]">Extracted Document Data</h3>
              <pre className="bg-[#F5F7FA] p-4 rounded-xl text-xs text-[#172033] overflow-x-auto font-mono border border-[#E2E8F0]">
                {JSON.stringify(analysis.actual_summary, null, 2)}
              </pre>
              {analysis.extracted_text_preview && (
                <div className="space-y-2 pt-2">
                  <h4 className="text-xs font-bold text-[#64748B] uppercase">Raw Extracted Text (OCR / PDF)</h4>
                  <pre className="bg-[#F5F7FA] p-4 rounded-xl text-xs text-[#172033] whitespace-pre-wrap overflow-x-auto font-mono border border-[#E2E8F0] max-h-96 overflow-y-auto">
                    {analysis.extracted_text_preview}
                  </pre>
                </div>
              )}
            </div>
          )}

          {activeSubTab === 'sources' && (
            <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
              <h3 className="text-base font-bold text-[#172033]">Official Sources & Verification Trail</h3>
              <div className="space-y-3">
                {analysis.sources.map((src, i) => (
                  <div key={i} className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] flex items-center justify-between">
                    <div>
                      <h4 className="text-xs font-bold text-[#172033]">{src.title}</h4>
                      <p className="text-[11px] text-[#64748B]">{src.org}</p>
                    </div>
                    <a href={src.url} target="_blank" rel="noreferrer" className="text-xs text-[#2563EB] hover:underline flex items-center">
                      <span>View Official Source</span>
                      <ExternalLink className="w-3.5 h-3.5 ml-1" />
                    </a>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ================================================================ */}
          {/* EXTRA CHARGE COMPLAINT DECISION & PREPARATION FEATURE */}
          {/* ================================================================ */}
          <section className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
              <div className="space-y-1">
                <span className="text-xs font-bold text-[#D97706] uppercase tracking-wider flex items-center space-x-1.5">
                  <MessageSquareWarning className="w-4 h-4" />
                  <span>Customer Grievance Preparation</span>
                </span>
                <h2 className="text-xl font-bold text-[#172033]">
                  Did you find an extra charge that you want to complain about?
                </h2>
                <p className="text-xs text-[#64748B]">
                  Validity of any extra fee depends on your signed Key Fact Statement (KFS), disclosure, and RBI rules. We help you prepare a factual grievance draft.
                </p>
              </div>
              <div className="flex flex-wrap gap-2.5 shrink-0">
                <button
                  type="button"
                  onClick={() => setWantsComplaint(true)}
                  className={`px-4 py-2.5 rounded-xl text-xs font-bold border transition-all ${
                    wantsComplaint === true
                      ? 'bg-[#2563EB] border-[#2563EB] text-white'
                      : 'bg-[#F5F7FA] border-[#E2E8F0] text-[#172033] hover:bg-blue-50'
                  }`}
                >
                  YES – I want to prepare a complaint
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setWantsComplaint(false);
                    setPreparedComplaint(null);
                  }}
                  className={`px-4 py-2.5 rounded-xl text-xs font-bold border transition-all ${
                    wantsComplaint === false
                      ? 'bg-[#172033] border-[#172033] text-white'
                      : 'bg-[#F5F7FA] border-[#E2E8F0] text-[#172033] hover:bg-slate-200'
                  }`}
                >
                  NO – I do not want to complain
                </button>
              </div>
            </div>

            {wantsComplaint === false && (
              <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs text-[#64748B]">
                Complaint section closed. Your bill analysis results remain visible above, and no personal complaint data was collected.
              </div>
            )}

            {wantsComplaint === true && (
              <div className="space-y-6">
                <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-[#16A34A] flex items-center space-x-2">
                  <ShieldCheck className="w-4 h-4 shrink-0" />
                  <span>
                    <strong>Privacy Notice:</strong> Never enter full card numbers, CVV, OTP, PIN, or banking passwords. Uploaded evidence is validated and protected.
                  </span>
                </div>

                <form onSubmit={handlePrepareComplaint} className="space-y-5">
                  {/* Customer Info */}
                  <div className="space-y-3">
                    <h3 className="text-xs font-bold text-[#2563EB] uppercase tracking-wider">1. Customer Information</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Full Name *</label>
                        <input value={cFullName} onChange={(e) => setCFullName(e.target.value)} required placeholder="Your full legal name" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Email Address *</label>
                        <input type="email" value={cEmail} onChange={(e) => setCEmail(e.target.value)} required placeholder="name@example.com" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Contact Number (Optional)</label>
                        <input value={cPhone} onChange={(e) => setCPhone(e.target.value)} placeholder="10-digit mobile (optional)" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                    </div>
                  </div>

                  {/* Transaction Info */}
                  <div className="space-y-3 border-t border-[#E2E8F0] pt-4">
                    <h3 className="text-xs font-bold text-[#2563EB] uppercase tracking-wider">2. Transaction Information</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Finance Company / Bank *</label>
                        <input value={cCompany} onChange={(e) => setCCompany(e.target.value)} required placeholder="e.g. Bajaj Finance / HDFC Bank" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Dealer / Merchant Name</label>
                        <input value={cDealer} onChange={(e) => setCDealer(e.target.value)} placeholder="Store or merchant name" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Product Name *</label>
                        <input value={cProduct} onChange={(e) => setCProduct(e.target.value)} required placeholder="Purchased product" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Purchase Date</label>
                        <input type="date" value={cPurchaseDate} onChange={(e) => setCPurchaseDate(e.target.value)} className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Bill / Invoice Number</label>
                        <input value={cInvoiceNo} onChange={(e) => setCInvoiceNo(e.target.value)} placeholder="Invoice or loan reference" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Transaction Amount (₹)</label>
                        <input type="number" min={0} value={cTxAmount || ''} onChange={(e) => setCTxAmount(parseFloat(e.target.value) || 0)} className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                    </div>
                  </div>

                  {/* Complaint Info */}
                  <div className="space-y-3 border-t border-[#E2E8F0] pt-4">
                    <h3 className="text-xs font-bold text-[#2563EB] uppercase tracking-wider">3. Extra Charge Complaint Details</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Extra Charge Name *</label>
                        <input value={cExtraChargeName} onChange={(e) => setCExtraChargeName(e.target.value)} required placeholder="e.g. Bundled Insurance / File Charge" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Extra Charge Amount (₹) *</label>
                        <input type="number" min={0} required value={cExtraChargeAmt || ''} onChange={(e) => setCExtraChargeAmt(parseFloat(e.target.value) || 0)} className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                      </div>
                      <div>
                        <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Preferred Resolution</label>
                        <select value={cResolution} onChange={(e) => setCResolution(e.target.value as any)} className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]">
                          <option value="refund_request">Refund Request</option>
                          <option value="clarification">Written Clarification & Breakdown</option>
                          <option value="correction">Loan / Bill Correction</option>
                        </select>
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-6 text-xs text-[#172033]">
                      <label className="flex items-center space-x-2 cursor-pointer">
                        <input type="checkbox" checked={cInformed} onChange={(e) => setCInformed(e.target.checked)} />
                        <span>I was informed about this charge before purchase</span>
                      </label>
                      <label className="flex items-center space-x-2 cursor-pointer">
                        <input type="checkbox" checked={cAgreed} onChange={(e) => setCAgreed(e.target.checked)} />
                        <span>I explicitly agreed to this charge</span>
                      </label>
                    </div>

                    <div>
                      <label className="text-[11px] font-semibold text-[#64748B] block mb-1">Description of the Issue *</label>
                      <textarea rows={3} required value={cIssueDesc} onChange={(e) => setCIssueDesc(e.target.value)} placeholder="Describe what was billed versus what you were told or signed in your KFS..." className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3 py-2 text-xs text-[#172033]" />
                    </div>
                  </div>

                  {/* Supporting Evidence */}
                  <div className="space-y-3 border-t border-[#E2E8F0] pt-4">
                    <h3 className="text-xs font-bold text-[#2563EB] uppercase tracking-wider">4. Supporting Evidence (Optional)</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                      <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                        <label className="font-semibold text-[#172033] block mb-1">Invoice / Bill</label>
                        <input type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setCInvoiceFile(e.target.files?.[0] || null)} className="text-[11px] text-[#64748B] w-full" />
                      </div>
                      <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                        <label className="font-semibold text-[#172033] block mb-1">Payment Receipt</label>
                        <input type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setCReceiptFile(e.target.files?.[0] || null)} className="text-[11px] text-[#64748B] w-full" />
                      </div>
                      <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                        <label className="font-semibold text-[#172033] block mb-1">Loan Agreement / KFS</label>
                        <input type="file" accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setCAgreementFile(e.target.files?.[0] || null)} className="text-[11px] text-[#64748B] w-full" />
                      </div>
                    </div>
                  </div>

                  {complaintError && (
                    <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs">{complaintError}</div>
                  )}

                  <button
                    type="submit"
                    disabled={preparingComplaint}
                    className="px-6 py-3 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white font-bold text-xs shadow-sm"
                  >
                    {preparingComplaint ? 'Generating Complaint Draft...' : 'Generate Formal Complaint Draft'}
                  </button>
                </form>

                {preparedComplaint && (
                  <div className="border-t border-[#E2E8F0] pt-5 space-y-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <h3 className="text-base font-bold text-[#172033]">Prepared Complaint Draft (#{preparedComplaint.complaint_id})</h3>
                        <p className="text-[11px] text-[#64748B]">Review or edit below before copying or downloading as PDF.</p>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        <button
                          type="button"
                          onClick={() => setEditingDraft(!editingDraft)}
                          className="px-3 py-1.5 rounded-lg bg-[#F5F7FA] border border-[#E2E8F0] text-xs font-semibold text-[#172033] flex items-center space-x-1"
                        >
                          {editingDraft ? <Eye className="w-3.5 h-3.5" /> : <Edit3 className="w-3.5 h-3.5" />}
                          <span>{editingDraft ? 'Preview' : 'Edit'}</span>
                        </button>
                        <button
                          type="button"
                          onClick={handleCopyComplaint}
                          className="px-3 py-1.5 rounded-lg bg-[#F5F7FA] border border-[#E2E8F0] text-xs font-semibold text-[#172033] flex items-center space-x-1"
                        >
                          {copiedDraft ? <Check className="w-3.5 h-3.5 text-[#16A34A]" /> : <Copy className="w-3.5 h-3.5" />}
                          <span>{copiedDraft ? 'Copied' : 'Copy'}</span>
                        </button>
                        <button
                          type="button"
                          onClick={handleDownloadComplaintPdf}
                          disabled={exportingComplaintPdf}
                          className="px-3.5 py-1.5 rounded-lg bg-[#16A34A] hover:bg-emerald-700 text-xs font-bold text-white flex items-center space-x-1"
                        >
                          <Download className="w-3.5 h-3.5" />
                          <span>{exportingComplaintPdf ? 'Exporting...' : 'Download PDF'}</span>
                        </button>
                      </div>
                    </div>

                    {editingDraft ? (
                      <textarea
                        rows={14}
                        value={editableDraft}
                        onChange={(e) => setEditableDraft(e.target.value)}
                        className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl p-4 font-mono text-xs text-[#172033]"
                      />
                    ) : (
                      <pre className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl p-4 text-xs text-[#172033] whitespace-pre-wrap font-sans leading-relaxed">
                        {editableDraft}
                      </pre>
                    )}

                    <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-xs space-y-1.5 text-[#172033]">
                      <div className="font-bold text-[#D97706]">Official Grievance Submission Guidance</div>
                      <div><strong>Step 1:</strong> {preparedComplaint.grievance_channel.company_channel}</div>
                      <div><strong>Step 2 (after 30 days):</strong> {preparedComplaint.grievance_channel.rbi_ombudsman}</div>
                      <div><strong>Consumer Helpline:</strong> {preparedComplaint.grievance_channel.consumer_helpline}</div>
                      <div className="text-[11px] text-[#64748B] pt-1">{preparedComplaint.grievance_channel.important_note}</div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
};
