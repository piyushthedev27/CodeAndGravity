import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

// Reads the repo's specs/v1/*.json (single source of truth) at build time. Add a spec -> a page appears.
const ROOT = join(process.cwd(), '..');
export type Kind = 'escape' | 'swarm' | 'plinko' | 'growth' | 'speed' | 'flip' | 'song' | 'multiplier' | 'multi' | 'breaker' | 'picture' | 'battle' | 'split' | 'dominoes' | 'pendulum' | 'basket' | 'mirror' | 'sort' | 'doors' | 'marble' | 'orbit';
export type Video = {
  slug: string; id: string; title: string; kind: Kind; duration: number; spec: string;
  seoTitle: string; description: string; ytId?: string; published?: string; thumb?: string;
  params: Record<string, number | string | number[]>;
};
export type Topic = { slug: string; name: string; accent: string; kinds: Kind[]; seo: string; intro: string };

export const TOPICS: Topic[] = [
  { slug: 'ball-escape', name: 'Ball escape', accent: 'mint', kinds: ['escape', 'swarm'], seo: 'Ball escape simulations: can the ball get out?', intro: 'A ball is trapped inside spinning rings. It escapes only when a gap lines up. Can it get out, and how long does it take?' },
  { slug: 'guess-the-flag-and-picture', name: 'Guess the picture', accent: 'sky', kinds: ['picture'], seo: 'Guess the flag and picture from bouncing balls', intro: 'Bouncing balls light up a hidden flag or picture one square at a time. How early can you guess it?' },
  { slug: 'colour-battles', name: 'Colour battles', accent: 'pink', kinds: ['battle'], seo: 'Colour battle simulations: which team takes over?', intro: 'Coloured balls convert each other when they touch. Pick a team, then watch which colour owns every ball.' },
  { slug: 'dominoes-and-chain-reactions', name: 'Chain reactions', accent: 'gold', kinds: ['dominoes', 'split'], seo: 'Domino chain reaction and splitting ball simulations', intro: 'One small push topples a spiral of growing dominoes, and one giant ball splits again and again.' },
  { slug: 'pendulum-waves-and-geometry', name: 'Waves & maths', accent: 'violet', kinds: ['pendulum', 'mirror', 'basket', 'orbit'], seo: 'Pendulum waves and satisfying maths simulations', intro: 'Pendulum waves, planets that line up, a curved mirror that sends every ball through one point, and basketball shots calculated to all go in.' },
  { slug: 'races', name: 'Pick a winner', accent: 'mint', kinds: ['marble', 'doors', 'sort'], seo: 'Marble races, door picks and sorting races', intro: 'Pick one before it starts: a marble colour, a door or a sorting method. Then watch to see if you were right.' },
  { slug: 'plinko', name: 'Plinko & Galton board', accent: 'sky', kinds: ['plinko'], seo: 'Plinko and Galton board simulations', intro: 'Balls drop through rows of pegs and pile up into a bell curve, the same pattern a Galton board makes.' },
  { slug: 'multiplier-balls', name: 'Multiplier balls', accent: 'violet', kinds: ['multiplier', 'multi'], seo: 'Multiplier ball simulations: watch the balls multiply', intro: 'Balls multiply by falling through gates or by hitting a wall. Watch a handful of balls explode into a crowd.' },
  { slug: 'break-the-core', name: 'Break the core', accent: 'pink', kinds: ['breaker'], seo: 'Break the core: ball vs spinning layers', intro: 'A ball is launched again and again, a little faster every attempt, breaking wider holes in the rings until it finally reaches the core.' },
  { slug: 'guess-the-song', name: 'Guess the song', accent: 'pink', kinds: ['song'], seo: 'Guess the song from a bouncing ball', intro: 'A ball bounces inside a shape and every bounce plays one note of a famous melody. Name the song before the ball finishes.' },
  { slug: 'growing-and-speeding-balls', name: 'Growing & speeding balls', accent: 'gold', kinds: ['growth', 'speed', 'flip'], seo: 'Growing and speeding bouncing ball simulations', intro: 'A bouncing ball that gets bigger, faster or flips gravity with every bounce. How far can it go before something gives?' },
];
export const topicOf = (v: Video) => TOPICS.find(t => t.kinds.includes(v.kind))!;
// Simulations where the seed or a slider changes something. The others follow a fixed formula, so /play does not list them.
export const playable = (v: Video) => !['dominoes', 'pendulum', 'basket', 'mirror', 'orbit'].includes(v.kind);

