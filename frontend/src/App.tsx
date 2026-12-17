import { useState } from 'react';
import { Navbar } from './components/Navbar';
import type { AppTab } from './components/Navbar';
import { HomeView } from './components/HomeView';
import { FinanceCompanyAnalysisView } from './components/FinanceCompanyAnalysisView';
import { CompareOptionsView } from './components/CompareOptionsView';
import { ReadBillView } from './components/ReadBillView';
import { PoliciesView } from './components/PoliciesView';
import { FinancialReportsView } from './components/FinancialReportsView';
import { AdminDashboardView } from './components/AdminDashboardView';
import type { PurchaseWorkflowState } from './api';
import type { LanguageCode } from './translations';
import { TRANSLATION_MAP } from './translations';
import { Shield, ExternalLink } from 'lucide-react';

export function App() {
  const [currentTab, setCurrentTab] = useState<AppTab>('home');
  const [language, setLanguage] = useState<LanguageCode>('en');

  const [workflow, setWorkflow] = useState<PurchaseWorkflowState>({
    productName: 'Apple iPhone 16',
    productModel: '',
    categorySlug: 'mobile_phones',
    productPrice: 65000,
    downPayment: 0,
    financeCompanyId: null,
    schemeId: null,
    tenureMonths: 6,
    hasCreditCard: null,
    cards: [],
    merchantName: '',
    additionalCharges: [],
    financeAnalysis: null,
    cardAnalysis: null,
    comparison: null,
    purchaseInvoice: null,
    transparencyReport: null,
    analysisId: null,
  });

  const t = TRANSLATION_MAP[language] || TRANSLATION_MAP['en'];

  return (
    <div className="min-h-screen bg-white text-[#172033] flex flex-col font-sans selection:bg-[#2563EB] selection:text-white">
      <Navbar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        language={language}
        setLanguage={setLanguage}
        t={t}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-8">
        {currentTab === 'home' && (
          <HomeView onSelectTab={setCurrentTab} t={t} />
        )}

        {currentTab === 'finance_analysis' && (
          <FinanceCompanyAnalysisView
            workflow={workflow}
            setWorkflow={setWorkflow}
            onNavigate={setCurrentTab}
          />
        )}

        {currentTab === 'compare' && (
          <CompareOptionsView
            workflow={workflow}
            setWorkflow={setWorkflow}
            onNavigate={setCurrentTab}
          />
        )}

        {currentTab === 'read_bill' && (
          <ReadBillView t={t} language={language} />
        )}

        {currentTab === 'policies' && (
          <PoliciesView t={t} language={language} />
        )}

        {currentTab === 'reports' && (
          <FinancialReportsView workflow={workflow} />
        )}

        {currentTab === 'admin' && (
          <AdminDashboardView />
        )}
      </main>

      <footer className="border-t border-[#E2E8F0] bg-[#F5F7FA] mt-16 py-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="space-y-1 text-center md:text-left">
              <div className="flex items-center justify-center md:justify-start space-x-2">
                <Shield className="w-5 h-5 text-[#2563EB]" />
                <span className="text-xl font-black text-[#172033]">{t.brand}</span>
              </div>
              <p className="text-xs text-[#64748B]">
                {t.tagline} • Know the full cost before you sign the EMI.
              </p>
            </div>

            <div className="flex flex-wrap items-center justify-center gap-4 text-xs text-[#64748B]">
              <button onClick={() => setCurrentTab('finance_analysis')} className="hover:text-[#2563EB] transition-colors font-medium">
                {t.nav_finance_analysis}
              </button>
              <button onClick={() => setCurrentTab('compare')} className="hover:text-[#2563EB] transition-colors font-medium">
                {t.nav_compare_options}
              </button>
              <button onClick={() => setCurrentTab('reports')} className="hover:text-[#2563EB] transition-colors font-medium">
                {t.nav_reports}
              </button>
              <a
                href="https://cms.rbi.org.in"
                target="_blank"
                rel="noreferrer"
                className="text-[#2563EB] hover:underline flex items-center font-medium"
              >
                <span>RBI CMS Portal</span>
                <ExternalLink className="w-3 h-3 ml-1" />
              </a>
            </div>
          </div>

          <div className="border-t border-[#E2E8F0] pt-5 text-center text-xs text-[#64748B] space-y-1.5">
            <p className="font-semibold text-[#172033]">
              One Product. Multiple Financing Options. Complete Financial Transparency.
            </p>
            <p className="max-w-3xl mx-auto leading-relaxed">
              ClearEMI never asks for or stores full credit card numbers, CVV, PIN, or OTP. Calculations use currency-safe Decimal arithmetic aligned with RBI KFS (RBI/2023-24/130) and GST Act 2017 norms.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
