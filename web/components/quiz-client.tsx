'use client';
import { useEffect, useRef, useState } from 'react';

export type Song = { spec: string; name: string };
type Round = { song: Song; options: string[] };

const shuffle = <T,>(a: T[]) => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
const makeRounds = (songs: Song[]): Round[] => shuffle(songs).map(song => ({ song, options: shuffle([song.name, ...shuffle(songs.filter(s => s.name !== song.name)).slice(0, 3).map(s => s.name)]) }));

export function QuizClient({ songs }: { songs: Song[] }) {
  const [rounds, setRounds] = useState<Round[]>([]), [i, setI] = useState(-1), [score, setScore] = useState(0);
  const [picked, setPicked] = useState<string | null>(null), [replay, setReplay] = useState(0), [copied, setCopied] = useState(false);
  const frame = useRef<HTMLIFrameElement>(null);
  const round = rounds[i], done = rounds.length > 0 && i >= rounds.length;

  const start = () => { setRounds(makeRounds(songs)); setI(0); setScore(0); setPicked(null); setReplay(0); };
  // The click that starts a round also unlocks sound: same-origin frames share user activation; ask the sim to start audio.
  useEffect(() => { if (round) { const t = setTimeout(() => frame.current?.contentWindow?.postMessage('sound', location.origin), 400); return () => clearTimeout(t); } }, [round, replay]);

  const answer = (o: string) => { if (picked) return; setPicked(o); if (o === round.song.name) setScore(s => s + 1); };
  const next = () => { setI(n => n + 1); setPicked(null); setReplay(0); };
  const text = `I got ${score}/${rounds.length} on the Code and Gravity bouncing-ball Guess the Song quiz. Can you beat me?`;
  const share = async () => {
    const url = window.location.origin + '/guess-the-song';
    try { if (navigator.share) await navigator.share({ text, url }); else { await navigator.clipboard.writeText(`${text} ${url}`); setCopied(true); setTimeout(() => setCopied(false), 1500); } } catch { /* cancelled */ }
  };

  if (i < 0) return (
    <div className="border border-border p-8">
      <p className="text-lg">{songs.length} songs. Each one is played only by a bouncing ball. Pick the right name.</p>
      <button onClick={start} className="mt-6 bg-pink px-6 py-4 font-mono text-sm uppercase tracking-widest text-ink hover:brightness-110">Start the quiz</button>
    </div>
  );

  if (done) return (
    <div className="border border-border p-8 text-center">
      <p className="font-mono text-xs uppercase tracking-[0.25em] text-muted-foreground">Your score</p>
      <p className="font-display text-8xl text-pink">{score}<span className="text-muted-foreground">/{rounds.length}</span></p>
      <p className="mt-2 text-muted-foreground">{score === rounds.length ? 'Perfect. Your ear is sharp.' : score >= rounds.length / 2 ? 'Nice. Try for a perfect run.' : 'Tricky, right? The rhythm follows the bounces, not the song.'}</p>
      <div className="mt-6 flex justify-center gap-3">
        <button onClick={share} className="border border-mint px-5 py-3 font-mono text-xs uppercase tracking-widest text-mint hover:bg-mint hover:text-ink">{copied ? 'Copied ✓' : 'Share score'}</button>
        <button onClick={start} className="border border-border px-5 py-3 font-mono text-xs uppercase tracking-widest hover:border-pink hover:text-pink">Play again</button>
      </div>
    </div>
  );

  return (
    <div className="grid gap-8 md:grid-cols-[1fr_300px]">
      <div>
        <div className="mb-4 flex justify-between font-mono text-xs uppercase tracking-widest text-muted-foreground">
          <span>Round {i + 1} / {rounds.length}</span><span className="text-gold">Score {score}</span>
        </div>
        <h2 className="font-display text-4xl uppercase">What song is this?</h2>
        <div className="mt-6 grid gap-3" role="group" aria-label="Answers">
          {round.options.map(o => {
            const right = o === round.song.name, state = !picked ? 'border-border hover:border-pink' : right ? 'border-mint text-mint' : o === picked ? 'border-destructive text-destructive' : 'border-border opacity-50';
            return <button key={o} disabled={!!picked} onClick={() => answer(o)} className={`border px-4 py-4 text-left text-lg ${state}`}>{o}</button>;
          })}
        </div>
        <div className="mt-6 flex items-center gap-4">
          <button onClick={() => setReplay(r => r + 1)} className="font-mono text-xs uppercase tracking-widest text-muted-foreground hover:text-pink">↻ Replay</button>
          {picked && <button onClick={next} className="bg-pink px-5 py-3 font-mono text-xs uppercase tracking-widest text-ink">{i + 1 === rounds.length ? 'See score' : 'Next song →'}</button>}
        </div>
        <p aria-live="polite" className="mt-4 text-lg">{picked && (picked === round.song.name ? 'Correct!' : `Not quite. It was ${round.song.name}.`)}</p>
      </div>
      <div className="mx-auto w-full max-w-[300px] overflow-hidden rounded-sm ring-1 ring-pink/40">
        <div className="relative aspect-9/16 bg-ink">
          <iframe ref={frame} key={`${i}-${replay}`} allow="autoplay" src={`/sim/embed.html?spec=${round.song.spec}`} title="Bouncing ball playing a melody" className="absolute inset-0 h-full w-full border-0" />
        </div>
      </div>
    </div>
  );
}