const KIND: Record<string, Kind> = { rings: 'escape', swarm: 'swarm', breaker: 'breaker', paint: 'picture', teams: 'battle', flagrace: 'battle', split: 'split', dominoes: 'dominoes', pendulum: 'pendulum', basket: 'basket', focus: 'mirror', sort: 'sort', doors: 'doors', marble: 'marble', orbit: 'orbit' };
function kindOf(physics: string, p: Video['params']): Kind {
  if (physics === 'plinko') return 'gates' in p ? 'multiplier' : 'plinko';
  const k = physics !== 'ray' ? KIND[physics] : 'multi' in p ? 'multi' : 'flip' in p ? 'flip' : 'growth' in p ? 'growth' : 'accel' in p ? 'speed' : Array.isArray(p.melody) ? 'song' : undefined;
  if (!k) throw new Error(`No page type for physics "${physics}": add it in web/lib/videos.ts and web/lib/content.ts`);   // fail the build: a guess would put it on the wrong page
  return k;
}
const cleanTitle = (t: string) => t.replace(/\p{Extended_Pictographic}|️/gu, '').replace(/\s*\|\s*Loop Physics #\d+\s*$/, '').replace(/\s+/g, ' ').trim();

export function getVideos(): Video[] {
  const status = JSON.parse(readFileSync(join(ROOT, 'config/status.v1.json'), 'utf-8')) as Record<string, { yt_id?: string; scheduled_at?: string }>;
  const live = (id: string) => { const at = status[id]?.scheduled_at; return !!status[id]?.yt_id && !!at && new Date(at.replace(' ', 'T') + ':00+05:30') <= new Date(Number(process.env.BUILD_TIME)); };
  const videos: Video[] = readdirSync(join(ROOT, 'specs/v1')).filter(f => f.endsWith('.json') && live(f.split('_')[0])).sort().map(f => {
    const s = JSON.parse(readFileSync(join(ROOT, 'specs/v1', f), 'utf-8')), id = f.split('_')[0], name = f.replace('.json', ''), kind = kindOf(s.physics, s.params ?? {});
    const at = status[id]?.scheduled_at, ytId = status[id]?.yt_id;
    // picture pages must not give the answer away in the address (the spec file is named after it)
    const slug = kind === 'picture' ? `mystery-${/flag/i.test(s.meta?.title ?? s.title) ? 'flag' : 'picture'}-${id}` : name.slice(id.length + 1).replace(/_/g, '-');
    return { slug, id, title: s.title, kind, duration: s.duration,
      seoTitle: cleanTitle(s.meta?.title ?? s.title), description: s.meta?.description?.split('\n')[0] ?? '', ytId,
      published: at && `${at.replace(' ', 'T')}:00+05:30`, thumb: ytId && `https://i.ytimg.com/vi/${ytId}/oar2.jpg`, params: s.params ?? {}, spec: `v1/${name}` };
  });
  const same = (t: string) => videos.filter(v => v.seoTitle === t).length > 1;   // two pages must not share a title
  return videos.map(v => (same(v.seoTitle) ? { ...v, seoTitle: `${v.seoTitle} #${Number(v.id)}` } : v));
}
export const newest = (videos: Video[]) => [...videos].sort((a, b) => (b.published ?? '').localeCompare(a.published ?? '') || b.id.localeCompare(a.id));
export const getVideo = (slug: string) => getVideos().find(v => v.slug === slug);
