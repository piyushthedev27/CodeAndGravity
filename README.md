# ⚛ Automated Physics

**End-to-end pipeline: HTML Canvas physics simulations → automated recording → YouTube Shorts upload.**

> 15 mesmerizing physics simulations, each running at 1080×1920 (vertical shorts format), recorded in-browser with synchronized audio, and batch-uploaded to YouTube on a weekly schedule.

---

## 🏗 Architecture

## 🏗 Architecture

```
┌────────────────┐     ┌──────────────┐     ┌────────────────┐     ┌──────────────────┐
│ all_simulations│────▶│ generate_all │────▶│  Simulations   │────▶│  record_auto   │────▶ (Exports & Uploads)
│ .json          │     │ .py          │     │  (V1, V2, V3...) │     │  (Selenium)    │
└────────────────┘     └──────────────┘     └───────────────┘     └────────────────┘
```

## 📁 Project Structure

Automated Physics/
├── simulations/                 # Auto-generated physics simulation HTML files
│   ├── v1/                      # Video 01-15: Retro Pixel Art (Courier, hard shadows)
│   ├── v2/                      # Video 16-30: Clean Modern Minimal (Helvetica, thin lines)
│   ├── v3/                      # Video 31-45: Soft Paper Sketch (Georgia, uneven lines, textures)
│   ├── v4/                      # Video 46-60: Bold Comic Pop (Arial Black, halftone, pure black outlines)
│   ├── ambient.js               # Shared: music engine, recording, physics helpers
│   └── bg.js                    # Shared: 15 animated background renderers
├── config/simulations_manifest.json # Master JSON dataset for all code properties and physics specs
├── generate_all.py              # Unified python builder injecting correct style templates per version
├── exports/                     # Recorded .webm video files
├── downloads/                   # Temporary browser download directory
├── image/                       # Branding assets (banner, logo)
├── automation_profile/          # Chrome profile for YouTube login persistence
├── record_auto.py               # Selenium: batch-record all simulations
├── uploader_auto.py             # Selenium: batch-upload to YouTube Shorts
├── create_log.py                # Generate recording_log.xlsx spreadsheet
├── index.html                   # Dashboard — visual overview of all simulations
├── config/status.json                  # State tracker (recorded/uploaded per sim)
└── config/schedule.json                # YouTube upload schedule (weekly time slots)
```

## 🎬 Simulations

A unified generator (`generate_all.py`) builds 60 specific files powered by `config/simulations_manifest.json`. Each 15-video chunk uses totally different aesthetic rules across 4 thematic blocks:

| Block | Range | Title | Typography | Border / Strokes | Shadow Strategy | Extra Flourish |
|-------|-------|-------|------------|------------------|-----------------|----------------|
| **V1** | 01-15 | **Retro Pixel Art** | Courier New | 5px thick lines | Solid 8x8px shadow | Saturated block colors |
| **V2** | 16-30 | **Clean Modern** | Helvetica | 2px thin lines | Soft rgba(0,0,0,0.15) | Surgical minimal palettes |
| **V3** | 31-45 | **Paper Sketch** | Georgia | 3px round lineCap| Soft organic offsets | Stippled dot textures |
| **V4** | 46-60 | **Bold Comic Pop**| Arial Black | 7px miter bounds| Pure black 10x10px| Action halftone dots |

Each simulation includes:
- **Web Audio music** — Electronic beats at 128 BPM (kick, snare, hi-hat, bass, arp synth)
- **Dynamic sound effects** — Bounce notes, collision sounds, completion jingles
- **Animated backgrounds** — 9 unique styles from `bg.js`
- **Auto-completion signal** — `signalSimComplete()` stops recording automatically

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Google Chrome
- A Python virtual environment with `selenium` installed

### 1. Preview Simulations Locally

```bash
# Start a local server
cd "Automated Physics"
python -m http.server 8765

