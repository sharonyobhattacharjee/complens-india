import { useEffect, useState, type ReactNode } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight, BadgeIndianRupee, BarChart3,
  BriefcaseBusiness, Calculator, Check, ChevronDown, CircleHelp,
  Cpu, FileChartColumnIncreasing, Gauge, Landmark, MapPin, Menu,
  RefreshCw, ShieldCheck, Sparkles, Wallet, X, Zap,
} from 'lucide-react'
import {
  Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from 'recharts'
import { api, money, lakhs } from './api'
import type { Explanation, Health, Payroll, PayrollInput, Prediction, PredictionInput } from './api'

type Tab = 'predict' | 'market' | 'payroll' | 'methodology'

const ROLE_OPTIONS = [
  ['software-eng', 'Software engineering'], ['data-analytics', 'Data & analytics'],
  ['product', 'Product management'], ['design', 'Design'], ['sales', 'Sales'],
  ['marketing', 'Marketing'], ['finance', 'Finance'], ['customer-service', 'Customer service'],
  ['hr', 'Human resources'], ['operations', 'Operations'], ['other', 'Other'],
]
const SENIORITY = [['intern', 'Intern'], ['entry', 'Entry level'], ['mid', 'Mid-level'], ['senior', 'Senior'], ['lead', 'Lead'], ['manager', 'Manager'], ['director', 'Director'], ['executive', 'Executive']]
const EXPERIENCE = [['0-1 yrs', '0–1 years'], ['2-3 yrs', '2–3 years'], ['4-6 yrs', '4–6 years'], ['7-10 yrs', '7–10 years'], ['11-15 yrs', '11–15 years'], ['16+ yrs', '16+ years']]
const CITIES = ['Bengaluru', 'Hyderabad', 'Pune', 'Mumbai', 'Delhi', 'Gurugram', 'Noida', 'Chennai', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Kochi', 'Indore', 'Remote / Pan-India']
const INDUSTRIES = ['Information Technology', 'Financial Services', 'Consulting', 'Manufacturing', 'Healthcare', 'Retail', 'Telecommunications', 'Education', 'Other']

const initialProfile: PredictionInput = {
  job_title: 'Software Engineer', role_family: 'software-eng', seniority: 'mid',
  experience_band: '2-3 yrs', city: 'Bengaluru', industry_category: 'Information Technology', company: '',
}
const initialPayroll: PayrollInput = {
  annual_ctc: 1800000, variable_pay_pct: 10, basic_pct_of_fixed: 40,
  hra_pct_of_basic: 50, pf_mode: 'statutory_cap', professional_tax_annual: 2400,
  tax_regime: 'new', resident_individual: true,
}

function App() {
  const [tab, setTab] = useState<Tab>('predict')
  const [health, setHealth] = useState<Health | null>(null)
  const [uiOptions, setUiOptions] = useState<Record<string, string[]>>({})
  const [market, setMarket] = useState<any>(null)
  const [profile, setProfile] = useState<PredictionInput>(initialProfile)
  const [prediction, setPrediction] = useState<Prediction | null>(null)
  const [explanation, setExplanation] = useState<Explanation | null>(null)
  const [metadata, setMetadata] = useState<Record<string, any> | null>(null)
  const [payrollInput, setPayrollInput] = useState<PayrollInput>(initialPayroll)
  const [payroll, setPayroll] = useState<Payroll | null>(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [mobileNav, setMobileNav] = useState(false)

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth({ status: 'offline', model_ready: false, model_version: null }))
    api.metadata().then(setMetadata).catch(() => undefined)
    api.options().then(options => {
      setUiOptions(options)
      setProfile(current => ({
        ...current,
        role_family: options.role_families?.includes(current.role_family) ? current.role_family : (options.role_families?.[0] || current.role_family),
        city: options.cities?.includes(current.city) ? current.city : (options.cities?.[0] || current.city),
        industry_category: options.industries?.includes(current.industry_category) ? current.industry_category : (options.industries?.[0] || current.industry_category),
      }))
    }).catch(() => undefined)
    api.market().then(setMarket).catch(() => undefined)
  }, [])

  const nav = [
    { id: 'predict' as Tab, label: 'Salary lab', icon: Gauge },
    { id: 'market' as Tab, label: 'Market intelligence', icon: BarChart3 },
    { id: 'payroll' as Tab, label: 'CTC → In-hand', icon: Wallet },
    { id: 'methodology' as Tab, label: 'Model & data', icon: Cpu },
  ]

  const doPredict = async () => {
    setBusy(true); setNotice(''); setPrediction(null); setExplanation(null)
    try {
      const payload = { ...profile, company: profile.company?.trim() || undefined }
      const result = await api.predict(payload)
      setPrediction(result)
      try { setExplanation(await api.explain(payload)) } catch { setExplanation(null) }
    } catch (error) {
      setNotice(error instanceof Error ? error.message : 'Prediction could not be completed.')
    } finally { setBusy(false) }
  }

  const doPayroll = async () => {
    setBusy(true); setNotice('')
    try { setPayroll(await api.payroll(payrollInput)) }
    catch (error) { setNotice(error instanceof Error ? error.message : 'Payroll estimate could not be completed.') }
    finally { setBusy(false) }
  }

  const updateProfile = (key: keyof PredictionInput, value: string) => setProfile(current => ({ ...current, [key]: value }))
  const updatePayroll = <K extends keyof PayrollInput,>(key: K, value: PayrollInput[K]) => setPayrollInput(current => ({ ...current, [key]: value }))

  return (
    <div className="app-shell">
      <div className="ambient ambient-one" /><div className="ambient ambient-two" />
      <aside className={`sidebar ${mobileNav ? 'sidebar-open' : ''}`}>
        <div className="brand-lockup">
          <div className="brand-mark"><span>c</span><i /></div>
          <div><div className="brand-name">complens<span>.</span></div><div className="brand-sub">INDIA COMPENSATION INTELLIGENCE</div></div>
          <button className="mobile-close" onClick={() => setMobileNav(false)} aria-label="Close navigation"><X size={18} /></button>
        </div>
        <div className="workspace-pill"><span className="workspace-dot" /> PERSONAL WORKSPACE <ChevronDown size={13} /></div>
        <div className="nav-label">WORKSPACE</div>
        <nav className="main-nav">
          {nav.map(item => {
            const Icon = item.icon
            return <button key={item.id} onClick={() => { setTab(item.id); setMobileNav(false) }} className={`nav-item ${tab === item.id ? 'active' : ''}`}>
              <Icon size={17} strokeWidth={1.8} /><span>{item.label}</span>{tab === item.id && <span className="nav-active-dot" />}
            </button>
          })}
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-callout"><div className="callout-icon"><Sparkles size={16} /></div><div><strong>Built for India.</strong><p>Local market signals. Indian payroll logic.</p></div></div>
          <div className="sidebar-status"><span className={`status-pulse ${health?.model_ready ? 'ready' : ''}`} />
            <div><strong>{health?.model_ready ? 'ML engine online' : 'Model setup required'}</strong><small>{health?.model_ready ? 'CatBoost inference ready' : 'Train on the licensed dataset'}</small></div>
          </div>
          <div className="sidebar-footer"><span>COMPLENS AI · 1.0.0</span><span>MADE FOR INDIA <span className="flag">🇮🇳</span></span></div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left"><button className="mobile-menu" onClick={() => setMobileNav(true)} aria-label="Open navigation"><Menu size={19} /></button><div className="breadcrumb">Workspace <span>/</span> <strong>{nav.find(item => item.id === tab)?.label}</strong></div></div>
          <div className="topbar-right"><div className="live-indicator"><span className={`status-pulse ${health?.model_ready ? 'ready' : ''}`} />{health?.model_ready ? 'MODEL ONLINE' : 'MODEL NOT TRAINED'}</div><div className="avatar">IN</div></div>
        </header>

        <AnimatePresence mode="wait">
          {tab === 'predict' && <motion.div key="predict" className="page" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: .22 }}>
            <div className="page-heading"><div><div className="eyebrow"><span className="eyebrow-line" /> COMPENSATION INTELLIGENCE</div><h1>Know your <em>market worth.</em></h1><p className="page-description">An evidence-led salary benchmark for the Indian job market. Your next move starts with knowing the numbers.</p></div><div className="heading-chip"><Sparkles size={14} /> BUILT ON REAL JOB DATA</div></div>
            <div className="hero-metrics">
              <Metric icon={<FileChartColumnIncreasing size={17} />} label="PUBLIC DATA SAMPLE" value="12,958" detail="disclosed-pay postings" />
              <Metric icon={<MapPin size={17} />} label="CITY COVERAGE" value="387" detail="normalised locations" />
              <Metric icon={<BriefcaseBusiness size={17} />} label="ROLE FAMILIES" value="23" detail="across Indian industries" />
              <Metric icon={<Activity size={17} />} label="DATA WINDOW" value="30 months" detail="Jan 2024 — Jun 2026" />
            </div>
            <div className="work-grid">
              <section className="panel profile-panel">
                <div className="panel-top"><div><span className="section-kicker">01 / YOUR PROFILE</span><h2>Build your profile</h2><p>Tell us about the role you want to benchmark.</p></div><div className="step-count">STEP <b>01</b><span> / 01</span></div></div>
                <div className="form-grid">
                  <Field label="JOB TITLE" hint="Use the title recruiters list on job postings."><input value={profile.job_title} onChange={e => updateProfile('job_title', e.target.value)} placeholder="e.g. Senior Data Engineer" /></Field>
                  <Field label="ROLE FAMILY"><select value={profile.role_family} onChange={e => updateProfile('role_family', e.target.value)}>{(uiOptions.role_families?.length ? uiOptions.role_families.map(value => [value, value.replaceAll('-', ' ')]) : ROLE_OPTIONS).map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></Field>
                  <Field label="SENIORITY LEVEL"><select value={profile.seniority} onChange={e => updateProfile('seniority', e.target.value)}>{SENIORITY.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></Field>
                  <Field label="TOTAL EXPERIENCE"><select value={profile.experience_band} onChange={e => updateProfile('experience_band', e.target.value)}>{[...EXPERIENCE, ['Not stated', 'Not stated']].map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></Field>
                  <Field label="WORK LOCATION"><select value={profile.city} onChange={e => updateProfile('city', e.target.value)}>{(uiOptions.cities?.length ? uiOptions.cities : CITIES).map(city => <option key={city}>{city}</option>)}</select><span className="field-icon"><MapPin size={14} /></span></Field>
                  <Field label="INDUSTRY"><select value={profile.industry_category} onChange={e => updateProfile('industry_category', e.target.value)}>{(uiOptions.industries?.length ? uiOptions.industries : INDUSTRIES).map(industry => <option key={industry}>{industry}</option>)}</select></Field>
                  <Field label="COMPANY (OPTIONAL)" full hint="Company is used only as a benchmark category when supplied."><input value={profile.company || ''} onChange={e => updateProfile('company', e.target.value)} placeholder="e.g. Product company, employer name…" /></Field>
                </div>
                <div className="form-footnote"><ShieldCheck size={15} /><span>No age, gender or other sensitive personal attributes are used by this estimator.</span></div>
                <button className="primary-button" onClick={doPredict} disabled={busy || !health?.model_ready}><span>{busy ? 'RUNNING MODEL…' : 'GENERATE SALARY INTELLIGENCE'}</span>{busy ? <RefreshCw className="spin" size={17} /> : <ArrowRight size={17} />}</button>
                {!health?.model_ready && <div className="model-notice"><div className="notice-icon"><Cpu size={16} /></div><div><strong>One-time model training required</strong><p>The application is assembled. Download the licensed dataset and run the training command in the project README to activate real-data predictions.</p></div></div>}
              </section>
              <section className="result-column">
                <div className={`panel result-panel ${prediction ? 'has-result' : ''}`}>
                  <div className="result-heading"><div><span className="section-kicker">02 / YOUR ESTIMATE</span><h2>Salary intelligence</h2></div><div className="radar-icon"><Activity size={19} /></div></div>
                  {prediction ? <div className="prediction-result">
                    <div className="result-label">ESTIMATED ANNUAL ADVERTISED PAY</div><div className="result-value">{lakhs(prediction.annual_midpoint_inr)}<span> / year</span></div>
                    <div className="monthly-value">{money(prediction.monthly_midpoint_inr)} <span>estimated monthly equivalent</span></div>
                    <div className="range-block"><div className="range-top"><span>MODELLED RANGE</span><span>{money(prediction.annual_low_inr)} — {money(prediction.annual_high_inr)}</span></div><div className="range-track"><div className="range-fill" /></div><div className="range-ends"><span>LOWER ESTIMATE</span><span>UPPER ESTIMATE</span></div></div>
                    <div className="result-meta"><span className="result-tag"><span className="mini-dot" />{prediction.confidence_label}</span><span>DATA THROUGH {prediction.data_cutoff}</span></div>
                    {explanation && <div className="shap-panel"><div className="shap-heading"><span>WHY THIS ESTIMATE?</span><small>LOCAL SHAP · LOG SCALE</small></div>{explanation.contributions.slice(0, 5).map(item => <div className="shap-row" key={item.feature}><div className="shap-label"><strong>{item.feature.replaceAll('_', ' ')}</strong><span>{item.value}</span></div><div className="shap-track"><div className={item.impact_log >= 0 ? 'shap-positive' : 'shap-negative'} style={{ width: `${Math.min(100, Math.abs(item.impact_log) * 180)}%` }} /></div><small className={item.impact_log >= 0 ? 'positive-text' : 'negative-text'}>{item.impact_log >= 0 ? '↑' : '↓'} {Math.abs(item.impact_log).toFixed(3)}</small></div>)}<p>{explanation.note}</p></div>}
                    <div className="caveat-list">{prediction.caveats.slice(0, 2).map((caveat, i) => <p key={i}><CircleHelp size={13} />{caveat}</p>)}</div>
                  </div> : <div className="empty-result"><div className="empty-orbit orbit-a" /><div className="empty-orbit orbit-b" /><div className="empty-visual"><BadgeIndianRupee size={29} /></div><h3>Your next number starts here.</h3><p>Complete your work profile and run the model to see a salary midpoint, a prediction range and a transparent explanation.</p><div className="empty-feature"><span><Check size={13} /> Salary range</span><span><Check size={13} /> Market context</span><span><Check size={13} /> Model explainability</span></div></div>}
                </div>
                {notice && <div className="error-notice"><CircleHelp size={16} /><span>{notice}</span></div>}
                <div className="panel confidence-panel"><div className="confidence-icon"><ShieldCheck size={17} /></div><div><strong>Transparency over false precision</strong><p>Every estimate includes a modelled range and the known limits of the source data. No “guaranteed salary” claims.</p></div></div>
              </section>
            </div>
            <div className="bottom-note"><span><Zap size={14} /> INSIGHT ENGINE</span><p>Advertised pay is not the same as realised employee compensation. Use the CTC calculator for a separate take-home estimate.</p><button onClick={() => setTab('payroll')}>Explore payroll <ArrowRight size={14} /></button></div>
          </motion.div>}

          {tab === 'market' && <motion.div key="market" className="page" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }}>
            <div className="page-heading"><div><div className="eyebrow"><span className="eyebrow-line" /> INDIA LABOUR MARKET</div><h1>Market <em>intelligence.</em></h1><p className="page-description">Explore the salary landscape behind the estimator, with source-aware statistics and clear coverage limits.</p></div><div className="heading-chip"><BarChart3 size={14} /> BENCHMARK EXPLORER</div></div>
            {market?.available ? <>
              <div className="hero-metrics"><Metric icon={<FileChartColumnIncreasing size={17} />} label="CLEAN RECORDS" value={market.rows.toLocaleString('en-IN')} detail="after validation" /><Metric icon={<BadgeIndianRupee size={17} />} label="MEDIAN POSTED PAY" value={lakhs(market.salary_median_inr)} detail="annual midpoint" /><Metric icon={<ArrowDownRight size={17} />} label="25TH PERCENTILE" value={lakhs(market.salary_p25_inr)} detail="annual midpoint" /><Metric icon={<ArrowUpRight size={17} />} label="75TH PERCENTILE" value={lakhs(market.salary_p75_inr)} detail="annual midpoint" /></div>
              <div className="panel market-panel"><div className="panel-top"><div><span className="section-kicker">CITY PULSE</span><h2>Where postings disclose pay</h2><p>Median advertised salary by city, among the most represented locations in this sample.</p></div></div><div className="chart-wrap"><ResponsiveContainer width="100%" height={330}><BarChart data={market.city_sample} margin={{ top: 15, right: 20, left: 0, bottom: 55 }}><CartesianGrid strokeDasharray="3 3" stroke="#20283b" vertical={false} /><XAxis dataKey="city" angle={-28} textAnchor="end" interval={0} tick={{ fill: '#8f9bb5', fontSize: 11 }} axisLine={false} tickLine={false} /><YAxis tickFormatter={v => `${(v / 100000).toFixed(0)}L`} tick={{ fill: '#8f9bb5', fontSize: 11 }} axisLine={false} tickLine={false} /><Tooltip formatter={(v) => money(Number(v))} contentStyle={{ background: '#111a2b', border: '1px solid #29364d', borderRadius: 10, color: '#f2f5ff' }} /><Bar dataKey="median" name="Median posted pay" radius={[6, 6, 0, 0]} fill="#8b7cff" /></BarChart></ResponsiveContainer></div></div>
              <div className="panel market-panel"><div className="panel-top"><div><span className="section-kicker">ROLE MIX</span><h2>Salary-disclosing role families</h2></div></div><div className="role-bars">{market.role_family.sort((a: any, b: any) => b.count - a.count).slice(0, 9).map((item: any, index: number) => <div className="role-row" key={item.role_family}><span>{item.role_family.replaceAll('-', ' ')}</span><div className="role-track"><div style={{ width: `${100 * item.count / Math.max(...market.role_family.map((r: any) => r.count))}%` }} /></div><strong>{item.count.toLocaleString('en-IN')}</strong></div>)}</div></div>
            </> : <div className="panel empty-market"><div className="empty-visual"><BarChart3 size={28} /></div><h2>Market data unlocks after ingestion.</h2><p>Download and validate the public sample, then run the training workflow. This page will display dataset-derived distributions instead of invented market numbers.</p><div className="source-chip">SOURCE: HUGGING FACE · INDIA SALARY DATA 2026</div></div>}
            <div className="bottom-note"><span><ShieldCheck size={14} /> SOURCE BIAS</span><p>Employers that publish pay are over-represented. Large Indian IT services employers are under-represented in the source release.</p><button onClick={() => setTab('methodology')}>Read methodology <ArrowRight size={14} /></button></div>
          </motion.div>}

          {tab === 'payroll' && <motion.div key="payroll" className="page" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }}>
            <div className="page-heading"><div><div className="eyebrow"><span className="eyebrow-line" /> INDIAN PAYROLL ESTIMATOR</div><h1>CTC is not <em>in-hand.</em></h1><p className="page-description">Break down an Indian offer into estimated monthly cash, employee PF, employer contributions, gratuity and income tax.</p></div><div className="heading-chip"><Landmark size={14} /> TAX YEAR 2026–27</div></div>
            <div className="payroll-grid">
              <section className="panel payroll-form"><div className="panel-top"><div><span className="section-kicker">01 / OFFER DETAILS</span><h2>Configure your CTC</h2><p>Adjust the salary structure assumptions to match the offer letter.</p></div></div>
                <Field label="ANNUAL CTC (₹)"><div className="input-prefix"><span>₹</span><input type="number" min="100000" step="50000" value={payrollInput.annual_ctc} onChange={e => updatePayroll('annual_ctc', Number(e.target.value))} /></div></Field>
                <div className="slider-field"><div className="slider-head"><label>VARIABLE PAY</label><strong>{payrollInput.variable_pay_pct}%</strong></div><input type="range" min="0" max="50" step="1" value={payrollInput.variable_pay_pct} onChange={e => updatePayroll('variable_pay_pct', Number(e.target.value))} /><div className="slider-foot"><span>0% fixed</span><span>50% variable</span></div></div>
                <div className="slider-field"><div className="slider-head"><label>BASIC AS % OF FIXED GROSS</label><strong>{payrollInput.basic_pct_of_fixed}%</strong></div><input type="range" min="20" max="60" step="1" value={payrollInput.basic_pct_of_fixed} onChange={e => updatePayroll('basic_pct_of_fixed', Number(e.target.value))} /><div className="slider-foot"><span>20%</span><span>60%</span></div></div>
                <div className="slider-field"><div className="slider-head"><label>HRA AS % OF BASIC</label><strong>{payrollInput.hra_pct_of_basic}%</strong></div><input type="range" min="0" max="100" step="5" value={payrollInput.hra_pct_of_basic} onChange={e => updatePayroll('hra_pct_of_basic', Number(e.target.value))} /><div className="slider-foot"><span>0%</span><span>100%</span></div></div>
                <Field label="PF CONTRIBUTION BASIS"><select value={payrollInput.pf_mode} onChange={e => updatePayroll('pf_mode', e.target.value as PayrollInput['pf_mode'])}><option value="statutory_cap">12% on statutory wage ceiling assumption</option><option value="full_basic">12% on full basic salary</option><option value="none">No PF deduction</option></select></Field>
                <Field label="ANNUAL PROFESSIONAL TAX (₹)" hint="Enter your state / employer-specific annual amount."><input type="number" min="0" step="200" value={payrollInput.professional_tax_annual} onChange={e => updatePayroll('professional_tax_annual', Number(e.target.value))} /></Field>
                <button className="primary-button" onClick={doPayroll} disabled={busy || payrollInput.annual_ctc <= 0}><span>{busy ? 'CALCULATING…' : 'CALCULATE TAKE-HOME'}</span>{busy ? <RefreshCw className="spin" size={17} /> : <Calculator size={17} />}</button>
                {notice && <div className="error-notice"><CircleHelp size={16} />{notice}</div>}
              </section>
              <section className="result-column payroll-results">
                {payroll ? <>
                  <div className="panel takehome-hero"><span className="section-kicker">ESTIMATED MONTHLY TAKE-HOME</span><div className="takehome-number">{money(payroll.monthly_take_home)}</div><div className="takehome-sub">Based on the New Tax Regime · {payroll.tax_year}</div><div className="takehome-foot"><div><span>Annual net cash*</span><strong>{money(payroll.annual_take_home)}</strong></div><div><span>Effective tax rate</span><strong>{payroll.effective_tax_rate_pct}%</strong></div></div></div>
                  <div className="panel breakdown-panel"><div className="panel-top"><div><span className="section-kicker">02 / SALARY ANATOMY</span><h2>Where your CTC goes</h2></div></div><div className="breakdown-chart"><div className="donut-chart"><ResponsiveContainer width="100%" height={220}><PieChart><Pie data={[{ name: 'Fixed gross', value: payroll.annual_fixed_gross }, { name: 'Variable', value: payroll.variable_pay }, { name: 'Employer PF', value: payroll.employer_pf }, { name: 'Gratuity', value: payroll.gratuity_provision }]} dataKey="value" nameKey="name" innerRadius={65} outerRadius={92} paddingAngle={3}><Cell fill="#8c7cff" /><Cell fill="#54c8a1" /><Cell fill="#ffba68" /><Cell fill="#4d90e8" /></Pie><Tooltip formatter={(v) => money(Number(v))} contentStyle={{ background: '#111a2b', border: '1px solid #29364d', borderRadius: 10 }} /></PieChart></ResponsiveContainer><div className="donut-center"><strong>{lakhs(payroll.annual_ctc)}</strong><small>ANNUAL CTC</small></div></div><div className="breakdown-legend"><BreakRow color="#8c7cff" label="Fixed gross" value={payroll.annual_fixed_gross} /><BreakRow color="#54c8a1" label="Variable pay" value={payroll.variable_pay} /><BreakRow color="#ffba68" label="Employer PF" value={payroll.employer_pf} /><BreakRow color="#4d90e8" label="Gratuity provision" value={payroll.gratuity_provision} /></div></div>
                    <div className="deduction-table"><div className="deduction-row"><span>Basic salary (annual)</span><strong>{money(payroll.basic_annual)}</strong></div><div className="deduction-row"><span>Employer EPF / EPS split</span><strong>{money(payroll.employer_epf)} / {money(payroll.employer_eps)}</strong></div><div className="deduction-row"><span>HRA component</span><strong>{money(payroll.hra_annual)}</strong></div><div className="deduction-row"><span>Special allowance</span><strong>{money(payroll.special_allowance_annual)}</strong></div><div className="deduction-row negative"><span>Employee PF</span><strong>− {money(payroll.employee_pf)}</strong></div><div className="deduction-row negative"><span>Professional tax</span><strong>− {money(payroll.professional_tax)}</strong></div><div className="deduction-row negative"><span>Estimated income tax</span><strong>− {money(payroll.estimated_tax)}</strong></div><div className="deduction-row total"><span>Annual cash after deductions*</span><strong>{money(payroll.annual_take_home)}</strong></div></div>
                    <div className="assumptions"><strong>Important assumptions</strong>{payroll.assumptions.map((item, i) => <p key={i}><span>{i + 1}</span>{item}</p>)}</div>
                  </div>
                </> : <div className="panel empty-payroll"><div className="empty-visual"><Wallet size={28} /></div><h2>Your in-hand, decoded.</h2><p>Set the CTC and structure assumptions, then calculate a transparent estimate for tax, PF, gratuity and monthly cash.</p><div className="payroll-mini-stat"><span>NEW TAX REGIME</span><strong>2026–27</strong></div></div>}
              </section>
            </div>
            <div className="bottom-note"><span><CircleHelp size={14} /> READ THE FINE PRINT</span><p>*Annual net cash assumes full variable payout; monthly in-hand excludes the variable component until it is paid. Not a payroll slip or tax filing computation.</p><button onClick={() => setTab('methodology')}>View assumptions <ArrowRight size={14} /></button></div>
          </motion.div>}

          {tab === 'methodology' && <motion.div key="methodology" className="page" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }}>
            <div className="page-heading"><div><div className="eyebrow"><span className="eyebrow-line" /> TRUST, DATA & GOVERNANCE</div><h1>Good models start with <em>honest data.</em></h1><p className="page-description">A production-minded view of what the model knows, how it learns and where it should not be trusted.</p></div><div className="heading-chip"><ShieldCheck size={14} /> MODEL CARD</div></div>
            {metadata?.metrics?.holdout && <section className="panel metrics-panel"><div className="panel-top"><div><span className="section-kicker">TRAINING RUN · COMPANY-HELD-OUT</span><h2>Measured model performance</h2><p>Metrics populated from the latest local training artifact. They are not hard-coded demo scores.</p></div><div className="heading-chip"><Activity size={13} /> EVALUATED</div></div><div className="metrics-grid"><Metric icon={<FileChartColumnIncreasing size={17} />} label="TEST MAE" value={lakhs(metadata.metrics.holdout.mae_inr)} detail="mean absolute error" /><Metric icon={<Gauge size={17} />} label="TEST RMSE" value={lakhs(metadata.metrics.holdout.rmse_inr)} detail="root mean squared error" /><Metric icon={<Activity size={17} />} label="R² SCORE" value={Number(metadata.metrics.holdout.r2).toFixed(3)} detail="company-held-out test" /><Metric icon={<ShieldCheck size={17} />} label="80% BAND COVERAGE" value={`${(metadata.metrics.holdout.interval_80_coverage * 100).toFixed(1)}%`} detail="q10–q90 empirical coverage" /></div><div className="metric-provenance">{metadata.metrics.dataset_rows_after_cleaning?.toLocaleString('en-IN')} clean rows · {metadata.metrics.holdout_rows?.toLocaleString('en-IN')} held-out rows · data checksum {String(metadata.metrics.dataset_sha256 || '').slice(0, 14)}…</div></section>}
            <div className="method-grid"><section className="panel method-card"><div className="method-icon violet"><DatabaseIcon /></div><span className="section-kicker">DATASET OF RECORD</span><h2>India Salary Data 2026</h2><p>Fliar Research's public sample contains 12,958 salary-disclosing job postings from India, with annual INR salary midpoints, roles, seniority, experience bands, city and industry.</p><div className="method-stat-row"><div><strong>12,958</strong><span>sample rows</span></div><div><strong>49,355</strong><span>full release rows</span></div></div><a className="text-link" href="https://huggingface.co/datasets/HarshitKZ/india-salary-benchmarks-2026" target="_blank" rel="noreferrer">Open dataset card <ArrowUpRight size={14} /></a></section>
              <section className="panel method-card"><div className="method-icon green"><Cpu size={19} /></div><span className="section-kicker">MODELLING STRATEGY</span><h2>Native categorical boosting</h2><p>CatBoost quantile regressors estimate a central salary and lower / upper uncertainty bounds. Company-group holdout reduces employer memorisation in evaluation.</p><div className="method-list"><span><Check size={14} /> Group-held-out validation</span><span><Check size={14} /> Log-transformed annual INR target</span><span><Check size={14} /> q10 / q50 / q90 model ensemble</span><span><Check size={14} /> SHAP local explanations</span></div></section>
              <section className="panel method-card wide"><div className="method-icon orange"><ShieldCheck size={19} /></div><span className="section-kicker">WHAT IS NOT MODELLED</span><h2>We don't fill data gaps with made-up features.</h2><div className="not-modelled-grid"><div><strong>Education & skills</strong><p>Not included in the public sample schema; not treated as observed features.</p></div><div><strong>Age, gender & identity</strong><p>Excluded from the estimator to avoid sensitive-feature inference and unsupported claims.</p></div><div><strong>Realised payroll</strong><p>The target is advertised posting midpoint, not actual paid basic salary, CTC or in-hand income.</p></div><div><strong>Benefits & equity</strong><p>ESOPs, joining bonuses, insurance, allowances and variable payout are not observed.</p></div></div></section>
              <section className="panel method-card wide"><div className="method-icon blue"><Landmark size={19} /></div><span className="section-kicker">INDIAN PAYROLL LAYER</span><h2>Rules-based, separate from the ML model.</h2><p>The CTC calculator uses the new-regime tax slab structure, standard deduction, a PF contribution assumption and a gratuity provision estimate. It makes assumptions visible rather than learning payroll deductions from job ads.</p><div className="source-links"><a href="https://www.incometaxindia.gov.in/documents/20117/15766092/FAQs-Budget-2026.pdf" target="_blank" rel="noreferrer">Income Tax Department · Budget 2026 FAQs <ArrowUpRight size={13} /></a><a href="https://pdunass.epfo.gov.in/wp-content/uploads/pdunass-documents/research/e-resources/labour-codes/schemes-2026/epf-scheme-2026.pdf" target="_blank" rel="noreferrer">EPF Scheme 2026 · contribution provisions <ArrowUpRight size={13} /></a><a href="https://www.indiacode.nic.in/bitstream/123456789/1703/1/A1972-39.pdf" target="_blank" rel="noreferrer">India Code · Payment of Gratuity Act <ArrowUpRight size={13} /></a></div></section>
            </div>
            <div className="bottom-note"><span><BadgeIndianRupee size={14} /> LICENSE & USE</span><p>The public sample is CC BY-NC 4.0. This project is for research / portfolio use; do not use this dataset or a model trained on it commercially without separate permission.</p><button onClick={() => setTab('predict')}>Back to salary lab <ArrowRight size={14} /></button></div>
          </motion.div>}
        </AnimatePresence>
        <footer className="main-footer"><span>© 2026 COMPLENS INDIA</span><span>BENCHMARK THE MARKET. UNDERSTAND THE PAYSLIP.</span><span>DATA ENDS JUN 2026</span></footer>
      </main>
    </div>
  )
}

function Metric({ icon, label, value, detail }: { icon: ReactNode; label: string; value: string; detail: string }) {
  return <div className="metric-card"><div className="metric-icon">{icon}</div><div className="metric-label">{label}</div><div className="metric-value">{value}</div><div className="metric-detail">{detail}</div></div>
}
function Field({ label, children, hint, full }: { label: string; children: ReactNode; hint?: string; full?: boolean }) {
  return <label className={`field ${full ? 'field-full' : ''}`}><span className="field-label">{label}</span><div className="field-control">{children}</div>{hint && <span className="field-hint">{hint}</span>}</label>
}
function BreakRow({ color, label, value }: { color: string; label: string; value: number }) {
  return <div className="legend-row"><span className="legend-swatch" style={{ background: color }} /><span>{label}</span><strong>{money(value)}</strong></div>
}
function DatabaseIcon() { return <FileChartColumnIncreasing size={19} /> }

export default App
