'use client';
import { useEffect, useMemo, useState } from 'react';
import { SimFrame } from '@/components/sim-frame';
import { Slider } from '@/components/ui/slider';

export type PlayVideo = { spec: string; title: string; kind: string; seed: number; params: Record<string, unknown> };
type Ctl = { key: string; label: string; min: number; max: number; step: number; def: number };

// Which numeric engine params each kind exposes as sliders. Defaults mirror the engine's own defaults.
const CTL: Record<string, Ctl[]> = {
  escape: [{ key: 'rings', label: 'Rings', min: 2, max: 10, step: 1, def: 5 }, { key: 'gravity', label: 'Gravity', min: 0.1, max: 0.6, step: 0.02, def: 0.28 }],
  swarm: [{ key: 'spawn', label: 'Balls per escape', min: 1, max: 4, step: 1, def: 2 }, { key: 'gravity', label: 'Gravity', min: 0.1, max: 0.6, step: 0.02, def: 0.25 }],
  plinko: [{ key: 'total', label: 'Balls', min: 50, max: 500, step: 10, def: 300 }, { key: 'gravity', label: 'Gravity', min: 0.15, max: 0.6, step: 0.01, def: 0.32 }],
  multiplier: [{ key: 'start', label: 'Starting balls', min: 3, max: 20, step: 1, def: 10 }, { key: 'gravity', label: 'Gravity', min: 0.15, max: 0.6, step: 0.01, def: 0.32 }],
  breaker: [{ key: 'speed0', label: 'First attempt speed', min: 2, max: 12, step: 1, def: 4 }, { key: 'speedGrow', label: 'Speed growth per attempt', min: 1.05, max: 1.4, step: 0.01, def: 1.2 }],
  ray: [{ key: 'ballSpeed', label: 'Ball speed', min: 4, max: 24, step: 1, def: 9 }],
};
// the bouncing-ball kinds share one slider; kinds without an entry (flags, battles, splitting) only have the seed
const group = (k: string) => (['growth', 'speed', 'song', 'multi', 'flip'].includes(k) ? 'ray' : k);

export function PlayClient({ videos }: { videos: PlayVideo[] }) {
  const [idx, setIdx] = useState(0), [seed, setSeed] = useState(videos[0].seed), [vals, setVals] = useState<Record<string, number>>({});
  const [live, setLive] = useState<Record<string, number>>({}), [copied, setCopied] = useState(false), [ready, setReady] = useState(false);
  const v = videos[idx], ctls = CTL[group(v.kind)] ?? [];
  const defOf = (c: Ctl) => (typeof v.params[c.key] === 'number' ? (v.params[c.key] as number) : c.def);

  useEffect(() => {                                   // read a shared link once on load
    const q = new URLSearchParams(window.location.search), i = videos.findIndex(x => x.spec === q.get('spec'));
    if (i >= 0) { setIdx(i); setSeed(+(q.get('seed') ?? videos[i].seed) || videos[i].seed); }
    try { const o = JSON.parse(q.get('p') ?? '{}'); setVals(o); setLive(o); } catch { /* ignore bad link */ }
    setReady(true);
  }, [videos]);

  const params = useMemo(() => Object.fromEntries(ctls.filter(c => live[c.key] !== undefined).map(c => [c.key, live[c.key]])), [ctls, live]);
  const query = `&seed=${seed}${Object.keys(params).length ? `&params=${encodeURIComponent(JSON.stringify(params))}` : ''}`;
  const share = useMemo(() => `?spec=${v.spec}&seed=${seed}${Object.keys(params).length ? `&p=${encodeURIComponent(JSON.stringify(params))}` : ''}`, [v, seed, params]);
  useEffect(() => { if (ready) window.history.replaceState(null, '', share); }, [share, ready]);

  const pick = (i: number) => { setIdx(i); setSeed(videos[i].seed); setVals({}); setLive({}); };
  const copy = async () => { try { await navigator.clipboard.writeText(window.location.origin + '/play' + share); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch { /* clipboard blocked */ } };

  return (
    <div className="grid gap-10 md:grid-cols-[1fr_340px]">
      <div className="space-y-8">
        <label className="block">
          <span className="font-mono text-xs uppercase tracking-widest text-muted-foreground">Simulation</span>
          <select value={idx} onChange={e => pick(+e.target.value)} className="mt-2 w-full border border-border bg-card px-3 py-3 text-lg">
            {videos.map((x, i) => <option key={x.spec} value={i}>{x.title}</option>)}
          </select>
        </label>

        {ctls.map(c => {
          const val = vals[c.key] ?? defOf(c);
          return (
            <div key={c.key}>
              <div className="mb-3 flex justify-between font-mono text-xs uppercase tracking-widest">
                <span className="text-muted-foreground">{c.label}</span><span className="text-gold">{val}</span>
              </div>
              <Slider min={c.min} max={c.max} step={c.step} value={[val]} aria-label={c.label}
                onValueChange={x => setVals(s => ({ ...s, [c.key]: (Array.isArray(x) ? x[0] : x) as number }))}
                onValueCommitted={x => setLive(s => ({ ...s, [c.key]: (Array.isArray(x) ? x[0] : x) as number }))} />
            </div>
          );
        })}

        <div>
          <div className="mb-2 font-mono text-xs uppercase tracking-widest text-muted-foreground">Seed</div>
          <div className="flex gap-3">
            <input type="number" min={1} value={seed} onChange={e => setSeed(Math.max(1, +e.target.value || 1))} className="w-28 border border-border bg-card px-3 py-2 font-mono" aria-label="Seed" />
            <button onClick={() => setSeed(1 + Math.floor(Math.random() * 999))} className="border border-border px-4 font-mono text-xs uppercase tracking-widest hover:border-mint hover:text-mint">Shuffle</button>
          </div>
          <p className="mt-2 text-sm text-muted-foreground">The seed decides where things start and how the balls launch. Same seed, same run, every time.</p>
        </div>

        <button onClick={copy} className="border border-mint px-4 py-3 font-mono text-xs uppercase tracking-widest text-mint hover:bg-mint hover:text-ink">
          {copied ? 'Link copied ✓' : 'Copy link to this run'}
        </button>
      </div>
      <div className="md:sticky md:top-6 md:self-start">
        <div className="overflow-hidden rounded-sm ring-1 ring-mint/30"><SimFrame spec={v.spec} query={ready ? query : ''} /></div>
      </div>
    </div>
  );
}
