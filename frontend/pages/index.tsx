import { useCallback, useEffect, useState } from 'react';

const STATES = ['REQUESTED', 'LABEL_ISSUED', 'ITEM_RECEIVED', 'REFUND_INITIATED', 'REFUND_COMPLETED'];
const STATE_LABELS: Record<string, string> = {
  REQUESTED: 'Requested',
  LABEL_ISSUED: 'Label Issued',
  ITEM_RECEIVED: 'Item Received',
  REFUND_INITIATED: 'Refund Initiated',
  REFUND_COMPLETED: 'Refund Completed',
};
const REASONS = [
  { value: 'DEFECTIVE', label: 'Defective (full refund)' },
  { value: 'WRONG_ITEM', label: 'Wrong item (full refund)' },
  { value: 'CHANGED_MIND', label: 'Changed mind (10% restocking fee)' },
  { value: 'SIZE_ISSUE', label: 'Size issue (10% restocking fee)' },
];

type Item = {
  id: string; order_id: string; product_name: string; quantity: number;
  unit_price: number; return_id: string | null; return_status: string | null;
};
type Order = { id: string; customer_id: string; order_date: string; total_amount: number; items: Item[] };
type Ret = {
  id: string; order_id: string; order_item_id: string; reason: string; status: string;
  refund_amount: number; created_at: string; updated_at: string;
  events: { from_status: string | null; to_status: string; occurred_at: string }[];
};

const fmtTime = (iso: string) => new Date(iso).toLocaleString();

