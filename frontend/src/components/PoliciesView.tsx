import { useState, useEffect } from 'react';
import { BookOpen, Building2, Scale, Search, ExternalLink, CheckCircle2, AlertTriangle, Phone, Mail, Globe, ChevronRight } from 'lucide-react';
import type { Translations, LanguageCode } from '../translations';
import { fetchCompanies, fetchRbiRules } from '../api';
import type { CompanyPolicy, RBIRule } from '../api';

interface PoliciesViewProps {
  t: Translations;
  language: LanguageCode;
}

export const PoliciesView = ({ t }: PoliciesViewProps) => {
  const [activeTab, setActiveTab] = useState<'companies' | 'rbi'>('companies');
  const [companies, setCompanies] = useState<CompanyPolicy[]>([]);
  const [rbiRules, setRbiRules] = useState<RBIRule[]>([]);
  const [companySearch, setCompanySearch] = useState('');
  const [rbiSearch, setRbiSearch] = useState('');
  const [selectedTopic, setSelectedTopic] = useState<string>('all');
  const [selectedCompany, setSelectedCompany] = useState<CompanyPolicy | null>(null);

  useEffect(() => {
    Promise.all([
      fetchCompanies(companySearch),
      fetchRbiRules(selectedTopic === 'all' ? undefined : selectedTopic, rbiSearch)
    ]).then(([compData, ruleData]) => {
      setCompanies(compData);
      if (compData.length > 0 && !selectedCompany) {
        setSelectedCompany(compData[0]);
      }
      setRbiRules(ruleData);
    }).catch((err) => {
      console.error("Failed to load policies or rules:", err);
    });
  }, [companySearch, selectedTopic, rbiSearch]);

  const RBI_TOPICS = [
    { id: 'all', label: 'All Topics' },
    { id: 'Key Fact Statement (KFS)', label: 'Key Fact Statement (KFS)' },
    { id: 'Annual Percentage Rate (APR)', label: 'Annual Percentage Rate (APR)' },
    { id: 'Loan transparency', label: 'Loan Transparency' },
    { id: 'Digital lending', label: 'Digital Lending' },
    { id: 'Penal charges', label: 'Penal Charges (No Penal Interest)' },
    { id: 'Loan repayment', label: 'Recovery Practices & Hours' },
    { id: 'Prepayment and foreclosure', label: 'Prepayment & Foreclosure' },
    { id: 'Customer grievance redressal', label: 'RBI Integrated Ombudsman' },
    { id: 'Customer data privacy', label: 'Data Privacy & Mobile Permissions' },
    { id: 'Floating interest rate and EMI changes', label: 'Floating Rate & EMI Resets' }
  ];

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-4">
      <div className="space-y-2 border-b border-[#E2E8F0] pb-5">
        <div className="inline-flex items-center space-x-2 text-[#2563EB] text-xs font-semibold bg-blue-50 px-3 py-1 rounded-full border border-blue-200">
          <BookOpen className="w-4 h-4" />
          <span>Verified Lender Policies & Authoritative RBI Directives</span>
        </div>
        <h1 className="text-3xl font-extrabold text-[#172033]">{t.nav_policies_rbi}</h1>
        <p className="text-[#64748B] text-sm sm:text-base max-w-3xl">
          Direct citations from official lender master fee schedules and authoritative Reserve Bank of India notifications.
        </p>
      </div>

      <div className="flex border-b border-[#E2E8F0] space-x-8">
        <button
          onClick={() => setActiveTab('companies')}
          className={`pb-4 text-sm font-bold flex items-center space-x-2 transition-all border-b-2 ${
            activeTab === 'companies'
              ? 'border-[#2563EB] text-[#2563EB]'
              : 'border-transparent text-[#64748B] hover:text-[#172033]'
          }`}
        >
          <Building2 className="w-4 h-4" />
          <span>A. {t.tab_company_policies}</span>
          <span className="text-xs px-2 py-0.5 rounded-full bg-[#F5F7FA] text-[#172033] border border-[#E2E8F0]">
            {companies.length} Lenders
          </span>
        </button>

        <button
          onClick={() => setActiveTab('rbi')}
          className={`pb-4 text-sm font-bold flex items-center space-x-2 transition-all border-b-2 ${
            activeTab === 'rbi'
              ? 'border-[#2563EB] text-[#2563EB]'
              : 'border-transparent text-[#64748B] hover:text-[#172033]'
          }`}
        >
          <Scale className="w-4 h-4" />
          <span>B. {t.tab_rbi_rules}</span>
          <span className="text-xs px-2 py-0.5 rounded-full bg-[#F5F7FA] text-[#172033] border border-[#E2E8F0]">
            {rbiRules.length} Circulars
          </span>
        </button>
      </div>

      {activeTab === 'companies' && (
        <div className="space-y-6">
          <div className="relative max-w-md">
            <Search className="w-4 h-4 text-[#64748B] absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={companySearch}
              onChange={(e) => setCompanySearch(e.target.value)}
              placeholder={t.search_company_placeholder}
              className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl pl-10 pr-4 py-2.5 text-sm text-[#172033] placeholder-[#64748B] focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            <div className="lg:col-span-4 bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-sm space-y-2">
              <span className="text-[11px] font-bold text-[#64748B] uppercase tracking-wider px-2 block">
                Verified Indian Lenders
              </span>
              <div className="space-y-1.5 max-h-[600px] overflow-y-auto pr-1">
                {companies.map((c) => (
                  <button
                    key={c.id}
                    onClick={() => setSelectedCompany(c)}
                    className={`w-full text-left p-3 rounded-xl transition-all flex items-center justify-between ${
                      selectedCompany?.id === c.id
                        ? 'bg-blue-50 border border-[#2563EB] text-[#172033]'
                        : 'bg-[#F5F7FA] hover:bg-slate-100 border border-[#E2E8F0] text-[#172033]'
                    }`}
                  >
                    <div>
                      <div className="text-xs font-bold text-[#172033]">{c.company_name}</div>
                      <div className="text-[11px] text-[#64748B] truncate max-w-[200px]">{c.entity_type}</div>
                    </div>
                    <ChevronRight className="w-4 h-4 text-[#64748B]" />
                  </button>
                ))}
              </div>
            </div>

            <div className="lg:col-span-8 bg-white border border-[#E2E8F0] rounded-2xl p-6 sm:p-8 shadow-sm space-y-6">
              {selectedCompany ? (
                <>
                  <div className="flex flex-wrap items-start justify-between border-b border-[#E2E8F0] pb-5 gap-3">
                    <div>
                      <div className="flex items-center space-x-2">
                        <h2 className="text-2xl font-extrabold text-[#172033]">{selectedCompany.company_name}</h2>
                        <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 text-[#16A34A] border border-emerald-200">
                          <CheckCircle2 className="w-3 h-3 mr-1" /> {selectedCompany.verification_status}
                        </span>
                      </div>
                      <p className="text-xs text-[#64748B] mt-1">
                        Verified Lending Entity: <strong className="text-[#172033]">{selectedCompany.entity_type}</strong>
                      </p>
                    </div>

                    <a
                      href={selectedCompany.official_website}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 rounded-xl bg-[#F5F7FA] hover:bg-slate-200 text-[#2563EB] text-xs font-semibold border border-[#E2E8F0]"
                    >
                      <Globe className="w-3.5 h-3.5" />
                      <span>Official Website</span>
                      <ExternalLink className="w-3 h-3 ml-0.5" />
                    </a>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">Interest Rate Policy</span>
                      <p className="text-[#172033] font-semibold">{selectedCompany.interest_rate_range}</p>
                      <p className="text-[#64748B] text-[11px]">
                        Default Reducing Rate: {selectedCompany.default_reducing_rate}% p.a. | Default Flat Rate: {selectedCompany.default_flat_rate}% p.a.
                      </p>
                    </div>

                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">Processing Fee Policy</span>
                      <p className="text-[#172033]">{selectedCompany.processing_fee_policy}</p>
                      <p className="text-[#64748B] text-[11px]">
                        Standard Flat Fee: ₹{selectedCompany.processing_fee_flat} + 18% GST (Non-refundable).
                      </p>
                    </div>

                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">GST Treatment (18% Statutory)</span>
                      <p className="text-[#172033]">{selectedCompany.gst_treatment}</p>
                    </div>

                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">Down Payment Requirement</span>
                      <p className="text-[#172033]">{selectedCompany.down_payment_policy}</p>
                    </div>

                    <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 space-y-1.5">
                      <span className="font-bold text-[#D97706] uppercase block">No-Cost EMI Conditions & Subvention</span>
                      <p className="text-[#172033]">{selectedCompany.no_cost_emi_conditions}</p>
                    </div>

                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">Foreclosure & Prepayment Rules</span>
                      <p className="text-[#172033]">{selectedCompany.foreclosure_policy}</p>
                    </div>

                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">Penal Charges for Default</span>
                      <p className="text-[#172033]">{selectedCompany.late_payment_charges}</p>
                    </div>

                    <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                      <span className="font-bold text-[#2563EB] uppercase block">Refund & Cancellation Policy</span>
                      <p className="text-[#172033]">{selectedCompany.refund_cancellation_policy}</p>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-2">
                    <span className="text-xs font-bold text-[#172033] uppercase block">Important Terms & Conditions</span>
                    <ul className="space-y-1.5 text-xs text-[#64748B] list-disc list-inside">
                      {selectedCompany.key_terms.map((term, i) => <li key={i}>{term}</li>)}
                    </ul>
                  </div>

                  <div className="p-4 rounded-xl bg-blue-50 border border-blue-200 space-y-2">
                    <span className="text-xs font-bold text-[#2563EB] uppercase block">Customer Grievance Redressal Process</span>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-[#172033]">
                      <div className="flex items-center space-x-2">
                        <Phone className="w-3.5 h-3.5 text-[#2563EB] shrink-0" />
                        <span>Helpline: <strong>{selectedCompany.customer_care}</strong></span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Mail className="w-3.5 h-3.5 text-[#2563EB] shrink-0" />
                        <span>Email: <strong>{selectedCompany.grievance_officer_email}</strong></span>
                      </div>
                    </div>
                    <a href={selectedCompany.grievance_portal} target="_blank" rel="noreferrer" className="text-xs text-[#2563EB] hover:underline flex items-center">
                      <span>Official Grievance Redressal Portal</span>
                      <ExternalLink className="w-3 h-3 ml-1" />
                    </a>
                  </div>

                  <div className="flex flex-wrap items-center justify-between text-[11px] text-[#64748B] pt-2 border-t border-[#E2E8F0] gap-2">
                    <div>Source Document: <strong className="text-[#172033]">{selectedCompany.source_doc_name}</strong></div>
                    <div className="flex items-center space-x-3">
                      <span>Last Checked: {selectedCompany.last_checked_date}</span>
                      <a href={selectedCompany.source_url} target="_blank" rel="noreferrer" className="text-[#2563EB] hover:underline flex items-center">
                        <span>View Direct Schedule</span>
                        <ExternalLink className="w-3 h-3 ml-0.5" />
                      </a>
                    </div>
                  </div>
                </>
              ) : (
                <p className="text-sm text-[#64748B]">Select a company on the left to view verified policies.</p>
              )}
            </div>
          </div>
        </div>
      )}

      {activeTab === 'rbi' && (
        <div className="space-y-6">
          <div className="flex flex-wrap gap-2">
            {RBI_TOPICS.map((top) => (
              <button
                key={top.id}
                onClick={() => setSelectedTopic(top.id)}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
                  selectedTopic === top.id
                    ? 'bg-[#2563EB] text-white'
                    : 'bg-[#F5F7FA] hover:bg-slate-200 text-[#64748B] hover:text-[#172033] border border-[#E2E8F0]'
                }`}
              >
                {top.label}
              </button>
            ))}
          </div>

          <div className="relative max-w-md">
            <Search className="w-4 h-4 text-[#64748B] absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={rbiSearch}
              onChange={(e) => setRbiSearch(e.target.value)}
              placeholder={t.search_rbi_placeholder}
              className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl pl-10 pr-4 py-2.5 text-sm text-[#172033] placeholder-[#64748B] focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
            />
          </div>

          <div className="space-y-6">
            {rbiRules.map((rule) => (
              <div key={rule.id} className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-4">
                <div className="flex flex-wrap items-start justify-between border-b border-[#E2E8F0] pb-4 gap-2">
                  <div className="space-y-1">
                    <div className="flex items-center space-x-2">
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-blue-50 text-[#2563EB] border border-blue-200">
                        {rule.topic}
                      </span>
                      <span className="text-xs text-[#64748B] font-mono">{rule.circular_id}</span>
                    </div>
                    <h3 className="text-lg font-bold text-[#172033]">{rule.rule_title}</h3>
                  </div>

                  <a
                    href={rule.official_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl bg-blue-50 hover:bg-blue-100 text-[#2563EB] text-xs font-semibold border border-blue-200"
                  >
                    <span>Official RBI Circular</span>
                    <ExternalLink className="w-3.5 h-3.5 ml-1" />
                  </a>
                </div>

                <p className="text-sm text-[#172033] leading-relaxed">{rule.simple_explanation}</p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                  <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                    <span className="font-bold text-[#64748B] block mb-0.5">Applicable Institutions:</span>
                    <span className="text-[#172033]">{rule.applicable_institutions}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0]">
                    <span className="font-bold text-[#64748B] block mb-0.5">Applicable Loan Categories:</span>
                    <span className="text-[#172033]">{rule.applicable_loan_categories}</span>
                  </div>
                </div>

                <div className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] space-y-1.5">
                  <span className="text-xs font-bold text-[#172033] uppercase block">Important Conditions & Mandates:</span>
                  <ul className="space-y-1 text-xs text-[#64748B] list-disc list-inside">
                    {rule.important_conditions.map((cond, i) => <li key={i}>{cond}</li>)}
                  </ul>
                </div>

                <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-[#D97706] text-xs flex items-start space-x-2">
                  <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                  <div>
                    <strong className="block font-semibold mb-0.5">Applicability Check:</strong>
                    <span className="text-[#172033]">{rule.applicability_warning}</span>
                  </div>
                </div>

                <div className="text-[11px] text-[#64748B] flex items-center justify-between pt-1">
                  <span>Original Publication Date: <strong className="text-[#172033]">{rule.original_publication_date}</strong></span>
                  <span>Latest Amendment: <strong className="text-[#172033]">{rule.latest_amendment_date}</strong></span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
