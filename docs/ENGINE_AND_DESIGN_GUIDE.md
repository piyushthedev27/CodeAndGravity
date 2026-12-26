# 2. How your engine works, and the new design format

## How one video is made

1. **Spec** (`specs/v1/NN_name.json`): the only file you write. It holds the title, format, settings, colours, music and upload text.
2. **Runtime** (`engine/runtime.js`): loads the spec and runs 60 steps per second. The same `seed` always gives the same video.
3. **Physics** (`engine/physics/*.js`): one file per format. It moves the balls, draws them and reports when the payoff happens (`winSec`).
4. **Look** (`engine/themes/loop.js`): background, title, numbers and answer text.
5. **Music** (`engine/music.js`): makes the backing track and turns hits into notes that fit it.
6. **Tools**: `seed_search.py` picks a good run, `qa.py` checks it, `render.py` makes the mp4, `publish_prep.py` writes the upload entry.

**This base is good.** It is repeatable, tested and easy to extend. Keep it. The weak part is the picture that reaches the viewer.

## What the formats look like today

Measured on all 97 videos without the text. "Lit" is how much of the screen has something bright on it.

| Format | Videos | Height used | Lit | Moves in first 0.5 s | Median views |
|---|---|---|---|---|---|
| Flags and pictures (paint) | 15 | 31% | 24% | Yes | 1,376 |
| Escape swarm | 8 | 44% | 2% | A little | 1,376 |
| Escape rings | 6 | 44% | 2% | Yes | 1,361 |
| Ball in a shape (ray) | 22 | 34% | 2% | A little | 1,304 |
| Break the core | 10 | 48% | 13% | A little | 1,288 |
| Pendulum | 6 | 54% | 3% | Yes | 1,236 |
| Dominoes | 6 | 36% | 4% | **No** | 1,234 |
| Teams | 7 | 56% | 5% | Yes | 995 |

**Be careful with this table.** Inside your own channel, neither size, brightness nor length clearly explains views. All your videos look alike and get alike results, so your own data cannot show what a very different look would do. That is why we test one.

## The new design rules

| Part | Old | New |
|---|---|---|
| Background | Gradient with a pattern | Almost black, no pattern |
| Text | Title, two counters, series number | One question, one number if it matters |
| First frame | Title invisible, often no movement | Question readable, ball already moving |
| Size | About 44% of the height | 60% or more, almost full width |
| Payoff | Text covers the picture | Picture stays clear, answer appears at the top |
| After the payoff | About 4 s | 0.5 to 0.9 s, then straight back to the start |
| Length | 13-42 s | 7-14 s |
| Frame rate | 30 | 60 |

Keep important things between 150 px and 1,620 px from the top, because the Shorts buttons and title cover the rest.

## Shape of a video (example: flag race, 7 s)

| Time | What the viewer sees | Why |
|---|---|---|
| 0.0 s | "Brazil or Mexico: who fills first?", two dark flags, a ball moving in each | They can pick a side at once |
| 0-2 s | First coloured trails | The rule is clear without explaining it |
| 2-5 s | More balls, both flags fill faster | It speeds up instead of slowing down |
| 5-6 s | Both nearly full, lead keeps changing | The winner is unknown until the end |
| 6.2 s | "MEXICO WINS", winner glows, loser goes dark | Clear payoff |
| 7.1 s | Back to the start | A clean replay |

## Settings to copy into a new spec

```json
"look": "clean",
"number": true,
"bg": { "top": "#07080d", "bottom": "#000000" }
```

Then in `params`: `"winHold": 45`. Set `duration` to the payoff second plus 0.8.

## Check before you render

1. Can someone understand the question with the sound off, in one second?
2. Is something moving on the first frame?
3. Is the winner or ending still unknown at 80% of the video?
4. Is the finished picture free of text?
5. Does it end within one second of the payoff?

If any answer is no, change the spec first.

## What I kept from your own rules

- The calm sound you chose on 1 Dec, with a different music style per video.
- No new videos of one glowing ball inside an outlined shape. I suggested repeating the ring escape earlier, before I had read that rule in `NEW_FORMATS.md`. Please ignore that suggestion.
- Public-domain or generated sound only.
- Nothing is posted without your yes.
