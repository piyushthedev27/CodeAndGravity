import { SITE } from '@/lib/site';
import { getVideos, TOPICS } from '@/lib/videos';

// Plain-text site summary for AI crawlers (llms.txt convention).
export function GET() {
  const body = [
    `# ${SITE.name}`, '', `> ${SITE.tagline} Ball escape challenges, plinko and Galton board, growing and speeding balls, and guess-the-song games. Every simulation is playable.`, '',
    '## Topics', ...TOPICS.map(t => `- [${t.name}](${SITE.url}/topics/${t.slug}): ${t.intro}`), '',
    '## Videos', ...getVideos().map(v => `- [${v.title}](${SITE.url}/videos/${v.slug}): ${v.description}`), '',
  ].join('\n');
  return new Response(body, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
}
