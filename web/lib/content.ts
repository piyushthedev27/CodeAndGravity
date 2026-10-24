import type { Video } from './videos';

// Real, per-kind explanations (answer first, then detail). Numbers come from each video's own spec params.
export type Copy = { answer: string; how: string; faq: { q: string; a: string }[] };
const num = (v: unknown, d: number) => (typeof v === 'number' ? v : d);
const COMMON = [
  { q: 'Is this real physics or an animation?', a: 'It is a physics simulation. Collisions are computed 60 times per second from gravity, velocity and bounce rules, then drawn. Nothing is hand-animated.' },
  { q: 'Will it look the same every time?', a: 'Yes. Each video uses a fixed random seed, so the same run plays identically every time, on this site and in the video.' },
];

export function copyFor(v: Video): Copy {
  const p = v.params;
  switch (v.kind) {
    case 'escape': {
      const n = num(p.rings, 5);
      return {
        answer: `One ball bounces inside ${n} spinning rings. It escapes a ring only when that ring's gap lines up with the ball, and then the ring shatters.`,
        how: `Each ring has a gap and spins at its own speed, so the gaps rarely line up. The ball bounces off the inner ring until it slips through, then the next ring becomes the new wall. Every bounce plays the next note of Ode to Joy, so the video has a melody that follows the physics. When the last ring breaks, the rings re-form and the video loops.`,
        faq: [{ q: `How long does it take the ball to escape all ${n} rings?`, a: `With this seed it takes about ${Math.round(v.duration - 4)} seconds. A different seed gives a different time, because the gaps line up at different moments.` },
          { q: 'Why do the rings get harder to escape?', a: 'The outer rings have smaller gaps and spin faster, so the ball has to wait longer for a gap that fits.' }, ...COMMON],
      };
    }
    case 'swarm': {
      const k = num(p.spawn, 2), t = num(p.target, 40);
      return {
        answer: `Every ball that escapes the ring is replaced by ${k} new balls, so the number of balls snowballs until there are ${t} inside.`,
        how: `One ring with a rotating gap holds the balls. Each escape adds ${k} new balls, so growth speeds up: more balls means more chances to find the gap. The balls also collide with each other. The video ends when ${t} balls are inside, then resets to loop.`,
        faq: [{ q: 'Why does the ball count grow faster over time?', a: `Each escape adds ${k} balls and removes one, and more balls hit the gap more often, so the growth feeds itself.` }, ...COMMON],
      };
    }
    case 'plinko':
      return {
        answer: 'Plinko balls form a bell curve because each peg is a left-or-right choice, and many small choices add up to a normal distribution.',
        how: 'Balls drop through a triangle of pegs. At every peg the ball goes left or right, and the bin it lands in depends on how many rights it got. Middle bins are reached by many more paths than the edges, so the pile grows into a bell curve. The same idea is called a Galton board.',
        faq: [{ q: 'Why is the pile in the middle taller?', a: 'There are many more left/right paths that end near the middle than paths that end at an edge. This is the binomial distribution, which approaches a bell curve.' },
          { q: 'What is a Galton board?', a: 'A board of pegs invented by Francis Galton to show how random choices produce a normal distribution. Plinko is the game-show version.' }, ...COMMON],
      };
    case 'multiplier': {
      const g = (p.gates as unknown as { mult: number }[]) ?? [], n = num(p.start, 10), f = g.reduce((a, x) => a * x.mult, 1), list = g.map(x => `x${x.mult}`).join(', ');
      return {
        answer: `${n} balls fall through ${g.length} gates that multiply every ball by ${list.replace(/x/g, '')}, so ${n} balls become ${n * f}.`,
        how: `The balls drop through a field of pegs like plinko. Each gate is a line across the board: every ball that crosses it splits into extra balls, so the count is multiplied. The gates multiply by ${list.replace(/x/g, '')}, which is ${f} balls for every starting ball. ${n} starting balls therefore end as ${n * f}. The video ends when all of them have landed, then it loops.`,
        faq: [{ q: `How many balls end up at the bottom?`, a: `${n * f}. Each starting ball is multiplied by every gate, and ${g.map(x => x.mult).join(' x ')} = ${f}.` },
          { q: 'Why does the count grow so fast?', a: 'Gates multiply instead of add. Three gates of 2, 3 and 5 do not add 10 balls, they turn every ball into 30.' }, ...COMMON],
      };
    }
    case 'breaker': {
      const g = num(p.speedGrow, 1.2), s0 = num(p.speed0, 4), L = num(p.layers, 7);
      return {
        answer: `The ball is launched again and again, ${Math.round((g - 1) * 100)}% faster every attempt, until it breaks through ${L} layers of tiles and reaches the glowing core.`,
        how: `${L} rings of coloured tiles guard a core in the middle. Each attempt starts at a higher speed (the first one at ${s0}). A faster ball breaks a wider hole where it hits, and above a certain speed it can punch straight through a layer instead of bouncing off. Damage from earlier attempts stays, so every try starts from a weaker defence. Each hit plays a note, and when the ball touches the core the rings re-form and the video loops.`,
        faq: [{ q: 'Why does it need so many attempts?', a: `At the start the ball is slow and breaks only one tile per hit. Speed grows by ${Math.round((g - 1) * 100)}% per attempt, so it takes about ${Math.ceil(Math.log(34 / s0) / Math.log(g))} attempts before it is fast enough to break through all the layers.` },
          { q: 'Does it always reach the core?', a: 'Yes. The speed keeps rising, so eventually the ball breaks wide enough holes to get through. The seed decides how many attempts it takes.' }, ...COMMON],
      };
    }
    case 'growth': {
      const g = num(p.growth, 1.07);
      return {
        answer: `The ball grows ${Math.round((g - 1) * 100)}% bigger with every bounce until it fills the whole shape.`,
        how: `The ball starts small and bounces inside a circle. Each bounce multiplies its radius by ${g}, so growth is exponential: slow at first, then very fast. When the ball is too big to move, the video ends and loops.`,
        faq: [{ q: 'Why does it seem to speed up at the end?', a: 'Growth compounds. A 7% increase on a bigger ball is a bigger jump, so the last few bounces change the size far more than the first ones.' }, ...COMMON],
      };
    }
    case 'speed': {
      const a = num(p.accel, 1.05), m = num(p.maxSpeed, 32);
      return {
        answer: `The ball gets ${Math.round((a - 1) * 100)}% faster with every bounce, up to a top speed of ${m}.`,
        how: `The ball starts slow inside a circle. Every bounce multiplies its speed by ${a}, so the bounces come faster and faster, and so do the notes. It stops speeding up at the maximum speed and the video loops.`,
        faq: [{ q: 'Is there a speed limit?', a: `Yes. The simulation caps speed at ${m} so collisions stay accurate and the ball never skips through a wall.` }, ...COMMON],
      };
    }
    case 'song': {
      const song = String(p.banner ?? 'a famous melody'), pretty = song.toLowerCase().replace(/\b\w/g, c => c.toUpperCase());
      return {
        answer: `Every bounce of the ball plays one note, in order, of a famous melody. The answer is ${pretty}.`,
        how: `The ball bounces inside a ${p.shape ?? 'shape'} and the notes come from the melody, not from the wall it hits. The backing track plays underneath, so the bounces sound like a person playing the tune. The melody has ${num(p.maxHits, 0)} notes. Try to name it before the ball finishes.`,
        faq: [{ q: 'Why is it hard to recognise?', a: "The rhythm follows when the ball hits a wall, not the song's real rhythm, so you recognise only the order of the notes." }, ...COMMON],
      };
    }
  }
}
