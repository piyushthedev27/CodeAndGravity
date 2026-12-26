import type { Video } from './videos';

// Real, per-kind explanations (answer first, then detail). Numbers come from each video's own spec params.
// `secret` is the answer of a guessing video: pages show it only when the reader asks, and it never goes into titles, descriptions or structured data.
export type Copy = { answer: string; how: string; faq: { q: string; a: string }[]; secret?: string };
const num = (v: unknown, d: number) => (typeof v === 'number' ? v : d);
export const pretty = (s: string) => s.toLowerCase().replace(/\b\w/g, c => c.toUpperCase()).replace(/ (In|Of|The)\b/g, m => m.toLowerCase());
const SAME = { q: 'Will it look the same every time?', a: 'Yes. Each video uses a fixed random seed, so the same run plays identically every time, on this site and in the video.' };
const COMMON = [
  { q: 'Is this real physics or an animation?', a: 'It is a physics simulation. Collisions are computed 60 times per second from gravity, velocity and bounce rules, then drawn. Nothing is hand-animated.' },
  SAME,
];
const FORMULA = [
  { q: 'Is this calculated or animated by hand?', a: 'Calculated. Every position comes from the formula for the motion, worked out 60 times per second, so it plays the same every time. Nothing is hand-animated.' },
];
const list = (a: string[]) => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a[a.length - 1]}`);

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
        how: `The ball starts small and bounces inside a ${p.shape ?? 'circle'}. Each bounce multiplies its radius by ${g}, so growth is exponential: slow at first, then very fast. When the ball is too big to move, the video ends and loops.`,
        faq: [{ q: 'Why does it seem to speed up at the end?', a: 'Growth compounds. A 7% increase on a bigger ball is a bigger jump, so the last few bounces change the size far more than the first ones.' }, ...COMMON],
      };
    }
    case 'speed': {
      const a = num(p.accel, 1.05), m = num(p.maxSpeed, 32);
      return {
        answer: `The ball gets ${Math.round((a - 1) * 100)}% faster with every bounce, up to a top speed of ${m}.`,
        how: `The ball starts slow inside a ${p.shape ?? 'circle'}. Every bounce multiplies its speed by ${a}, so the bounces come faster and faster, and so do the notes. It stops speeding up at the maximum speed and the video loops.`,
        faq: [{ q: 'Is there a speed limit?', a: `Yes. The simulation caps speed at ${m} so collisions stay accurate and the ball never skips through a wall.` }, ...COMMON],
      };
    }
    case 'song': {
      return {
        secret: pretty(String(p.banner ?? 'a famous melody')),
        answer: `Every bounce of the ball plays one note, in order, of a famous melody over ${num(p.maxHits, 0)} bounces. Can you name it?`,
        how: `The ball bounces inside a ${p.shape ?? 'shape'} and the notes come from the melody, not from the wall it hits. The backing track plays underneath, so the bounces sound like a person playing the tune. The melody has ${num(p.maxHits, 0)} notes. Try to name it before the ball finishes.`,
        faq: [{ q: 'Why is it hard to recognise?', a: "The rhythm follows when the ball hits a wall, not the song's real rhythm, so you recognise only the order of the notes." }, ...COMMON],
      };
    }
    case 'picture': {
      const flag = /flag/i.test(v.seoTitle), what = flag ? 'flag' : 'picture', balls = num(p.balls, 40);
      return {
        secret: pretty(String(p.done ?? '')),
        answer: `${balls} bouncing balls light up a hidden ${what}, one square at a time. How early can you guess puzzle number ${Number(v.id)}?`,
        how: `A grid of dark squares hides the ${what} inside a box. Every square that a ball passes over lights up in its true colour. Late in the run the balls are gently pulled towards the squares that are still dark, so the last pieces do not take forever. When every square is lit, the answer appears and the video loops.`,
        faq: [{ q: `When can you recognise the ${what}?`, a: `Usually before it is finished. The shape and the colours show first, while many squares are still dark. Guess early, then watch to the end to check.` }, ...COMMON],
      };
    }
    case 'battle': {
      const flags = p.flags as unknown as { name: string }[] | undefined;
      if (flags) {
        const [a, b] = flags.map(f => pretty(f.name));
        return {
          answer: `${a} and ${b} each start with one bouncing ball. Which flag is filled with colour first?`,
          how: `Every square a ball touches lights up. Every 45 lit squares add one more ball to that flag, so both flags fill faster and faster. The first full flag wins.`,
          faq: [{ q: 'Is the winner decided in advance?', a: 'Both flags follow the same rules. The maker picks a seed that gives a close race, and that seed makes the run repeat exactly.' }, ...COMMON],
        };
      }
      const start = (p.start as unknown as number[]) ?? [60, 60], names = (p.names as unknown as string[]) ?? ['RED', 'BLUE'], sure = Boolean(p.sure);
      const sides = list(start.map((n, i) => `${n} ${(names[i] ?? 'other').toLowerCase()}`)), total = start.reduce((a, b) => a + b, 0);
      return {
        answer: sure ? `${start[0]} ${names[0].toLowerCase()} against ${total - start[0]} ${(names[1] ?? 'blue').toLowerCase()}: every touch turns the other ball ${names[0].toLowerCase()}. How fast can it spread to all ${total}?`
          : `${sides} balls bounce in a box. When two colours touch, one converts the other, until a single colour owns all ${total} balls. Which one?`,
        how: sure ? `All balls bounce inside a box. In this run the ${names[0].toLowerCase()} team wins every touch, so each converted ball starts converting others. The spread is slow at first and then very fast, like a chain of infections. It ends when every ball has the same colour.`
          : `All balls bounce inside a box. When two balls of different colours touch, one of them changes sides. The bigger team is more likely to win each touch, but a small team can still come back. It ends when every ball has the same colour.`,
        faq: [sure ? { q: 'Why does it speed up?', a: 'Every converted ball can convert more balls, so the number of ways to spread grows as the team grows.' }
          : { q: 'Is the winner decided in advance?', a: 'No team is chosen by hand. Each touch is a weighted coin flip, and the fixed seed makes this run repeat exactly. A different seed can give a different winner.' }, ...COMMON],
      };
    }
    case 'split': {
      const cap = num(p.cap, 512);
      return {
        answer: `One giant ball splits into two every time it hits the wall, and so do its pieces, until there are ${cap} balls.`,
        how: `The first ball bounces inside a circle. Each wall hit replaces a ball with two smaller ones, each with half its area. The count doubles in stages: 2, 4, 8, 16 and on to ${cap}, so the end arrives much faster than the start.`,
        faq: [{ q: 'Why do the balls get smaller?', a: 'Each piece gets half the area of the ball it came from, so the total amount of ball stays about the same while the count grows.' }, ...COMMON],
      };
    }
    case 'dominoes': {
      const n = num(p.n, 100);
      return {
        answer: `${n} dominoes stand in a spiral, each a little bigger than the one before. One small push on the first starts the whole chain.`,
        how: `You see the spiral from above. A falling domino starts the next one when its top reaches it. Bigger dominoes take longer to fall, so the chain slows down as it grows and ends with the biggest one. This is a simplified simulation of the fall.`,
        faq: [{ q: 'Can a small domino knock over a bigger one?', a: 'Yes. A real domino can topple one about one and a half times its size. Here each step is smaller than that.' }, ...FORMULA],
      };
    }
    case 'pendulum': {
      const n = num(p.n, 21), c = num(p.cyc, 36), n0 = num(p.n0, 10);
      return {
        answer: `${n} pendulums swing at slightly different speeds, drift into waves and apparent chaos, and line up again after ${c} seconds.`,
        how: `You see the pendulums from above. In ${c} seconds the first makes ${n0} swings, the next ${n0 + 1}, and so on up to ${n0 + n - 1}. The small differences build into wave patterns. After exactly ${c} seconds every pendulum has finished a whole number of swings, so they all meet in a line again.`,
        faq: [{ q: 'Why do they line up again?', a: `Each one completes a whole number of swings in ${c} seconds, so all of them are back at their starting point at the same moment.` },
          { q: 'Why do waves appear?', a: 'Neighbouring pendulums differ by one swing per cycle. The gap between them grows steadily, and your eye joins the dots into a wave.' }, ...FORMULA],
      };
    }
    case 'basket': {
      const waves = (p.waves as unknown as number[][]) ?? [], total = waves.reduce((a, w) => a + w[0], 0) || 147, pads = 2 * num(p.pads, 10);
      return {
        answer: `${total} basketballs fly from ${pads} launch pads through one hoop, and every single shot goes in.`,
        how: 'Each pad throws its ball along a curve with the same gravity and the same highest point, so every shot takes the same time to reach the hoop. The video starts with one ball and adds bigger and bigger waves. The balls pass through each other in this simulation.',
        faq: [{ q: `Can one of the ${total} shots miss?`, a: 'No. The launch of every ball is calculated so that its curve ends at the hoop.' }, ...FORMULA],
      };
    }
    case 'sort': {
      const n = num(p.n, 56);
      return {
        answer: `Merge sort, quick sort and heap sort put the same ${n} jumbled bars in order at the same speed. Which one finishes first?`,
        how: 'All three start with an identical shuffled set of bars. Each takes one step at a time, either comparing two bars or writing one, so the winner is the method that needs the fewest steps for this shuffle. The note follows the height of the bar being written.',
        faq: [{ q: 'Does the same method always win?', a: 'Not necessarily. The number of steps depends on how the bars were shuffled, and this run uses one fixed shuffle.' }, ...COMMON.slice(1)],
      };
    }
    case 'doors':
      return {
        answer: `Balls fall through pegs into three doors, A, B and C. The first door to catch ${num(p.goal, 12)} balls wins.`,
        how: 'Each ball starts at a random place at the top and bounces off the pegs on the way down. Which door it reaches depends on all of those bounces, so the lead can change until the end.',
        faq: [{ q: 'Is the winning door decided by hand?', a: 'No. The balls bounce by the physics rules, and the fixed seed makes this run repeat exactly.' }, ...COMMON],
      };
    case 'marble':
      return {
        answer: 'Eight marbles in four colours race down a zigzag track. The first marble across the line wins for its colour.',
        how: 'The marbles roll down alternating ramps and drop through pegs at the end of each one. Bumps against pegs and each other shuffle the order, and the view follows whoever is in front.',
        faq: [{ q: 'Is the winner chosen in advance?', a: 'Not by hand. The fixed seed sets the starting order, and the physics decides the rest.' }, ...COMMON],
      };
    case 'orbit': {
      const n = num(p.n, 9), c = num(p.cyc, 30);
      return {
        answer: `${n} planets circle at different speeds, scatter, and all line up again after ${c} seconds.`,
        how: `Each planet makes a whole number of turns in ${c} seconds, with the inner ones turning more often. That is why they all return to the starting line together. These are not the real orbits of our solar system.`,
        faq: [{ q: 'Do real planets line up like this?', a: 'No. Real orbital periods are not neat whole numbers, so an exact line of this kind does not repeat on a short cycle.' }, ...FORMULA],
      };
    }
    case 'mirror':
      return {
        answer: '127 balls fall onto one curved mirror. Every one of them passes through the same point at the same moment, then returns to the top.',
        how: 'The curve is a parabola. A ball falling straight down onto a parabola bounces through its focus, and every path from the starting line to the focus has the same length. Balls released together therefore arrive together. The balls move at a steady speed here to show the geometry.',
        faq: [{ q: 'Why do all the balls meet at one point?', a: 'That point is the focus of the parabola. The shape reflects every straight, parallel path through it.' },
          { q: 'Where is this used in real life?', a: 'Satellite dishes and telescope mirrors collect parallel signals at the focus, and car headlights use the same shape in reverse.' }, ...FORMULA],
      };
    case 'multi': {
      const m = num(p.maxBalls, 80), shape = p.shape ?? 'shape';
      return {
        answer: `Every time a ball hits the wall of the ${shape}, one more ball appears, until there are ${m} balls inside.`,
        how: `One ball starts bouncing inside a ${shape}. Each wall hit adds a new ball. More balls mean more hits, so the crowd grows faster and faster until it reaches ${m}, and then the video loops.`,
        faq: [{ q: 'Why does it fill up so quickly at the end?', a: 'The number of wall hits per second rises with the number of balls, so the growth feeds itself.' }, ...COMMON],
      };
    }
    case 'flip': {
      const shape = p.shape ?? 'shape', h = num(p.maxHits, 45);
      return {
        answer: `Gravity flips between down and up every time the ball hits the wall of the ${shape}. Watch it through ${h} flips.`,
        how: `The ball bounces inside a ${shape}. Each wall hit reverses the direction of gravity, so a ball that was falling starts to be pulled upwards. The path keeps changing in ways that are hard to predict, and the video loops after ${h} bounces.`,
        faq: [{ q: 'Is flipping gravity possible?', a: 'Not in real life. It is a rule added to the simulation to show how one small change affects the whole path.' }, SAME],
      };
    }
  }
}
