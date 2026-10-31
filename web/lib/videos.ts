import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

// Reads the repo's specs/v1/*.json (single source of truth) at build time. Add a spec -> a page appears.
const ROOT = join(process.cwd(), '..');
export type Kind = 'escape' | 'swarm' | 'plinko' | 'growth' | 'speed' | 'song' | 'multiplier' | 'breaker';
export type Video = {
  slug: string; id: string; title: string; hook?: string; kind: Kind; duration: number; spec: string;
  seoTitle: string; description: string; ytId?: string; date?: string;
  params: Record<string, number | string | number[]>;
};
export type Topic = { slug: string; name: string; accent: string; kinds: Kind[]; intro: string };

export const TOPICS: Topic[] = [
  { slug: 'ball-escape', name: 'Ball escape', accent: 'mint', kinds: ['escape', 'swarm'], intro: 'A ball is trapped inside spinning rings. It escapes only when a gap lines up. Can it get out, and how long does it take?' },
  { slug: 'plinko', name: 'Plinko & Galton board', accent: 'sky', kinds: ['plinko'], intro: 'Balls drop through rows of pegs and pile up into a bell curve, the same pattern a Galton board makes.' },
  { slug: 'multiplier-balls', name: 'Multiplier balls', accent: 'violet', kinds: ['multiplier'], intro: 'Balls fall through gates that multiply them by 2, 3 and 5. Watch a handful of balls explode into hundreds.' },
  { slug: 'break-the-core', name: 'Break the core', accent: 'pink', kinds: ['breaker'], intro: 'A ball is launched again and again, a little faster every attempt, breaking wider holes in the rings until it finally reaches the core.' },
  { slug: 'guess-the-song', name: 'Guess the song', accent: 'pink', kinds: ['song'], intro: 'A ball bounces inside a shape and every bounce plays one note of a famous melody. Name the song before the ball finishes.' },
  { slug: 'growing-and-speeding-balls', name: 'Growing & speeding balls', accent: 'gold', kinds: ['growth', 'speed'], intro: 'A bouncing ball that gets bigger or faster with every bounce. How far can it go before something gives?' },
];
export const topicOf = (v: Video) => TOPICS.find(t => t.kinds.includes(v.kind))!;

function kindOf(physics: string, p: Video['params']): Kind {
  if (physics === 'rings') return 'escape';
  if (physics === 'swarm') return 'swarm';
  if (physics === 'breaker') return 'breaker';
  if (physics === 'plinko') return 'gates' in p ? 'multiplier' : 'plinko';
  return 'growth' in p ? 'growth' : 'accel' in p ? 'speed' : 'song';
}

export function getVideos(): Video[] {
  const status = JSON.parse(readFileSync(join(ROOT, 'config/status.v1.json'), 'utf-8')) as Record<string, { yt_id?: string; scheduled_at?: string }>;
  const live = (id: string) => { const at = status[id]?.scheduled_at; return !!status[id]?.yt_id && !!at && new Date(at.replace(' ', 'T') + ':00+05:30') <= new Date(Number(process.env.BUILD_TIME)); };
  return readdirSync(join(ROOT, 'specs/v1')).filter(f => f.endsWith('.json') && live(f.slice(0, 2))).sort().map(f => {
    const s = JSON.parse(readFileSync(join(ROOT, 'specs/v1', f), 'utf-8')), id = f.slice(0, 2), name = f.replace('.json', '');
    return { slug: name.slice(3).replace(/_/g, '-'), id, title: s.title, hook: s.hook, kind: kindOf(s.physics, s.params), duration: s.duration,
      seoTitle: s.meta?.title ?? s.title, description: s.meta?.description?.split('\n')[0] ?? '', ytId: status[id]?.yt_id,
      date: status[id]?.scheduled_at?.slice(0, 10), params: s.params, spec: `v1/${name}` };
  });
}
export const getVideo = (slug: string) => getVideos().find(v => v.slug === slug);
