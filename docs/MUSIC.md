# Music: rules, tracks, rotation

Every video has two kinds of sound: a **backing track** (chords + drums + optional arpeggio, written in `spec.music`) and, in guess-the-song videos, a **melody** the ball plays note by note (`params.melody`, MIDI note numbers). Both are synthesised by `engine/music.js`; nothing is recorded, so there is no sample or recording to claim.

## Calm sound (default for all new videos, owner decision 2026-12-01)
The owner found the old sound unpleasant and approved this one. No setting is needed in a new spec. Videos up to 62 were published with the old sound; 63 onwards use the new one. Rendering an old spec again gives the new sound.

- Hits: at most one per two 16ths (about 4 per second), soft chords at most one per beat, notes follow the current chord and rise a little over the video. No noise burst, little echo, drums always `soft` (or `none`), no arpeggio. So `drums: lofi|bounce` and `arp: true` do nothing now.
- The hit instrument follows what is on screen. `spec.music.voice` overrides it.

| Voice | Sounds like | Used by |
|---|---|---|
| `soft` | chime | mirror, rings, ray, pendulum, and any new type |
| `glass` | light glass clink | marble |
| `bell` | low soft bell | orbit |
| `wood` | marimba knock | dominoes, plinko, breaker, doors, sort (pitch follows the height of the bar) |
| `bounce` | round ball thump | basket |
| `bubble` | small rising pop | paint, split, swarm, teams |

- Song videos (`"snap": false`) keep every melody note, played louder on the chime.
- A new physics type: add it to `VOICE` in `engine/music.js` if the chime does not fit what it shows.
- `"soft": false` gives the old sound.
- The live preview in the browser and on the website still plays the old hit sounds; the rendered video is what counts.

## Rules (set 2026-10-31, apply to videos 27 and later)
1. **Songs (guess the song):** a new melody every video. Do not reuse a melody within 15 videos. Used so far: Fur Elise, Canon in D, Happy Birthday, Twinkle Twinkle, Jingle Bells, Mary Had a Little Lamb, Row Row Row Your Boat, Toccata in D minor, Silent Night, London Bridge, Oh Susanna, Greensleeves, Amazing Grace.
2. **Backing track of every other format:** a different track on each video. No track (same key + mode + chord progression) on two videos within any 3 in a row. An item in a batch file that has no `music` of its own copies the track of its `base` video, which is how the same sound used to repeat inside one format, so **give every batch item its own `music`**.
3. **Only public-domain melodies** for song videos. Decision 2026-10-31: the plan was 50/50 public-domain and modern hits; the modern half stays open until there is a melody supplied from a source we may use (for example a licensed MIDI file: list its notes in `params.melody`, nothing else changes). Until then the second half is public-domain pieces that are already famous as internet memes (for example Hall of the Mountain King, Rondo Alla Turca, William Tell Overture, Ode to Joy, Moonlight Sonata). A copyrighted modern song, even synthesised, can still get a Content ID claim on the melody (usually lost monetisation or a blocked video in some countries, not normally a strike).
4. Check before rendering a batch: `python tools/music_check.py` (default from video 27; exits with an error and lists the pairs if a track repeats within 3 videos).

## Backing-track pool (videos 27-40)
Format of an entry: `{"bpm", "key", "mode", "prog": [chords], "drums": "lofi|bounce|soft|none", "arp": true}`; chord names with `#`/`b` work (`F#m`, `Bb`, `Eb`).

| Video | Track |
|---|---|
| 28 | F major, 98 bpm, F Dm Bb C, soft |
| 30 | B minor, 106 bpm, Bm G D A, bounce |
| 31 | Eb major, 90 bpm, Eb Cm Ab Bb, soft |
| 32 | A major, 118 bpm, A F#m D E, bounce |
| 34 | G minor, 110 bpm, Gm Eb Bb F, soft |
| 35 | E major, 104 bpm, E C#m A B, soft |
| 36 | F# minor, 102 bpm, F#m D A E, bounce |
| 37 | C minor, 94 bpm, Cm Ab Eb Bb, bounce |
| 39 | Bb major, 96 bpm, Bb Gm Eb F, bounce |
| 40 | D minor, 120 bpm, Dm Bb F C, bounce |
| 41 | A minor, 100 bpm, Am F C G, soft |
| 42 | D major, 100 bpm, D Bm G A, bounce |
| 43 | Ab major, 108 bpm, Ab Fm Db Eb, soft |
| 44 | E minor, 104 bpm, Em C G D, bounce |
| 45 | C major, 112 bpm, C Am F G, soft |
| 46 | G major, 114 bpm, G Em C D, bounce |
| 47 | C# minor, 98 bpm, C#m A E B, soft |
| 48 | F minor, 108 bpm, Fm Db Ab Eb, soft |
| 49 | A minor, 112 bpm, Am F C G, bounce |
| 50 | Bb minor, 100 bpm, Bbm Gb Db Ab, soft |
| 51 | G minor, 116 bpm, Gm Eb Bb F, bounce |

Song videos 27, 29, 33, 38 keep their own backing and melody (London Bridge, Oh Susanna, Greensleeves, Amazing Grace).
For the next batches pick the next unused key/progression; keep a track at least 3 videos away from its last use, and write the result into the table above.

## Older videos
Videos 01-26 repeat tracks inside a format (all 5 multiplier videos share G major 112 bpm; all 4 growing videos share D minor 108 bpm). They are uploaded or scheduled and are **not changed**.
