import {
  UploadCloud, ShieldCheck, Scale, ArrowRight, CheckCircle2,
  FileSearch, Building2, GitCompare, ClipboardList
} from 'lucide-react';
import type { Translations } from '../translations';
import type { AppTab } from './Navbar';

interface HomeViewProps {
  onSelectTab: (tab: AppTab) => void;
  t: Translations;
}

export const HomeView = ({ onSelectTab, t }: HomeViewProps) => {
  return (
    <div className="space-y-12 py-6">
      {/* Hero Section */}
      <section className="text-center max-w-4xl mx-auto space-y-5 bg-[#F5F7FA] border border-[#E2E8F0] rounded-3xl p-8 sm:p-12">
        <div className="inline-flex items-center space-x-2 px-4 py-1.5 rounded-full bg-white border border-[#E2E8F0] text-[#2563EB] text-xs sm:text-sm font-semibold shadow-sm">
          <ShieldCheck className="w-4 h-4 text-[#16A34A]" />
          <span>Know the full cost before you sign the EMI.</span>
        </div>

        <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-[#172033] leading-tight">
          Know Every Charge <span className="text-[#2563EB]">Before You Pay.</span>
        </h1>

        <p className="text-base sm:text-lg text-[#64748B] font-normal max-w-3xl mx-auto leading-relaxed">
          Compare finance companies, analyse credit card offers and discover the complete cost of your purchase.
        </p>

        <p className="text-xs sm:text-sm text-[#172033] font-medium">
          {t.hero_promise}
        </p>

        {/* Main & Secondary CTAs */}
        <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-4">
          <button
            onClick={() => onSelectTab('finance_analysis')}
            className="w-full sm:w-auto px-8 py-4 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white font-bold text-base shadow-md flex items-center justify-center space-x-2.5 transition-colors"
          >
            <Building2 className="w-5 h-5" />
            <span>{t.hero_cta_main}</span>
            <ArrowRight className="w-5 h-5" />
          </button>

          <button
            onClick={() => onSelectTab('compare')}
            className="w-full sm:w-auto px-8 py-4 rounded-xl bg-white hover:bg-slate-50 text-[#172033] border border-[#E2E8F0] font-bold text-base shadow-sm flex items-center justify-center space-x-2.5 transition-colors"
          >
            <GitCompare className="w-5 h-5 text-[#16A34A]" />
            <span>{t.hero_cta_secondary}</span>
          </button>
        </div>

        <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
          <button
            onClick={() => onSelectTab('read_bill')}
            className="px-4 py-2 rounded-lg bg-white hover:bg-slate-50 border border-[#E2E8F0] text-xs font-semibold text-[#172033] flex items-center space-x-1.5"
          >
            <UploadCloud className="w-3.5 h-3.5 text-[#16A34A]" />
            <span>{t.hero_btn_upload}</span>
          </button>
        </div>

        {/* Trust Badges */}
        <div className="pt-3 flex flex-wrap items-center justify-center gap-4 sm:gap-7 text-xs text-[#64748B] font-medium">
          <div className="flex items-center space-x-1.5">
            <CheckCircle2 className="w-4 h-4 text-[#16A34A]" />
            <span>Verified Lender Schemes & Min Down Payment</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <CheckCircle2 className="w-4 h-4 text-[#16A34A]" />
            <span>Integrated Credit Card Offer Comparison</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <CheckCircle2 className="w-4 h-4 text-[#16A34A]" />
            <span>Decimal-Safe Calculation + 18% GST</span>
          </div>
          <div className="flex items-center space-x-1.5">
            <CheckCircle2 className="w-4 h-4 text-[#16A34A]" />
            <span>Zero Card Number / CVV / OTP Storage</span>
          </div>
        </div>
      </section>

      {/* Feature Cards Grid */}
      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-6xl mx-auto">
        <div
          onClick={() => onSelectTab('finance_analysis')}
          className="bg-white border border-[#E2E8F0] rounded-2xl p-6 hover:border-[#2563EB] transition-all cursor-pointer group shadow-sm flex flex-col justify-between"
        >
          <div className="space-y-3">
            <div className="w-11 h-11 rounded-xl bg-blue-50 border border-blue-200 flex items-center justify-center text-[#2563EB]">
              <Building2 className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-bold text-[#172033] group-hover:text-[#2563EB]">1. {t.nav_finance_analysis}</h2>
            <p className="text-xs text-[#64748B] leading-relaxed">
              4-step unified dashboard: select a finance company, check credit card offers (YES/NO), pick product category & price, and enforce scheme-specific minimum down payment.
            </p>
          </div>
          <div className="pt-4 flex items-center text-xs font-semibold text-[#2563EB]">
            <span>Start 4-step analysis</span>
            <ArrowRight className="w-4 h-4 ml-1.5 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        <div
          onClick={() => onSelectTab('compare')}
          className="bg-white border border-[#E2E8F0] rounded-2xl p-6 hover:border-[#2563EB] transition-all cursor-pointer group shadow-sm flex flex-col justify-between"
        >
          <div className="space-y-3">
            <div className="w-11 h-11 rounded-xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-[#16A34A]">
              <GitCompare className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-bold text-[#172033] group-hover:text-[#2563EB]">2. {t.nav_compare_options}</h2>
            <p className="text-xs text-[#64748B] leading-relaxed">
              Compare all verified finance companies, schemes, credit card EMI, Instant Discount, No-Cost EMI, Cashback, and Regular Purchase side-by-side.
            </p>
          </div>
          <div className="pt-4 flex items-center text-xs font-semibold text-[#16A34A]">
            <span>Compare payment options</span>
            <ArrowRight className="w-4 h-4 ml-1.5 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        <div
          onClick={() => onSelectTab('read_bill')}
          className="bg-white border border-[#E2E8F0] rounded-2xl p-6 hover:border-[#2563EB] transition-all cursor-pointer group shadow-sm flex flex-col justify-between"
        >
          <div className="space-y-3">
            <div className="w-11 h-11 rounded-xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-[#16A34A]">
              <FileSearch className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-bold text-[#172033] group-hover:text-[#2563EB]">3. {t.nav_read_bill}</h2>
            <p className="text-xs text-[#64748B] leading-relaxed">
              Upload multi-page PDFs or bill images to categorize every charge, prepare an extra-charge complaint draft if needed, and download official PDFs.
            </p>
          </div>
          <div className="pt-4 flex items-center text-xs font-semibold text-[#16A34A]">
            <span>Audit uploaded document</span>
            <ArrowRight className="w-4 h-4 ml-1.5 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        <div
          onClick={() => onSelectTab('policies')}
          className="bg-white border border-[#E2E8F0] rounded-2xl p-6 hover:border-[#2563EB] transition-all cursor-pointer group shadow-sm flex flex-col justify-between"
        >
          <div className="space-y-3">
            <div className="w-11 h-11 rounded-xl bg-blue-50 border border-blue-200 flex items-center justify-center text-[#2563EB]">
              <Scale className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-bold text-[#172033] group-hover:text-[#2563EB]">4. {t.nav_policies_rbi}</h2>
            <p className="text-xs text-[#64748B] leading-relaxed">
              Inspect verified lender fee schedules, foreclosure rules, and 10 authoritative RBI directives including mandatory Key Fact Statements (KFS).
            </p>
          </div>
          <div className="pt-4 flex items-center text-xs font-semibold text-[#2563EB]">
            <span>Review policies & RBI circulars</span>
            <ArrowRight className="w-4 h-4 ml-1.5 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        <div
          onClick={() => onSelectTab('reports')}
          className="bg-white border border-[#E2E8F0] rounded-2xl p-6 hover:border-[#2563EB] transition-all cursor-pointer group shadow-sm flex flex-col justify-between"
        >
          <div className="space-y-3">
            <div className="w-11 h-11 rounded-xl bg-blue-50 border border-blue-200 flex items-center justify-center text-[#2563EB]">
              <ClipboardList className="w-5 h-5" />
            </div>
            <h2 className="text-lg font-bold text-[#172033] group-hover:text-[#2563EB]">5. {t.nav_reports}</h2>
            <p className="text-xs text-[#64748B] leading-relaxed">
              View saved 8-section Financial Transparency Reports (Sections A–H), verification trails, and export official PDF copies.
            </p>
          </div>
          <div className="pt-4 flex items-center text-xs font-semibold text-[#2563EB]">
            <span>View transparency reports</span>
            <ArrowRight className="w-4 h-4 ml-1.5 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>
      </section>
    </div>
  );
};
