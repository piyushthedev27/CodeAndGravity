import { SITE } from '@/lib/site';
import { getVideos, TOPICS } from '@/lib/videos';

// Plain-text site summary for AI crawlers (llms.txt convention).
export function GET() {
  const body = [
    `# ${SITE.name}`, '', `> ${SITE.tagline} Guess-the-flag videos, colour battles, domino chain reactions, pendulum waves, ball escape challenges, plinko and guess-the-song games.`, '',
    '## Topics', ...TOPICS.map(t => `- [${t.name}](${SITE.url}/topics/${t.slug}): ${t.intro}`), '',
    '## Videos', ...getVideos().map(v => `- [${v.title}](${SITE.url}/videos/${v.slug}): ${v.description}`), '',
  ].join('\n');
  return new Response(body, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
}
