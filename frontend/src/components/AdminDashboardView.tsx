import { useState } from 'react';
import {
  Lock, AlertTriangle, Plus, RefreshCw, History, Building2, CreditCard, Shield, MessageSquareWarning
} from 'lucide-react';
import {
  adminLoginV2, fetchAdminDashboardV2, adminAddCompanyV2, adminAddSchemeV2,
  adminUpdateSchemeV2, adminAddCardOfferV2, adminUpdateCardOfferV2,
  adminAddCategoryV2, fetchAdminComplaintsV2
} from '../api';

const VERIFICATION_STATUSES = ['Verified', 'Pending verification', 'Expired', 'Unavailable'] as const;

export const AdminDashboardView = () => {
  const [accessKey, setAccessKey] = useState('');
  const [token, setToken] = useState<string | null>(null);
  const [data, setData] = useState<any | null>(null);
  const [complaints, setComplaints] = useState<any[]>([]);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [activeSection, setActiveSection] = useState<'overview' | 'schemes' | 'offers' | 'complaints' | 'audit'>('overview');

  const [newSchemeCoId, setNewSchemeCoId] = useState<number>(1);
  const [newSchemeName, setNewSchemeName] = useState('');
  const [newSchemeCat, setNewSchemeCat] = useState('mobile_phones');
  const [newSchemeRate, setNewSchemeRate] = useState<number>(13.5);
  const [newSchemeMinDp, setNewSchemeMinDp] = useState<number>(10);
  const [newSchemePfFlat, setNewSchemePfFlat] = useState<number>(499);
  const [newSchemeUrl, setNewSchemeUrl] = useState('https://www.bajajfinserv.in');

  const [newCoName, setNewCoName] = useState('');
  const [newCoEntity, setNewCoEntity] = useState('');
  const [newCoCat, setNewCoCat] = useState('NBFC');
  const [newCoUrl, setNewCoUrl] = useState('https://');
  const [newCategoryName, setNewCategoryName] = useState('');
  const [newCategorySlug, setNewCategorySlug] = useState('');

  const [newOfferIssuerId, setNewOfferIssuerId] = useState<number>(1);
  const [newOfferTitle, setNewOfferTitle] = useState('');
  const [newOfferDisc, setNewOfferDisc] = useState<number>(10);
  const [newOfferMaxDisc, setNewOfferMaxDisc] = useState<number>(3000);
  const [newOfferMinSpend, setNewOfferMinSpend] = useState<number>(15000);
  const [newOfferExpiry, setNewOfferExpiry] = useState('2027-06-30');
  const [newOfferUrl, setNewOfferUrl] = useState('https://www.hdfcbank.com');

  const loadDashboard = async (authToken: string) => {
    const [dash, compList] = await Promise.all([
      fetchAdminDashboardV2(authToken),
      fetchAdminComplaintsV2(authToken).catch(() => []),
    ]);
    setData(dash);
    setComplaints(compList);
    if (dash.finance_companies?.length > 0) setNewSchemeCoId(dash.finance_companies[0].id);
    if (dash.credit_card_issuers?.length > 0) setNewOfferIssuerId(dash.credit_card_issuers[0].id);
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    try {
      await adminLoginV2(accessKey);
      setToken(accessKey);
      await loadDashboard(accessKey);
    } catch (err: any) {
      setErrorMsg(err.message || 'Authentication failed.');
    }
  };

  const changeSchemeStatus = async (schemeId: number, nextStatus: string) => {
    if (!token) return;
    await adminUpdateSchemeV2(token, schemeId, { verification_status: nextStatus });
    await loadDashboard(token);
  };

  const changeOfferStatus = async (offerId: number, nextStatus: string) => {
    if (!token) return;
    await adminUpdateCardOfferV2(token, offerId, { verification_status: nextStatus });
    await loadDashboard(token);
  };

  const handleCreateCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token || !newCategoryName.trim()) return;
    await adminAddCategoryV2(token, {
      slug: newCategorySlug.trim() || newCategoryName.trim().toLowerCase().replace(/\s+/g, '_'),
      name: newCategoryName.trim(),
    });
    setNewCategoryName('');
    setNewCategorySlug('');
    await loadDashboard(token);
  };

  const handleCreateCompany = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token || !newCoName.trim()) return;
    await adminAddCompanyV2(token, {
      name: newCoName.trim(),
      verified_entity_name: newCoEntity.trim() || newCoName.trim(),
      rbi_category: newCoCat,
      official_website: newCoUrl,
    });
    setNewCoName('');
    setNewCoEntity('');
    await loadDashboard(token);
  };

  const handleCreateScheme = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token || !newSchemeName.trim()) return;
    await adminAddSchemeV2(token, {
      company_id: newSchemeCoId,
      category_slug: newSchemeCat,
      scheme_name: newSchemeName.trim(),
      interest_method: 'reducing_balance',
      interest_rate_annual: newSchemeRate,
      min_down_payment_pct: newSchemeMinDp,
      processing_fee_flat: newSchemePfFlat,
      official_source_url: newSchemeUrl,
      source_document_ref: 'Admin Verified Schedule',
      verification_status: 'Verified',
    });
    setNewSchemeName('');
    await loadDashboard(token);
  };

  const handleCreateOffer = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token || !newOfferTitle.trim()) return;
    await adminAddCardOfferV2(token, {
      issuer_id: newOfferIssuerId,
      offer_title: newOfferTitle.trim(),
      instant_discount_pct: newOfferDisc,
      max_discount_amount: newOfferMaxDisc,
      min_transaction_value: newOfferMinSpend,
      offer_expiry_date: newOfferExpiry,
      official_offer_url: newOfferUrl,
      source_document: 'Admin Verified Offer T&C',
      verification_status: 'Verified',
    });
    setNewOfferTitle('');
    await loadDashboard(token);
  };

  if (!token || !data) {
    return (
      <div className="max-w-md mx-auto py-12">
        <div className="bg-white border border-[#E2E8F0] rounded-2xl p-6 shadow-sm space-y-5">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-amber-50 border border-amber-200 flex items-center justify-center text-[#D97706]">
              <Lock className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-xl font-extrabold text-[#172033]">ClearEMI Admin Verification</h1>
              <p className="text-xs text-[#64748B]">Protected lender & card offer management portal</p>
            </div>
          </div>

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="text-xs font-semibold text-[#172033] block mb-1">Admin Access Key</label>
              <input
                type="password"
                value={accessKey}
                onChange={(e) => setAccessKey(e.target.value)}
                placeholder="Enter admin key (default: clearemi-admin-2026)"
                className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-xl px-3.5 py-2.5 text-sm text-[#172033]"
                required
              />
            </div>
            {errorMsg && <p className="text-xs text-rose-600">{errorMsg}</p>}
            <button
              type="submit"
              className="w-full py-2.5 rounded-xl bg-[#2563EB] hover:bg-blue-700 text-white font-bold text-sm"
            >
              Authenticate & Open Dashboard
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-4">
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
        <div>
          <h1 className="text-2xl font-extrabold text-[#172033] flex items-center space-x-2">
            <Shield className="w-6 h-6 text-[#D97706]" />
            <span>Admin Verification & Data Management</span>
          </h1>
          <p className="text-xs text-[#64748B]">All updates are logged to the immutable verification audit history.</p>
        </div>
        <button
          type="button"
          onClick={() => loadDashboard(token)}
          className="px-4 py-2 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs font-bold text-[#172033] flex items-center space-x-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Data</span>
        </button>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <div className="bg-white border border-[#E2E8F0] p-3.5 rounded-xl">
          <span className="text-[10px] text-[#64748B] uppercase block">Companies</span>
          <strong className="text-xl text-[#172033]">{data.counts.finance_companies}</strong>
        </div>
        <div className="bg-white border border-[#E2E8F0] p-3.5 rounded-xl">
          <span className="text-[10px] text-[#64748B] uppercase block">Schemes</span>
          <strong className="text-xl text-[#172033]">{data.counts.finance_schemes}</strong>
        </div>
        <div className="bg-white border border-[#E2E8F0] p-3.5 rounded-xl">
          <span className="text-[10px] text-[#64748B] uppercase block">Card Issuers</span>
          <strong className="text-xl text-[#172033]">{data.counts.credit_card_issuers}</strong>
        </div>
        <div className="bg-white border border-[#E2E8F0] p-3.5 rounded-xl">
          <span className="text-[10px] text-[#64748B] uppercase block">Card Offers</span>
          <strong className="text-xl text-[#172033]">{data.counts.credit_card_offers}</strong>
        </div>
        <div className="bg-amber-50 border border-amber-200 p-3.5 rounded-xl">
          <span className="text-[10px] text-[#D97706] uppercase block">Expired Offers</span>
          <strong className="text-xl text-[#D97706]">{data.counts.expired_offers}</strong>
        </div>
        <div className="bg-rose-50 border border-rose-200 p-3.5 rounded-xl">
          <span className="text-[10px] text-rose-700 uppercase block">Needs Verification</span>
          <strong className="text-xl text-rose-700">{data.counts.records_requiring_verification}</strong>
        </div>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-[#E2E8F0] pb-3">
        {(['overview', 'schemes', 'offers', 'complaints', 'audit'] as const).map((tab) => (
          <button
            key={tab}
            type="button"
            onClick={() => setActiveSection(tab)}
            className={`px-4 py-2 rounded-xl text-xs font-bold capitalize ${
              activeSection === tab ? 'bg-[#2563EB] text-white' : 'bg-[#F5F7FA] text-[#64748B] border border-[#E2E8F0]'
            }`}
          >
            {tab === 'overview'
              ? 'Expired & Unverified Queue'
              : tab === 'schemes'
              ? 'Companies, Schemes & Categories'
              : tab === 'offers'
              ? 'Credit Card Offers'
              : tab === 'complaints'
              ? `Complaints (${complaints.length})`
              : 'Audit History'}
          </button>
        ))}
      </div>

      {activeSection === 'overview' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <h2 className="text-sm font-bold text-[#D97706] flex items-center">
              <AlertTriangle className="w-4 h-4 mr-1.5" /> Expired Credit Card Offers (Filtered from Public)
            </h2>
            {data.expired_offers.map((eo: any) => (
              <div key={eo.id} className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs flex justify-between">
                <span className="text-[#172033] font-semibold">{eo.offer_title}</span>
                <span className="text-rose-700 font-mono">Expired {eo.offer_expiry_date}</span>
              </div>
            ))}
          </div>

          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <h2 className="text-sm font-bold text-rose-700 flex items-center">
              <AlertTriangle className="w-4 h-4 mr-1.5" /> Records Requiring Verification
            </h2>
            {data.records_requiring_verification.schemes.map((s: any) => (
              <div key={`s-${s.id}`} className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs flex justify-between items-center">
                <span className="text-[#172033]">{s.scheme_name}</span>
                <button
                  type="button"
                  onClick={() => changeSchemeStatus(s.id, 'Verified')}
                  className="px-2.5 py-1 rounded bg-[#16A34A] text-white text-[11px] font-bold"
                >
                  Mark Verified
                </button>
              </div>
            ))}
            {data.records_requiring_verification.offers.map((o: any) => (
              <div key={`o-${o.id}`} className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs flex justify-between items-center">
                <span className="text-[#172033]">{o.offer_title}</span>
                <button
                  type="button"
                  onClick={() => changeOfferStatus(o.id, 'Verified')}
                  className="px-2.5 py-1 rounded bg-[#16A34A] text-white text-[11px] font-bold"
                >
                  Mark Verified
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeSection === 'schemes' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <form onSubmit={handleCreateCompany} className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-bold text-[#172033] flex items-center"><Building2 className="w-4 h-4 mr-1.5 text-[#2563EB]" /> Add Finance Company</h3>
              <input value={newCoName} onChange={(e) => setNewCoName(e.target.value)} placeholder="Company Name" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" required />
              <input value={newCoEntity} onChange={(e) => setNewCoEntity(e.target.value)} placeholder="Verified RBI Entity Name" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <div className="grid grid-cols-2 gap-2">
                <input value={newCoCat} onChange={(e) => setNewCoCat(e.target.value)} placeholder="RBI Category" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
                <input value={newCoUrl} onChange={(e) => setNewCoUrl(e.target.value)} placeholder="Official Website URL" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              </div>
              <button type="submit" className="px-4 py-2 rounded-lg bg-[#2563EB] text-white text-xs font-bold flex items-center space-x-1"><Plus className="w-3.5 h-3.5" /><span>Add Company</span></button>
            </form>

            <form onSubmit={handleCreateScheme} className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
              <h3 className="text-sm font-bold text-[#172033]">Add Financing Scheme</h3>
              <div className="grid grid-cols-2 gap-2">
                <select value={newSchemeCoId} onChange={(e) => setNewSchemeCoId(parseInt(e.target.value))} className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]">
                  {data.finance_companies.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
                <input value={newSchemeCat} onChange={(e) => setNewSchemeCat(e.target.value)} placeholder="Category slug" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              </div>
              <input value={newSchemeName} onChange={(e) => setNewSchemeName(e.target.value)} placeholder="Scheme Name" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" required />
              <div className="grid grid-cols-3 gap-2">
                <input type="number" step="0.1" value={newSchemeRate} onChange={(e) => setNewSchemeRate(parseFloat(e.target.value))} placeholder="Rate %" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
                <input type="number" step="1" value={newSchemeMinDp} onChange={(e) => setNewSchemeMinDp(parseFloat(e.target.value))} placeholder="Min DP %" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
                <input type="number" step="1" value={newSchemePfFlat} onChange={(e) => setNewSchemePfFlat(parseFloat(e.target.value))} placeholder="PF ₹" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              </div>
              <input value={newSchemeUrl} onChange={(e) => setNewSchemeUrl(e.target.value)} placeholder="Official Source URL" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <button type="submit" className="px-4 py-2 rounded-lg bg-[#16A34A] text-white text-xs font-bold flex items-center space-x-1"><Plus className="w-3.5 h-3.5" /><span>Add Verified Scheme</span></button>
            </form>
          </div>

          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <h3 className="text-sm font-bold text-[#172033]">Product Categories ({data.product_categories?.length || 0})</h3>
            <form onSubmit={handleCreateCategory} className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <input value={newCategoryName} onChange={(e) => setNewCategoryName(e.target.value)} placeholder="Category Name (e.g. Electronics)" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" required />
              <input value={newCategorySlug} onChange={(e) => setNewCategorySlug(e.target.value)} placeholder="Slug (e.g. electronics)" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <button type="submit" className="px-4 py-2 rounded-lg bg-[#2563EB] text-white text-xs font-bold flex items-center justify-center space-x-1"><Plus className="w-3.5 h-3.5" /><span>Add Category</span></button>
            </form>
          </div>

          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-[#F5F7FA] text-[#64748B] border-b border-[#E2E8F0]">
                <tr>
                  <th className="py-2 px-2">Scheme</th>
                  <th className="py-2 px-2">Category</th>
                  <th className="py-2 px-2">Rate / Method</th>
                  <th className="py-2 px-2">Min DP</th>
                  <th className="py-2 px-2">Status</th>
                  <th className="py-2 px-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0]">
                {data.finance_schemes.map((s: any) => (
                  <tr key={s.id}>
                    <td className="py-2.5 px-2 font-semibold text-[#172033]">{s.scheme_name}</td>
                    <td className="py-2.5 px-2 text-[#64748B]">{s.category_slug}</td>
                    <td className="py-2.5 px-2 text-[#172033]">{s.interest_rate_annual ?? 'N/A'}% ({s.interest_method})</td>
                    <td className="py-2.5 px-2 text-[#172033]">{s.min_down_payment_pct !== null ? `${s.min_down_payment_pct}%` : 'Unavailable'}</td>
                    <td className="py-2.5 px-2">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${s.verification_status === 'Verified' ? 'bg-emerald-50 text-[#16A34A]' : 'bg-amber-50 text-[#D97706]'}`}>
                        {s.verification_status}
                      </span>
                    </td>
                    <td className="py-2.5 px-2 text-right">
                      <select
                        value={s.verification_status}
                        onChange={(e) => changeSchemeStatus(s.id, e.target.value)}
                        className="px-2 py-1 rounded bg-[#F5F7FA] border border-[#E2E8F0] text-[#2563EB] font-semibold text-xs"
                      >
                        {VERIFICATION_STATUSES.map((st) => (
                          <option key={st} value={st}>{st}</option>
                        ))}
                        {!VERIFICATION_STATUSES.includes(s.verification_status) && (
                          <option value={s.verification_status}>{s.verification_status}</option>
                        )}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeSection === 'offers' && (
        <div className="space-y-6">
          <form onSubmit={handleCreateOffer} className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <h3 className="text-sm font-bold text-[#172033] flex items-center"><CreditCard className="w-4 h-4 mr-1.5 text-[#16A34A]" /> Add Credit Card Offer</h3>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <select value={newOfferIssuerId} onChange={(e) => setNewOfferIssuerId(parseInt(e.target.value))} className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]">
                {data.credit_card_issuers.map((i: any) => <option key={i.id} value={i.id}>{i.name}</option>)}
              </select>
              <input value={newOfferTitle} onChange={(e) => setNewOfferTitle(e.target.value)} placeholder="Offer Title" className="sm:col-span-2 bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" required />
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              <input type="number" step="0.5" value={newOfferDisc} onChange={(e) => setNewOfferDisc(parseFloat(e.target.value))} placeholder="Discount %" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <input type="number" value={newOfferMaxDisc} onChange={(e) => setNewOfferMaxDisc(parseFloat(e.target.value))} placeholder="Max Cap ₹" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <input type="number" value={newOfferMinSpend} onChange={(e) => setNewOfferMinSpend(parseFloat(e.target.value))} placeholder="Min Spend ₹" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <input value={newOfferExpiry} onChange={(e) => setNewOfferExpiry(e.target.value)} placeholder="YYYY-MM-DD" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
            </div>
            <input value={newOfferUrl} onChange={(e) => setNewOfferUrl(e.target.value)} placeholder="Official Offer URL" className="w-full bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
            <button type="submit" className="px-4 py-2 rounded-lg bg-[#16A34A] text-white text-xs font-bold flex items-center space-x-1"><Plus className="w-3.5 h-3.5" /><span>Add Card Offer</span></button>
          </form>

          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <h3 className="text-sm font-bold text-[#172033]">Product Categories ({data.product_categories?.length || 0})</h3>
            <form onSubmit={handleCreateCategory} className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <input value={newCategoryName} onChange={(e) => setNewCategoryName(e.target.value)} placeholder="Category Name (e.g. Electronics)" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" required />
              <input value={newCategorySlug} onChange={(e) => setNewCategorySlug(e.target.value)} placeholder="Slug (e.g. electronics)" className="bg-[#F5F7FA] border border-[#E2E8F0] rounded-lg px-3 py-2 text-xs text-[#172033]" />
              <button type="submit" className="px-4 py-2 rounded-lg bg-[#2563EB] text-white text-xs font-bold flex items-center justify-center space-x-1"><Plus className="w-3.5 h-3.5" /><span>Add Category</span></button>
            </form>
          </div>

          <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-[#F5F7FA] text-[#64748B] border-b border-[#E2E8F0]">
                <tr>
                  <th className="py-2 px-2">Offer</th>
                  <th className="py-2 px-2">Expiry</th>
                  <th className="py-2 px-2">Status</th>
                  <th className="py-2 px-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0]">
                {data.credit_card_offers.map((o: any) => (
                  <tr key={o.id}>
                    <td className="py-2.5 px-2 font-semibold text-[#172033]">{o.offer_title}</td>
                    <td className="py-2.5 px-2 font-mono text-[#172033]">
                      {o.offer_expiry_date} {o.is_expired && <span className="text-rose-700">(Expired)</span>}
                    </td>
                    <td className="py-2.5 px-2">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${o.verification_status === 'Verified' ? 'bg-emerald-50 text-[#16A34A]' : 'bg-amber-50 text-[#D97706]'}`}>
                        {o.verification_status}
                      </span>
                    </td>
                    <td className="py-2.5 px-2 text-right">
                      <select
                        value={o.verification_status}
                        onChange={(e) => changeOfferStatus(o.id, e.target.value)}
                        className="px-2 py-1 rounded bg-[#F5F7FA] border border-[#E2E8F0] text-[#2563EB] font-semibold text-xs"
                      >
                        {VERIFICATION_STATUSES.map((st) => (
                          <option key={st} value={st}>{st}</option>
                        ))}
                        {!VERIFICATION_STATUSES.includes(o.verification_status) && (
                          <option value={o.verification_status}>{o.verification_status}</option>
                        )}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeSection === 'complaints' && (
        <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-[#172033] flex items-center">
            <MessageSquareWarning className="w-4 h-4 mr-1.5 text-[#D97706]" /> Prepared Customer Complaint Records (Admin Only)
          </h3>
          {complaints.length === 0 ? (
            <p className="text-xs text-[#64748B]">No complaint records logged yet.</p>
          ) : (
            <div className="space-y-2.5">
              {complaints.map((c: any) => (
                <div key={c.id} className="p-3.5 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs space-y-1">
                  <div className="flex flex-wrap justify-between gap-2">
                    <strong className="text-[#172033]">#{c.id} • {c.company_or_bank} ({c.product_name})</strong>
                    <span className="px-2 py-0.5 rounded bg-blue-50 text-[#2563EB] font-semibold">{c.preferred_resolution}</span>
                  </div>
                  <div className="text-[#172033]">
                    Extra Charge: <strong>{c.extra_charge_name}</strong> (₹{Number(c.extra_charge_amount).toLocaleString('en-IN')})
                  </div>
                  <div className="text-[#64748B]">
                    Customer: {c.customer_name} ({c.customer_email}) • Invoice: {c.bill_or_invoice_number || 'N/A'} • Created: {c.created_at}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeSection === 'audit' && (
        <div className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-[#172033] flex items-center"><History className="w-4 h-4 mr-1.5 text-[#2563EB]" /> Verification Audit Trail</h3>
          {data.verification_history.map((h: any) => (
            <div key={h.id} className="p-3 rounded-xl bg-[#F5F7FA] border border-[#E2E8F0] text-xs flex flex-wrap justify-between gap-2">
              <div>
                <span className="font-bold text-[#16A34A] uppercase">{h.action}</span>{' '}
                <span className="text-[#172033] font-semibold">{h.entity_type} #{h.entity_id}</span>{' '}
                <span className="text-[#64748B]">by {h.changed_by}</span>
                {h.notes && <div className="text-[11px] text-[#64748B] mt-0.5">{h.notes}</div>}
              </div>
              <span className="text-[11px] text-[#64748B] font-mono">{h.created_at}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