export default function Home() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [returns, setReturns] = useState<Ret[]>([]);
  const [selected, setSelected] = useState<Ret | null>(null);
  const [itemId, setItemId] = useState('');
  const [reason, setReason] = useState('DEFECTIVE');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async (selectId?: string) => {
    const [o, r] = await Promise.all([
      fetch('/api/orders').then(res => res.json()),
      fetch('/api/returns').then(res => res.json()),
    ]);
    setOrders(o);
    setReturns(r);
    if (selectId) setSelected(r.find((x: Ret) => x.id === selectId) ?? null);
    else setSelected(prev => (prev ? r.find((x: Ret) => x.id === prev.id) ?? null : null));
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  const availableItems = orders.flatMap(o =>
    o.items.filter(i => !i.return_id).map(i => ({ ...i, order_id: o.id }))
  );

  const createReturn = async () => {
    if (!itemId) return;
    setBusy(true); setError('');
    const item = availableItems.find(i => i.id === itemId);
    const res = await fetch('/api/returns', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ order_id: item?.order_id, order_item_id: itemId, reason }),
    });
    const data = await res.json();
    if (res.ok) { setItemId(''); await refresh(data.id); }
    else setError(data.detail ?? 'Request failed');
    setBusy(false);
  };

  const advance = async () => {
    if (!selected) return;
    setBusy(true); setError('');
    const res = await fetch(`/api/returns/${selected.id}/advance`, { method: 'POST' });
    const data = await res.json();
    if (res.ok) await refresh(selected.id);
    else setError(data.detail ?? 'Request failed');
    setBusy(false);
  };

  const stateIdx = selected ? STATES.indexOf(selected.status) : -1;
  const isTerminal = selected?.status === 'REFUND_COMPLETED';

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold mb-2">Returns &amp; Refund Workflow</h1>
        <p className="text-gray-400 mb-8">
          Create a return for any order item, then advance it step by step through the refund pipeline.
        </p>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Left: create + list */}
          <div className="space-y-6">
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
              <h2 className="font-semibold mb-3">New return</h2>
              <label className="block text-sm text-gray-400 mb-1">Order item</label>
              <select value={itemId} onChange={e => setItemId(e.target.value)}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm mb-3">
                <option value="">Select an item…</option>
                {availableItems.map(i => (
                  <option key={i.id} value={i.id}>
                    {i.order_id} · {i.product_name} (${i.unit_price.toFixed(2)})
                  </option>
                ))}
              </select>
              <label className="block text-sm text-gray-400 mb-1">Reason</label>
              <select value={reason} onChange={e => setReason(e.target.value)}
                className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm mb-4">
                {REASONS.map(r => <option key={r.value} value={r.value}>{r.label}</option>)}
              </select>
              <button onClick={createReturn} disabled={busy || !itemId}
                className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 rounded-lg py-2 font-medium">
                Create return
              </button>
              {!selected && error && <p className="text-sm text-red-400 mt-2">{error}</p>}
            </div>

            <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
              <h2 className="font-semibold mb-3">Returns ({returns.length})</h2>
              <div className="space-y-2 max-h-80 overflow-auto">
                {returns.length === 0 && <p className="text-sm text-gray-500">None yet — create one above.</p>}
                {returns.map(r => (
                  <button key={r.id} onClick={() => setSelected(r)}
                    className={`w-full text-left rounded-lg px-3 py-2 border transition-colors ${
                      selected?.id === r.id ? 'border-indigo-500 bg-gray-800' : 'border-gray-800 hover:border-gray-600'
                    }`}>
                    <div className="text-sm font-mono">{r.id}</div>
                    <div className="flex justify-between text-xs text-gray-400 mt-0.5">
                      <span>{STATE_LABELS[r.status]}</span>
                      <span>${r.refund_amount.toFixed(2)}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Right: timeline detail */}
          <div className="lg:col-span-2">
            {!selected ? (
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-10 text-center text-gray-500">
                Select a return to see its pipeline timeline.
              </div>
            ) : (
              <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
                <div className="flex flex-wrap items-start justify-between gap-3 mb-6">
                  <div>
                    <div className="font-mono text-lg">{selected.id}</div>
                    <div className="text-sm text-gray-400">
                      {selected.order_id} · {selected.order_item_id} · reason {selected.reason}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-emerald-400">${selected.refund_amount.toFixed(2)}</div>
                    <div className="text-xs text-gray-500">refund amount</div>
                  </div>
                </div>

                {/* Step timeline */}
                <div className="flex items-center mb-8">
                  {STATES.map((s, i) => (
                    <div key={s} className="flex items-center flex-1 last:flex-none">
                      <div className="flex flex-col items-center">
                        <div className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold border-2 ${
                          i < stateIdx ? 'bg-emerald-600 border-emerald-600 text-white'
                          : i === stateIdx ? (isTerminal ? 'bg-emerald-600 border-emerald-600 text-white' : 'bg-indigo-600 border-indigo-600 text-white')
                          : 'bg-gray-800 border-gray-700 text-gray-500'
                        }`}>
                          {i < stateIdx || (i === stateIdx && isTerminal) ? '✓' : i + 1}
                        </div>
                        <span className={`text-[11px] mt-1.5 whitespace-nowrap ${i <= stateIdx ? 'text-gray-200' : 'text-gray-600'}`}>
                          {STATE_LABELS[s]}
                        </span>
                      </div>
                      {i < STATES.length - 1 && (
                        <div className={`h-0.5 flex-1 mx-2 mb-5 ${i < stateIdx ? 'bg-emerald-600' : 'bg-gray-800'}`} />
                      )}
                    </div>
                  ))}
                </div>

                <div className="flex items-center gap-3 mb-6">
                  <button onClick={advance} disabled={busy || isTerminal}
                    className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 rounded-lg px-5 py-2 font-medium">
                    {isTerminal ? 'Refund completed' : `Advance → ${STATE_LABELS[STATES[stateIdx + 1]] ?? ''}`}
                  </button>
                  {error && <span className="text-sm text-red-400">{error}</span>}
                </div>

                {/* Event log */}
                <h3 className="font-semibold mb-2 text-gray-300">Audit log</h3>
                <div className="space-y-1.5">
                  <div className="flex gap-3 text-sm text-gray-400">
                    <span className="font-mono text-xs text-gray-500 w-44 shrink-0">{fmtTime(selected.created_at)}</span>
                    <span>Return created in <b className="text-gray-200">Requested</b></span>
                  </div>
                  {selected.events.map((e, i) => (
                    <div key={i} className="flex gap-3 text-sm text-gray-400">
                      <span className="font-mono text-xs text-gray-500 w-44 shrink-0">{fmtTime(e.occurred_at)}</span>
                      <span>
                        {e.from_status ? <>{STATE_LABELS[e.from_status]} → </> : null}
                        <b className="text-gray-200">{STATE_LABELS[e.to_status]}</b>
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
