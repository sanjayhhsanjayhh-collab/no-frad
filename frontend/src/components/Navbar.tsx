import {
  Shield, FileText, BookOpen, Globe, CheckCircle2,
  Building2, GitCompare, ClipboardList, Lock
} from 'lucide-react';
import type { LanguageCode, Translations } from '../translations';

export type AppTab =
  | 'home'
  | 'finance_analysis'
  | 'compare'
  | 'read_bill'
  | 'policies'
  | 'reports'
  | 'admin';

interface NavbarProps {
  currentTab: AppTab;
  setCurrentTab: (tab: AppTab) => void;
  language: LanguageCode;
  setLanguage: (lang: LanguageCode) => void;
  t: Translations;
}

const LANGUAGES: Array<{ code: LanguageCode; label: string; native: string }> = [
  { code: 'en', label: 'English', native: 'English' },
  { code: 'hi', label: 'Hindi', native: 'हिन्दी' },
  { code: 'kn', label: 'Kannada', native: 'ಕನ್ನಡ' },
  { code: 'ta', label: 'Tamil', native: 'தமிழ்' },
  { code: 'te', label: 'Telugu', native: 'తెలుగు' }
];

export const Navbar = ({
  currentTab,
  setCurrentTab,
  language,
  setLanguage,
  t
}: NavbarProps) => {
  const navItems: Array<{ id: AppTab; label: string; icon?: any }> = [
    { id: 'home', label: t.nav_home },
    { id: 'finance_analysis', label: t.nav_finance_analysis, icon: Building2 },
    { id: 'compare', label: t.nav_compare_options, icon: GitCompare },
    { id: 'read_bill', label: t.nav_read_bill, icon: FileText },
    { id: 'policies', label: t.nav_policies_rbi, icon: BookOpen },
    { id: 'reports', label: t.nav_reports, icon: ClipboardList },
  ];

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-[#E2E8F0] shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand Logo & Identity */}
          <div
            onClick={() => setCurrentTab('home')}
            className="flex items-center space-x-3 cursor-pointer group"
          >
            <div className="w-10 h-10 rounded-xl bg-[#2563EB] flex items-center justify-center shadow-sm group-hover:bg-blue-700 transition-colors">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="text-xl font-extrabold tracking-tight text-[#172033] group-hover:text-[#2563EB] transition-colors">
                  {t.brand}
                </span>
                <span className="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-50 text-[#16A34A] border border-emerald-200">
                  <CheckCircle2 className="w-3 h-3 mr-1" /> RBI Aligned
                </span>
              </div>
              <p className="text-[11px] text-[#64748B] font-medium hidden sm:block">
                {t.tagline}
              </p>
            </div>
          </div>

          {/* Right Controls: Language Selector & Admin (No dark/light theme toggle) */}
          <div className="flex items-center space-x-2.5">
            <button
              onClick={() => setCurrentTab('admin')}
              className={`inline-flex items-center space-x-1 px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all ${
                currentTab === 'admin'
                  ? 'bg-amber-50 text-[#D97706] border-amber-300'
                  : 'bg-[#F5F7FA] text-[#64748B] hover:text-[#172033] border-[#E2E8F0]'
              }`}
              title="Admin Verification Dashboard"
            >
              <Lock className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Admin</span>
            </button>

            <div className="relative inline-flex items-center bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-2.5 py-1.5">
              <Globe className="w-4 h-4 text-[#2563EB] mr-1.5 shrink-0" />
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value as LanguageCode)}
                className="bg-transparent text-xs sm:text-sm font-medium text-[#172033] focus:outline-none cursor-pointer pr-1"
                aria-label="Language Selector"
              >
                {LANGUAGES.map((lang) => (
                  <option key={lang.code} value={lang.code} className="bg-white text-[#172033]">
                    {lang.native} ({lang.label})
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Navigation Strip */}
        <nav className="flex items-center space-x-1 overflow-x-auto pb-2.5 pt-1 border-t border-[#E2E8F0]">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = currentTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentTab(item.id)}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all ${
                  active
                    ? 'bg-blue-50 text-[#2563EB] border border-blue-200'
                    : 'text-[#64748B] hover:text-[#172033] hover:bg-[#F5F7FA] border border-transparent'
                }`}
              >
                {Icon && <Icon className="w-3.5 h-3.5 shrink-0" />}
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};
