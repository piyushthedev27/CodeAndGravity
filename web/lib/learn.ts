// Hand-written explainers. Every number below is computed from the engine's own defaults (see engine/physics/*.js, engine/music.js).
export type Article = {
  slug: string; title: string; description: string; answer: string; date: string;
  sections: { h: string; p: string[] }[]; faq: { q: string; a: string }[];
  sim?: string; videos: string[]; sources: { label: string; url: string }[];
};

export const ARTICLES: Article[] = [
  {
    slug: 'why-plinko-makes-a-bell-curve', date: '2026-10-23',
    title: 'Why does plinko make a bell curve?',
    description: 'Plinko and Galton board balls pile up in a bell curve because every peg is a left-or-right choice. Here is the maths with a live simulation.',
    answer: 'Each peg sends the ball left or right with about equal chance. A ball that lands in a middle bin made roughly as many lefts as rights, and there are far more ways to do that than to go all one way, so the middle fills fastest and the pile forms a bell curve.',
    sim: 'v1/04_plinko_bell_curve', videos: ['plinko-bell-curve'],
    sections: [
      { h: 'One peg is a coin flip', p: ['When a ball hits a peg it goes left or right. If the peg is level, the two outcomes are about equally likely, like flipping a coin.'] },
      { h: 'Counting the paths', p: [
        'Take a board with 12 rows of pegs. Every ball makes 12 left-or-right choices, so there are 2 to the power 12, which is 4,096, equally likely paths.',
        'To land in the far-left bin, the ball must go left all 12 times. That is exactly 1 path out of 4,096, or about 0.02%. To land in the middle bin, it needs 6 lefts and 6 rights in any order. There are 924 such orders, so about 22.6% of balls end up in the middle bin.',
        'The middle is not favoured by the pegs. It is favoured by arithmetic: more paths lead there.'] },
      { h: 'Why the shape is a bell', p: ['Counting paths like this gives the binomial distribution. As the number of rows grows, its shape gets closer and closer to the smooth normal distribution, the bell curve. This is a special case of the central limit theorem: add up many small independent random choices and the total tends to a bell shape.'] },
      { h: 'Why 300 balls look messy at first', p: ['The curve is a prediction about the average. With only a few balls the pile looks random. By a few hundred balls the bins settle close to the predicted heights. That is why the video runs until all 300 balls have landed.'] },
    ],
    faq: [
      { q: 'What is a Galton board?', a: 'A board of pegs invented by Francis Galton to show how many small random choices add up to a bell-shaped distribution. Plinko is the game-show version of the same idea.' },
      { q: 'Does the bell curve always appear?', a: 'It appears when each choice is independent and the pegs are level. Tilt the board or change the pegs and the pile shifts to one side.' },
    ],
    sources: [{ label: 'Galton board (Wikipedia)', url: 'https://en.wikipedia.org/wiki/Galton_board' }, { label: 'Binomial distribution (Wikipedia)', url: 'https://en.wikipedia.org/wiki/Binomial_distribution' }, { label: 'Central limit theorem (Wikipedia)', url: 'https://en.wikipedia.org/wiki/Central_limit_theorem' }],
  },
  {
    slug: 'how-a-bouncing-ball-plays-a-song', date: '2026-10-23',
    title: 'How can a bouncing ball play a song?',
    description: 'In our guess-the-song videos every bounce plays the next note of a melody. Here is how the ball, the notes and the beat are connected.',
    answer: 'The ball does not choose the notes. The melody is stored as a list, and every bounce plays the next note on the list. The sound is then snapped to the beat so it sounds like a person playing.',
    sim: 'v1/11_name_twinkle', videos: ['name-twinkle', 'name-the-song'],
    sections: [
      { h: 'A list of notes', p: ['Each melody is saved as a list of MIDI note numbers, one number per note. Middle C is 60, and each step up is one semitone. Twinkle Twinkle starts 60, 60, 67, 67, 69, 69, 67.'] },
      { h: 'One bounce, one note', p: ['The simulation runs 60 times a second. When the ball hits a wall, the engine records a "note" event and plays the next number from the list. The event is stored with the frame it happened on.'] },
      { h: 'Why it sounds in time', p: ['A raw bounce can land anywhere in time, which sounds sloppy. When we render the sound, every note is moved to the nearest sixteenth-note slot of the backing track. The tune stays in order, but it lines up with the drums and chords.'] },
      { h: 'Why it is hard to guess', p: ['In a real song the rhythm is part of the tune. Here the rhythm comes from the shape of the container and the ball speed. You only get the order of the pitches, so familiar songs can sound strange until the pattern clicks.'] },
    ],
    faq: [
      { q: 'Is the music pre-recorded?', a: 'No. The backing track and every bounce note are synthesised in the browser from simple waveforms.' },
      { q: 'Can the ball play any song?', a: 'Yes, any melody that can be written as a list of notes. Songs in the public domain, such as Twinkle Twinkle, Jingle Bells and Fur Elise, are the safest to use.' },
    ],
    sources: [{ label: 'MIDI (Wikipedia)', url: 'https://en.wikipedia.org/wiki/MIDI' }],
  },
  {
    slug: 'why-ball-escape-takes-so-long', date: '2026-10-23',
    title: 'Why does the ball take so long to escape the rings?',
    description: 'A ball inside spinning rings with a gap can take many seconds to escape. The gap size and spin speed explain why, with the numbers from our simulation.',
    answer: 'The ball can only leave a ring when the gap is in the right place at the moment the ball arrives. The gap covers a small part of the ring and keeps spinning away, so the ball often bounces back and has to wait for the next chance.',
    sim: 'v1/01_escape_five_rings', videos: ['escape-five-rings', 'escape-eight-rings', 'escape-six-rings'],
    sections: [
      { h: 'The gap is small', p: ['In our five-ring simulation the innermost ring has a gap of 75 degrees out of 360. That is about 21% of the circle. Outer rings have smaller gaps, down to 42 degrees (about 12%).'] },
      { h: 'The ring keeps spinning', p: ['The innermost ring turns 0.011 radians per frame, which is about 38 degrees per second at 60 frames per second. One full turn takes roughly 9.5 seconds. Each ring spins at a different speed and some spin the opposite way, so gaps never stay lined up.'] },
      { h: 'Why bouncing makes it harder', p: ['The ball only escapes if it reaches the wall inside the gap, with enough room for its whole width. A ball that hits the wall just beside the gap bounces back inward and has to try again. The ball then has to wait for the gap to come around again.'] },
      { h: 'Why every run is different', p: ['Where the gaps start and how the ball is launched depend on the random seed. A different seed changes the escape time, which is why we choose seeds so the final escape lands near the end of the video.'] },
    ],
    faq: [
      { q: 'Does the ball always escape?', a: 'Eventually, yes: the gap passes every direction of the ring over time. The question is how long it takes.' },
      { q: 'Why do more rings take longer?', a: 'The ball has to escape each ring in turn. Each ring adds its own waiting time, and outer rings have smaller gaps.' },
    ],
    sources: [],
  },
  {
    slug: 'deterministic-physics-same-result-every-time', date: '2026-10-23',
    title: 'Deterministic physics: why our simulations never change',
    description: 'Our ball simulations play out identically every time because of a fixed random seed and a fixed time step. Here is why that matters.',
    answer: 'A simulation is deterministic when the same starting values always give the same result. We get this by using a seeded random generator instead of true randomness and by advancing the physics in fixed 1/60 second steps.',
    sim: 'v1/13_escape_six_rings', videos: ['escape-six-rings'],
    sections: [
      { h: 'Random, but repeatable', p: ['Computers make "random" numbers with a formula that starts from a number called a seed. Give it the same seed and it produces the same sequence. The ball launch and the ring gap positions come from this sequence, so a seed fully decides the run.'] },
      { h: 'A fixed time step', p: ['If a simulation advances by however long the last frame took, a slow computer gets different results from a fast one. Ours always advances exactly 1/60 of a second per step, however fast your screen refreshes.'] },
      { h: 'Why it matters', p: ['It lets us check every video automatically, find a seed whose big moment lands at the right second, and render the final video offline frame by frame. It also lets you share a run: the same link shows the same ball path on any device.'] },
      { h: 'The limit', p: ['Tiny differences in how browsers do floating-point maths can in theory change a run after a very long time. Every video is rendered once on one machine, so the published video is always consistent.'] },
    ],
    faq: [
      { q: 'What is a random seed?', a: 'A starting number for a random-number formula. The same seed always produces the same sequence of "random" numbers.' },
      { q: 'Can I try different seeds?', a: 'Yes. Open the Play page, change the seed and watch a different run.' },
    ],
    sources: [],
  },
  {
    slug: 'exponential-growth-bouncing-ball', date: '2026-10-23',
    title: 'Exponential growth: why the ball suddenly fills the screen',
    description: 'A ball that grows 7% every bounce looks slow at first and then suddenly explodes. The maths of exponential growth explains it.',
    answer: 'When something grows by a fixed percentage each step, the increase gets bigger every time. A ball that grows 7% per bounce roughly doubles every 10 bounces, so most of the growth is crammed into the last few bounces.',
    sim: 'v1/03_every_bounce_bigger', videos: ['every-bounce-bigger', 'ball-speeds-up'],
    sections: [
      { h: 'The numbers', p: ['The ball starts with a radius of 8 and multiplies it by 1.07 on every bounce. After 10 bounces it is about 1.97 times bigger, after 20 about 3.87 times, and after 30 about 7.6 times.'] },
      { h: 'Doubling time', p: ['The time to double is the same at every stage: the natural log of 2 divided by the natural log of 1.07, about 10.2 bounces. A radius of 8 becomes 16, then 32, then 64, each in about 10 bounces.'] },
      { h: 'Why the end feels sudden', p: ['The ball stops at a radius of 320, which is 40 times its starting size. That takes about 55 bounces. In the last 10 bounces the radius jumps from about 168 to 320, nearly as much growth as the previous 45 bounces combined (8 to 168).'] },
      { h: 'The speeding-up ball', p: ['Our "faster every bounce" video uses the same idea with speed multiplied by 1.05 per bounce. Speed grows exponentially, so the bounces and the notes come faster and faster until it reaches the speed cap.'] },
    ],
    faq: [
      { q: 'What is exponential growth?', a: 'Growth where each step multiplies the amount by the same factor, so bigger amounts grow by bigger steps.' },
      { q: 'Why does a small percentage matter so much?', a: 'Because it compounds. 7% sounds small, but applied 55 times it multiplies the size by about 40.' },
    ],
    sources: [{ label: 'Exponential growth (Wikipedia)', url: 'https://en.wikipedia.org/wiki/Exponential_growth' }],
  },
];
export const getArticle = (slug: string) => ARTICLES.find(a => a.slug === slug);
