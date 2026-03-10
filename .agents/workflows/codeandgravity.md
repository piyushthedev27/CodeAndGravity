---
description: CodeAndGravity End-to-end pipeline for automated physics simulation videos > HTML Canvas → Browser Recording → YouTube Shorts
---

# ⚛️ Automated Physics — Complete Project Documentation

> **CodeAndGravity** · End-to-end pipeline for automated physics simulation videos
> HTML Canvas → Browser Recording → YouTube Shorts

---

## Table of Contents

1. [What This Project Is](#1-what-this-project-is)
2. [How the Full Pipeline Works](#2-how-the-full-pipeline-works)
3. [Project Folder Structure](#3-project-folder-structure)
4. [The Manifest — simulations_manifest.json](#4-the-manifest--simulations_manifestjson)
5. [The 5 Versions Explained](#5-the-5-versions-explained)
6. [generate_all.py — How Simulations Are Built](#6-generate_allpy--how-simulations-are-built)
7. [How Each HTML Simulation Works](#7-how-each-html-simulation-works)
8. [ambient.js — The Shared Engine](#8-ambientjs--the-shared-engine)
9. [Duration Control System](#9-duration-control-system)
10. [record_playwright.py — Automated Recording](#10-record_playwrightpy--automated-recording)
11. [uploader_auto.py — YouTube Upload](#11-uploader_autopy--youtube-upload)
12. [make_compilation.py — Compilation Builder](#12-make_compilationpy--compilation-builder)
13. [generate_ideas.py — AI Idea Generator](#13-generate_ideaspy--ai-idea-generator)
14. [Status Tracking System](#14-status-tracking-system)
15. [Upload Schedule System](#15-upload-schedule-system)
16. [index.html — Dashboard](#16-indexhtml--dashboard)
17. [Complete Quick-Start Guide](#17-complete-quick-start-guide)
18. [Common Errors & Fixes](#18-common-errors--fixes)
19. [Future Roadmap](#19-future-roadmap)
20. [Demo Simulation Review — Session Changelog](#20-demo-simulation-review--session-changelog)

---

## 1. What This Project Is

**Automated Physics** is a fully automated content production pipeline for the YouTube channel **CodeAndGravity**. It takes physics and math simulations from idea all the way to a scheduled YouTube Shorts video — with almost no manual work.

### What it produces

- **75 physics/math simulations** across 5 visual styles (versions)
- Each video: `1080 × 1920` portrait format (YouTube Shorts)
- Each video: `60–90 seconds` long with synchronized audio
- Output format: `.webm` (VP9 video + Opus audio)

### The core idea

Instead of recording screen captures manually, the simulations run inside a browser tab and record themselves. The browser's own `MediaRecorder` API captures both the canvas animation and the Web Audio output into a single `.webm` file — no screen capture software needed.

---

## 2. How the Full Pipeline Works

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         FULL PIPELINE                                    │
└─────────────────────────────────────────────────────────────────────────┘

  STEP 1: PLAN
  ┌─────────────────────┐
  │  generate_ideas.py  │  ← AI generates new simulation ideas
  │  (optional)         │    and writes them into the manifest JSON
  └──────────┬──────────┘
             │
             ▼
  STEP 2: BUILD
  ┌────────────────────────────────────────┐
  │  simulations_manifest.json             │  ← Master database of all
  │  (75 simulation specs)                 │    simulations (colors, physics,
  └──────────────────┬─────────────────────┘    durations, styles)
                     │
                     ▼
  ┌────────────────────────────────────────┐
  │  generate_all.py                       │  ← Reads JSON → writes 75 HTML
  │                                        │    files + regenerates index.html
  └──────────────────┬─────────────────────┘
                     │
                     ▼
  ┌──────────────────────────────────────────────────────────┐
  │  simulations/                                            │
  │    v1/  (15 files)  ← Retro Pixel Art                   │
  │    v2/  (15 files)  ← Clean Modern Minimal              │
  │    v3/  (15 files)  ← Paper Sketch                      │
  │    v4/  (15 files)  ← Ray Geometry Dark (new)           │
  │    v5/  (15 files)  ← Neon Wire Dark (new)              │
  └──────────────────┬───────────────────────────────────────┘
                     │
                     ▼
  STEP 3: RECORD
  ┌─────────────────────────────────────────────────────────┐
  │  record_playwright.py                                   │
  │                                                         │
  │  Playwright launches headless Chromium →                │
  │  Opens each HTML file → clicks "Start Rec" button →    │
  │  Waits duration_sec seconds →                           │
  │  Calls forceStopRecording() →                           │
  │  Downloads .webm file to exports/v1/ (or v2/v3/v4/v5)  │
  └──────────────────┬──────────────────────────────────────┘
                     │
                     ▼
  STEP 4: (OPTIONAL) COMPILE
  ┌─────────────────────────────────────────────────────────┐
  │  make_compilation.py                                    │
  │                                                         │
  │  Takes multiple recorded .webm files →                  │
  │  Generates animated title cards with Pillow →           │
  │  Converts portrait to landscape with ffmpeg →           │
  │  Outputs a single YouTube compilation .mp4              │
  └──────────────────┬──────────────────────────────────────┘
                     │
                     ▼
  STEP 5: UPLOAD
  ┌─────────────────────────────────────────────────────────┐
  │  uploader_auto.py                                       │
  │                                                         │
  │  Selenium opens Chrome with saved YouTube login →       │
  │  Uploads .webm files one by one →                       │
  │  Sets title, description, hashtags →                    │
  │  Schedules according to schedule.json →                 │
  │  Updates status.json with "uploaded: true"              │
  └─────────────────────────────────────────────────────────┘
```

---

## 3. Project Folder Structure

```
Automated Physics/
│
├── config/
│   ├── simulations_manifest.json   ← MASTER DATABASE (all 75 sim specs)
│   ├── schedule.json               ← YouTube upload time slots
│   ├── status.json                 ← Legacy status (all versions)
│   ├── status.v1.json              ← Recording/upload state for v1
│   ├── status.v2.json              ← Recording/upload state for v2
│   ├── status.v3.json              ← Recording/upload state for v3
│   ├── status.v4.json              ← Recording/upload state for v4
│   └── status.v5.json              ← Recording/upload state for v5
│
├── simulations/
│   ├── ambient.js                  ← Shared engine (audio + recording)
│   ├── bg.js                       ← Background drawing stub
│   ├── hud.js                      ← HUD (heads-up display) stub
│   ├── v1/  (15 HTML files)        ← Retro Pixel Art simulations
│   ├── v2/  (15 HTML files)        ← Clean Modern simulations
│   ├── v3/  (15 HTML files)        ← Paper Sketch simulations
│   ├── v4/  (15 HTML files)        ← Ray Geometry Dark simulations
│   └── v5/  (15 HTML files)        ← Neon Wire Dark simulations
│
├── exports/
│   ├── v1/   ← Recorded .webm files for version 1
│   ├── v2/   ← Recorded .webm files for version 2
│   ├── v3/   ← Recorded .webm files for version 3
│   ├── v4/   ← Recorded .webm files for version 4
│   └── v5/   ← Recorded .webm files for version 5
│
├── generate_all.py         ← Builds all HTML files from the manifest
├── generate_ideas.py       ← AI-powered idea generator (OpenAI/Claude/Gemini)
├── record_playwright.py    ← Automated browser recorder (Playwright)
├── uploader_auto.py        ← Automated YouTube uploader (Selenium)
├── make_compilation.py     ← Compilation video builder (ffmpeg + Pillow)
├── rebuild_v3_clean.py     ← Utility to rebuild v3 files cleanly
├── index.html              ← Dashboard - click to preview any simulation
├── template_generator.html ← HTML template playground
└── README.md               ← This documentation
```

---

## 4. The Manifest — simulations_manifest.json

This is the **single source of truth** for every simulation. It is a JSON object with 5 keys (`v1` through `v5`), each containing an array of 15 simulation entries.