# Open in browser
# → http://localhost:8765/index.html        (dashboard)
# → http://localhost:8765/simulations/01_ball_shrinking_circle_v1.html
```

### 2. Record All Simulations

```bash
python record_auto.py
```

This will:
- Spin up a local HTTP server on port 8765
- Launch Chrome in 1080×1920 resolution
- Open each unrecorded simulation with `?record=true&rotate=true`
- Wait for `simCompleted` signal or timeout
- Save `.webm` files to `exports/`
- Update `config/status.json` with recording status

### 3. Upload to YouTube

```bash
python uploader_auto.py
```

Options:
- **Direct upload** — Publishes immediately as YouTube Shorts
- **Scheduled upload** — Uses `config/schedule.json` weekly time slots

The script uses a persistent Chrome profile (`automation_profile/`) to maintain your YouTube login.

## ⚙ Recording Engine

The recording is handled entirely in-browser via `ambient.js`:

| Setting | Value |
|---------|-------|
| **Codec** | VP9 (fallback: VP8) |
| **Audio** | Opus — embedded in same `.webm` |
| **Bitrate** | 16 Mbps |
| **Frame rate** | 30 fps via `captureStream(30)` |
| **Resolution** | 1080 × 1920 (vertical) |
| **Data collection** | 100ms chunks |
| **Audio source** | `createMediaStreamDestination()` — captures full mix |

## 📊 Status Tracking

`config/status.json` tracks each simulation:

```json
{
  "01": {
    "title": "Ball in Shrinking Circle",
    "recorded": true,
    "uploaded": false,
    "file": "01_ball_shrinking_circle_v1_export_123.webm",
    "export_path": "exports/v1.1/...",
    "date": "2026-02-23"
  }
}
```

Both `record_auto.py` and `uploader_auto.py` read/write this file to track progress and skip already-completed items.

## 📅 Upload Schedule

`config/schedule.json` defines weekly time slots for scheduled uploads:

```json
{
  "weekly_schedule": {
    "Monday":    ["10:00", "18:00"],
    "Wednesday": ["12:00", "20:00"],
    "Friday":    ["09:00", "17:00"],
    "Sunday":    ["11:00", "19:00"]
  }
}
```

## 🔮 Future Roadmap

Here are ideas to make this pipeline more professional and scalable:

### Content & Quality
- [ ] **Add more simulations** — Target 30+ for a deeper content library
- [ ] **Custom thumbnails** — Auto-generate eye-catching thumbnails from simulation keyframes
- [ ] **Intro/outro overlays** — Add branded watermarks and end screens
- [ ] **A/B test titles** — Track which titles get more views and iterate

### Automation & Scale
- [ ] **CI/CD pipeline** — GitHub Actions to auto-record on push
- [ ] **FFmpeg post-processing** — Convert `.webm` → `.mp4`, add compression, normalize audio
- [ ] **Headless recording** — Use `--headless=new` Chrome flag for server-side recording
- [ ] **Parallel recording** — Record multiple simulations simultaneously
- [ ] **Analytics dashboard** — Pull YouTube Analytics API data into the dashboard

### Distribution
- [ ] **Multi-platform upload** — TikTok, Instagram Reels, Twitter/X
- [ ] **Auto-captioning** — Generate subtitle files from simulation events
- [ ] **SEO optimization** — Auto-generate descriptions with trending hashtags
- [ ] **Engagement tracking** — Monitor views/likes and auto-adjust upload schedule

### Technical
- [ ] **WebGPU rendering** — Upgrade from Canvas 2D to WebGPU for more complex simulations
- [ ] **Physics engine upgrade** — Integrate Matter.js or Rapier for advanced physics
- [ ] **Sound design** — Per-simulation custom soundtracks instead of shared ambient
- [ ] **Version management** — Track simulation versions and re-record only changed ones

---

**Built with** HTML Canvas · Web Audio API · Python · Selenium · VP9/Opus
