import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ReferenceLine, ResponsiveContainer } from 'recharts'

const NORMAL = { delay: 0, use: 0, wind: 35, pressure: 4, humidity: 18 }
const STORM = { delay: 5, use: 0, wind: 95, pressure: 14, humidity: 6 }
const CONTROLS = [['delay', 'Convoy delay (days)', 0, 15], ['use', 'Consumption change (%)', -50, 50],
  ['wind', 'Wind (km/h)', 0, 120], ['pressure', 'Pressure drop (hPa)', 0, 20], ['humidity', 'Humidity (%)', 2, 40]]

export default function App() {
  const [params, setParams] = useState(NORMAL)
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [pick, setPick] = useState('water')

  useEffect(() => {
    const ctl = new AbortController()
    const timer = setTimeout(() => {
      fetch('/api/dashboard?' + new URLSearchParams(params), { signal: ctl.signal })
        .then(r => { if (!r.ok) throw new Error(r.status); return r.json() })
        .then(d => { setData(d); setError('') })
        .catch(e => e.name !== 'AbortError' && setError('Could not reach the API. Check that the backend is running, then move a slider to retry.'))
    }, 250)
    return () => { clearTimeout(timer); ctl.abort() }
  }, [params])

  if (!data) return <p className="p-8">{error || 'Loading forecasts…'}</p>
  const r = data.resources[pick]
  const chart = r.stock.map((v, i) => ({ day: i + 1, Scenario: v, Normal: r.baseline[i] }))
  const danger = data.risk > 60

  return (
    <div>
      <header className="text-[#f6ecd8] px-5 py-8 transition-colors" style={{ background: danger ? '#8c3a12' : '#182842' }}>
        <div className="max-w-6xl mx-auto flex flex-wrap justify-between items-end gap-4">
          <div><h1 className="text-4xl">Arrakis Pulse AI</h1><p>Desert resource and survival intelligence. All data is simulated.</p></div>
          <p className="text-xl">Sandstorm risk <strong className="text-4xl">{data.risk}%</strong></p>
        </div>
      </header>
      <main className="max-w-6xl mx-auto p-5 grid gap-8 lg:grid-cols-[260px_1fr]">
        <aside className="space-y-4">
          <h2>What if</h2>
          {CONTROLS.map(([k, label, min, max]) => (
            <label key={k} className="block text-sm">{label}: <b>{params[k]}</b>
              <input type="range" min={min} max={max} value={params[k]} onChange={e => setParams({ ...params, [k]: +e.target.value })} />
            </label>))}
          <button className="w-full bg-[#b84f17] text-white py-2 rounded font-semibold" onClick={() => setParams(STORM)}>Trigger sandstorm</button>
          <button className="w-full border border-[#182842] py-2 rounded" onClick={() => setParams(NORMAL)}>Reset to normal</button>
        </aside>
        <div className="space-y-8 min-w-0">
          {error && <p className="text-red-800">{error}</p>}
          <section className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {Object.entries(data.resources).map(([name, x]) => (
              <button key={name} onClick={() => setPick(name)} aria-pressed={pick === name}
                className={`text-left p-3 border-t-4 bg-[#f8f1e2] ${pick === name ? 'border-[#b84f17]' : 'border-transparent'}`}>
                <span className="capitalize font-semibold">{name}</span>
                <span className={`block text-lg ${x.shortageDay ? 'text-red-800' : 'text-teal-800'}`}>{x.shortageDay ? `Out on day ${x.shortageDay}` : 'Lasts 30+ days'}</span>
              </button>))}
          </section>
          <section>
            <h2 className="capitalize">{pick} stock, next 30 days ({r.unit})</h2>
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={chart}><XAxis dataKey="day" /><YAxis width={60} /><Tooltip /><Legend />
                <ReferenceLine y={r.safety} stroke="#8c3a12" strokeDasharray="4 4" label="Safety stock" />
                <Line dataKey="Normal" stroke="#8a8170" dot={false} />
                <Line dataKey="Scenario" stroke="#b84f17" strokeWidth={3} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </section>
          <section><h2>Recommended actions</h2>
            {data.advice.length === 0 && <p>No shortages forecast. Keep the current allocation.</p>}
            {data.advice.map(a => <div key={a.resource} className="mb-3"><p className="font-semibold">{a.text}</p><p className="text-sm opacity-75">Why: {a.evidence}</p></div>)}
            <p className="text-sm">Advisory only. An operator makes the final decision.</p>
          </section>
          <section><h2>Extraction sites</h2>
            {data.sites.map(s => <div key={s.name} className="flex justify-between border-b border-black/20 py-2"><span>{s.name}</span><span>{s.safeYield} of {s.yield} kg expected</span></div>)}
          </section>
          <section className="overflow-x-auto"><h2>Transactions to review</h2>
            <table className="w-full text-sm text-left">
              <thead><tr><th>ID</th><th>Item</th><th>Quantity</th><th>Operator</th><th>Reason</th></tr></thead>
              <tbody>{data.anomalies.map(t => <tr key={t.id} className="border-t border-black/20"><td className="py-2">{t.id}</td><td>{t.item}</td><td>{t.quantity}</td><td>{t.operator}</td><td>{t.reason}</td></tr>)}</tbody>
            </table>
          </section>
        </div>
      </main>
    </div>
  )
}
