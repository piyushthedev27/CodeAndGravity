#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║   CodeAndGravity — Simulation Idea Generator                    ║
║   Reads existing JSON → Generates new unique ideas via AI API   ║
║   Enforces: no duplicates, safe colors, no dark/glossy themes   ║
╚══════════════════════════════════════════════════════════════════╝

Setup:
  pip install openai anthropic requests colorama

Usage:
  python generate_ideas.py                        # generate 15 new ideas
  python generate_ideas.py --count 5             # generate 5 new ideas
  python generate_ideas.py --version v4          # target version
  python generate_ideas.py --api openai          # choose API
  python generate_ideas.py --api claude          # use Anthropic Claude
  python generate_ideas.py --api gemini          # use Google Gemini
"""

import json
import os
import re
import sys
import time
import argparse
import colorsys
from pathlib import Path
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG — edit these values
# ─────────────────────────────────────────────────────────────────────────────

CONFIG = {
    # API Keys — set here OR as environment variables
    # ENV vars: OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY
    "openai_api_key":    os.getenv("OPENAI_API_KEY",    "YOUR_OPENAI_KEY_HERE"),
    "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY", "YOUR_ANTHROPIC_KEY_HERE"),
    "gemini_api_key":    os.getenv("GEMINI_API_KEY",    "YOUR_GEMINI_KEY_HERE"),

    # Default API to use: "openai" | "claude" | "gemini"
    "default_api": "openai",

    # Models
    "openai_model":    "gpt-4o",
    "anthropic_model": "claude-opus-4-6",
    "gemini_model":    "gemini-1.5-pro",

    # File paths
    "existing_json":  "config/simulations_manifest.json",
    "output_json":    "config/simulations_manifest.json",   # overwrites same file
    "backup_folder":  "backups",

    # Generation defaults
    "default_count":   15,
    "default_version": "v4",

    # ── Color Safety Rules ────────────────────────────────────────
    # Background colors: must be LIGHT (high lightness)
    "bg_min_lightness":  0.88,   # 0.0=black 1.0=white  (must be >= this)
    "bg_max_saturation": 0.25,   # backgrounds must be low saturation (pastel)

    # Accent colors: must be BRIGHT but not too dark or too glossy
    "accent_min_lightness":  0.35,   # not too dark  (>= this)
    "accent_max_lightness":  0.72,   # not too bright/glossy (<= this)
    "accent_min_saturation": 0.55,   # must be saturated (>= this)
    "accent_max_saturation": 0.95,   # not hyper-saturated/glossy (<= this)
}

# ─────────────────────────────────────────────────────────────────────────────
#  APPROVED LISTS — used for validation and prompting
# ─────────────────────────────────────────────────────────────────────────────

APPROVED_BG_COLORS = [
    "#F4F4EC", "#FFF8F0", "#F0F7FF", "#F5FFF5", "#FFFBF0",
    "#FFF0F5", "#F0FFFC", "#FAF0FF", "#FFF5F0", "#F0F4FF",
    "#FFFFF0", "#F5F0FF", "#F0FFF4", "#FFF0E8", "#F0FAFF",
    "#FAFAFA", "#F8F8F8", "#F7F9FC", "#F9FAFB", "#FCFCFC",
    "#FDF6EC", "#FBF3E3", "#FAF0DA", "#FFF9F0", "#FEF5E4",
    "#FFF9C4", "#FFE4E1", "#E1F5FE", "#F3E5F5", "#E8F5E9",
    "#FFF3E0", "#E0F7FA", "#F9FBE7", "#EDE7F6", "#E3F2FD",
]

PATTERNS = {
    "A": "Square grid spacing 80px",
    "B": "Dot grid every 60px",
    "C": "Diagonal lines 45 degrees",
    "D": "Concentric rings from center",
    "E": "Horizontal lines spacing 60px",
    "F": "Vertical lines spacing 60px",
    "G": "Cross-hatch both diagonals",
    "H": "Hexagonal grid radius 50px",
    "I": "Zigzag rows amplitude 20px",
    "J": "Concentric squares from center",
    "K": "Triangle isometric grid size 70px",
    "L": "Plus symbols spacing 70px",
    "M": "Wavy horizontal lines",
    "N": "Sunburst radial 24 lines",
    "O": "Scattered fixed dots 200 points",
}

ACCENT_SETS = {
    "Set A": {"color1": "#FC3A52", "color2": "#08D9D6", "color3": "#F9B208"},
    "Set B": {"color1": "#FF6B35", "color2": "#4ECDC4", "color3": "#45B7D1"},
    "Set C": {"color1": "#E63946", "color2": "#2A9D8F", "color3": "#E9C46A"},
    "Set D": {"color1": "#FF4D6D", "color2": "#06D6A0", "color3": "#FFD166"},
    "Set E": {"color1": "#F72585", "color2": "#4CC9F0", "color3": "#FFBE0B"},
    "Set F": {"color1": "#E76F51", "color2": "#2EC4B6", "color3": "#FFBF69"},
    "Set G": {"color1": "#D62828", "color2": "#457B9D", "color3": "#F4A261"},
    "Set H": {"color1": "#C77DFF", "color2": "#06D6A0", "color3": "#FF9F1C"},
    "Set I": {"color1": "#FF006E", "color2": "#3A86FF", "color3": "#FFBE0B"},
    # v2 sets
    "Set V2-A": {"color1": "#E63946", "color2": "#2A9D8F", "color3": "#E9C46A"},
    "Set V2-B": {"color1": "#264653", "color2": "#2A9D8F", "color3": "#E9C46A"},
    "Set V2-C": {"color1": "#E76F51", "color2": "#457B9D", "color3": "#E9C46A"},
    "Set V2-D": {"color1": "#6D6875", "color2": "#E63946", "color3": "#F4A261"},
    "Set V2-E": {"color1": "#1D3557", "color2": "#457B9D", "color3": "#E63946"},
    "Set V2-F": {"color1": "#2D6A4F", "color2": "#52B788", "color3": "#F9C74F"},
    # v3 sets
    "Set V3-A": {"color1": "#E63946", "color2": "#F4A261", "color3": "#2A9D8F"},
    "Set V3-B": {"color1": "#BC4749", "color2": "#A7C957", "color3": "#6A994E"},
    "Set V3-C": {"color1": "#D62828", "color2": "#F4A261", "color3": "#457B9D"},
    "Set V3-D": {"color1": "#CB4B16", "color2": "#859900", "color3": "#268BD2"},
    # v4 sets
    "Set V4-A": {"color1": "#FF0000", "color2": "#0000FF", "color3": "#FFFF00"},
    "Set V4-B": {"color1": "#FF4800", "color2": "#00B4D8", "color3": "#FFD60A"},
    "Set V4-C": {"color1": "#E63946", "color2": "#4361EE", "color3": "#F9C74F"},
    "Set V4-D": {"color1": "#FF006E", "color2": "#8338EC", "color3": "#FB5607"},
    "Set V4-E": {"color1": "#FF5400", "color2": "#00B4D8", "color3": "#CCFF00"},
    "Set V4-F": {"color1": "#D00000", "color2": "#0077B6", "color3": "#FFDD00"},
}

MOODS = ["bouncy", "relaxed", "epic", "chaos", "minimal", "energetic", "dreamy", "tense"]

VERSION_STYLES = {
    "v1": "Retro Pixel Art — chunky hard-edged 8-bit arcade feel",
    "v2": "Clean Modern Minimal — premium iOS app, Swiss design, spacious",
    "v3": "Soft Paper Sketch — hand-drawn sketchbook, organic, warm cream",
    "v4": "Bold Comic Pop — Marvel comic panel, loud, fun, halftone, POW!",
}


# ─────────────────────────────────────────────────────────────────────────────
#  COLOR VALIDATION
# ─────────────────────────────────────────────────────────────────────────────

def hex_to_hsl(hex_color: str) -> tuple:
    """Convert hex color to HSL (hue, saturation, lightness) 0-1 range."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) != 6:
        return (0, 0, 0.5)
    r = int(hex_color[0:2], 16) / 255
    g = int(hex_color[2:4], 16) / 255
    b = int(hex_color[4:6], 16) / 255
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return (h, s, l)


def is_valid_bg_color(hex_color: str) -> tuple:
    """
    Validate background color.
    Returns (is_valid: bool, reason: str)
    Rules:
      - High lightness (near white) >= 0.88
      - Low saturation (pastel) <= 0.25
    """
    h, s, l = hex_to_hsl(hex_color)

    if l < CONFIG["bg_min_lightness"]:
        return False, f"Too dark (lightness={l:.2f}, min={CONFIG['bg_min_lightness']})"

    if s > CONFIG["bg_max_saturation"]:
        return False, f"Too saturated/vivid for bg (saturation={s:.2f}, max={CONFIG['bg_max_saturation']})"

    return True, "OK"


def is_valid_accent_color(hex_color: str, label: str = "accent") -> tuple:
    """
    Validate accent color.
    Returns (is_valid: bool, reason: str)
    Rules:
      - Not too dark: lightness >= 0.35
      - Not too light/glossy: lightness <= 0.72
      - Must be saturated: saturation >= 0.55
      - Not hyper-saturated: saturation <= 0.95
    """
    h, s, l = hex_to_hsl(hex_color)

    if l < CONFIG["accent_min_lightness"]:
        return False, f"{label} too dark (lightness={l:.2f}, min={CONFIG['accent_min_lightness']})"

    if l > CONFIG["accent_max_lightness"]:
        return False, f"{label} too light/glossy (lightness={l:.2f}, max={CONFIG['accent_max_lightness']})"

    if s < CONFIG["accent_min_saturation"]:
        return False, f"{label} not saturated enough (saturation={s:.2f}, min={CONFIG['accent_min_saturation']})"

    if s > CONFIG["accent_max_saturation"]:
        return False, f"{label} too glossy/neon (saturation={s:.2f}, max={CONFIG['accent_max_saturation']})"

    return True, "OK"


def validate_simulation_colors(sim: dict) -> list:
    """Validate all colors in a simulation entry. Returns list of error strings."""
    errors = []

    # Background
    bg = sim.get("bgColor", "")
    valid, reason = is_valid_bg_color(bg)
    if not valid:
        errors.append(f"bgColor {bg}: {reason}")

    # Accent colors
    for key in ["color1", "color2", "color3"]:
        c = sim.get(key, "")
        if c:
            valid, reason = is_valid_accent_color(c, key)
            if not valid:
                errors.append(f"{key} {c}: {reason}")

    return errors


# ─────────────────────────────────────────────────────────────────────────────
#  EXISTING DATA ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────

def load_existing_json(filepath: str) -> dict:
    """Load existing manifest JSON file."""
    path = Path(filepath)
    if not path.exists():
        print(f"  [INFO] No existing file at {filepath} — starting fresh")
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def analyze_existing(data: dict) -> dict:
    """
    Analyze existing JSON and extract all used values.
    Returns a summary dict for use in the AI prompt.
    """
    used_titles       = set()
    used_patterns     = set()
    used_accent_sets  = set()
    used_bg_colors    = set()
    used_moods        = {}
    used_mechanics    = []
    all_sims          = []

    for version, sims in data.items():
        if not isinstance(sims, list):
            continue
        for sim in sims:
            t = sim.get("title", "").strip().lower()
            if t:
                used_titles.add(t)

            p = sim.get("pattern", "")
            if p:
                used_patterns.add(p)

            a = sim.get("accent_set", "")
            if a:
                used_accent_sets.add(a)

            bg = sim.get("bgColor", "")
            if bg:
                used_bg_colors.add(bg)

            m = sim.get("mood", "")
            if m:
                used_moods[m] = used_moods.get(m, 0) + 1

            mech = sim.get("special_mechanic", "")
            if mech:
                used_mechanics.append(mech[:80])  # truncate for prompt

            all_sims.append({
                "title":   sim.get("title", ""),
                "version": version,
                "mood":    sim.get("mood", ""),
                "pattern": sim.get("pattern", ""),
            })

    total = len(all_sims)

    # Available (unused) patterns for each version
    all_pattern_letters = set(PATTERNS.keys())

    return {
        "total_existing":   total,
        "used_titles":      sorted(list(used_titles)),
        "used_patterns":    sorted(list(used_patterns)),
        "used_accent_sets": sorted(list(used_accent_sets)),
        "used_bg_colors":   sorted(list(used_bg_colors)),
        "mood_distribution": used_moods,
        "sample_mechanics": used_mechanics[:20],  # first 20 for context
        "all_patterns":     PATTERNS,
        "versions_present": list(data.keys()),
    }


# ─────────────────────────────────────────────────────────────────────────────
#  PROMPT BUILDER
# ─────────────────────────────────────────────────────────────────────────────

def build_prompt(analysis: dict, version: str, count: int, start_num: int) -> str:
    """Build the AI prompt with full context and constraints."""

    used_titles_str    = "\n".join(f"  - {t}" for t in analysis["used_titles"])
    used_patterns_str  = ", ".join(analysis["used_patterns"])
    used_sets_str      = ", ".join(analysis["used_accent_sets"])
    used_bg_str        = ", ".join(analysis["used_bg_colors"])
    mood_dist_str      = json.dumps(analysis["mood_distribution"], indent=2)
    sample_mech_str    = "\n".join(f"  - {m}" for m in analysis["sample_mechanics"])
    version_style      = VERSION_STYLES.get(version, "Unknown style")
    total              = analysis["total_existing"]

    # Patterns still available
    all_p = set(PATTERNS.keys())
    used_p = set(analysis["used_patterns"])
    free_p = all_p - used_p
    free_p_str = ", ".join(f"{k}={PATTERNS[k]}" for k in sorted(free_p)) if free_p else "All used — can reuse but prefer fresh combos"

    # Mood guidance — suggest underused moods
    all_moods_set = set(MOODS)
    used_moods_set = set(analysis["mood_distribution"].keys())
    rare_moods = all_moods_set - used_moods_set
    rare_moods_str = ", ".join(rare_moods) if rare_moods else "all moods used equally"

    # Accent sets available
    all_sets = set(ACCENT_SETS.keys())
    used_sets = set(analysis["used_accent_sets"])
    free_sets = all_sets - used_sets
    free_sets_str = ", ".join(sorted(free_sets)) if free_sets else "All used — pick fresh combos"

    prompt = f"""You are a creative director for CodeAndGravity, a YouTube Shorts physics simulation channel.

════════════════════════════════════════════════════════════
  YOUR TASK
════════════════════════════════════════════════════════════
Generate exactly {count} NEW physics simulation ideas for version {version}.
They must be formatted as a JSON array.
Starting number: {start_num:02d}

════════════════════════════════════════════════════════════
  VERSION STYLE: {version}
════════════════════════════════════════════════════════════
{version_style}

════════════════════════════════════════════════════════════
  EXISTING SIMULATIONS ({total} total) — DO NOT REPEAT
════════════════════════════════════════════════════════════
These titles/concepts already exist. Generate completely different ideas:
{used_titles_str}

Sample mechanics already used (be different):
{sample_mech_str}

════════════════════════════════════════════════════════════
  STRICT COLOR RULES
════════════════════════════════════════════════════════════

BACKGROUND COLOR (bgColor):
  ✅ Must be LIGHT near-white pastel ONLY
  ✅ High lightness (>= 88%) — almost white
  ✅ Very low saturation (<= 25%) — barely tinted
  ❌ NO dark backgrounds (lightness < 88%)
  ❌ NO medium or vivid backgrounds
  ❌ NO gradients

  Already used bgColors (pick DIFFERENT ones):
  {used_bg_str}

  Approved safe choices:
  #F4F4EC, #FFF8F0, #F0F7FF, #F5FFF5, #FFFBF0,
  #FFF0F5, #F0FFFC, #FAF0FF, #FFF5F0, #F0F4FF,
  #FFFFF0, #F5F0FF, #F0FFF4, #FFF0E8, #F0FAFF,
  #FAFAFA, #F7F9FC, #FDF6EC, #FBF3E3, #FFF9C4

ACCENT COLORS (color1, color2, color3):
  ✅ Bright and saturated — vibrant but natural
  ✅ Medium lightness: 35%–72% (not too dark, not too pale)
  ✅ Good saturation: 55%–95%
  ❌ NO very dark colors (lightness < 35%) — no near-black
  ❌ NO very pale washed-out colors (lightness > 72%)
  ❌ NO hyper-neon/glossy colors (saturation > 95%)
  ❌ NO pure white or pure black as accents

  Low glossy IS OK. Slightly dark IS OK. Moderate is best.
  Think: material design colors, not fluorescent highlighters.

  Already used accent sets:
  {used_sets_str}

  Prefer unused sets: {free_sets_str}

════════════════════════════════════════════════════════════
  PATTERN RULES
════════════════════════════════════════════════════════════
Each sim needs ONE background pattern (subtle, opacity 0.04-0.08).
Prefer patterns not already used in this version.

Already used patterns: {used_patterns_str}
Preferred (less used): {free_p_str}

All patterns available:
A=Square grid, B=Dot grid, C=Diagonal lines, D=Concentric rings,
E=Horizontal lines, F=Vertical lines, G=Cross-hatch, H=Hexagonal grid,
I=Zigzag rows, J=Concentric squares, K=Triangle isometric, L=Plus symbols,
M=Wavy lines, N=Sunburst radial, O=Scattered fixed dots

════════════════════════════════════════════════════════════
  MOOD RULES
════════════════════════════════════════════════════════════
Current mood distribution: {mood_dist_str}
Moods rarely used (prioritize these): {rare_moods_str}
Available moods: bouncy, relaxed, epic, chaos, minimal, energetic, dreamy, tense

Distribute moods evenly across the {count} new simulations.

════════════════════════════════════════════════════════════
  PHYSICS IDEAS — what to generate
════════════════════════════════════════════════════════════
Create diverse, SATISFYING physics simulations using:
  - Matter.js: rigid bodies, constraints, pendulums, collisions
  - Mathematical: sorting algorithms, cellular automata, flocking
  - Particle systems: sand, fluid, snow, fire (manual math)
  - Hybrid: physics + procedural patterns

Good simulation concepts (not yet used — get creative):
  Spinning shapes with trapped balls, chain reactions, gravity puzzles,
  fluid dynamics, fractal growth, ant colonies, cloth tearing,
  acoustic resonance, magnets, catapults, billiards, pinwheels,
  gyroscopes, bubble clusters, crystal growth, wave interference,
  trebuchets, yo-yos, spinning tops, gear trains, spring mazes

What makes a good sim:
  ✅ Visually satisfying and mesmerizing
  ✅ Has a clear loop or reset cycle
  ✅ Sound reacts to physics events
  ✅ Unique mechanic not already in the list above
  ✅ Works well in 1080x1920 portrait format

════════════════════════════════════════════════════════════
  REQUIRED JSON FORMAT (EXACT — no deviations)
════════════════════════════════════════════════════════════
Return ONLY a JSON array. No markdown, no code fences, no explanation.
Start with [ and end with ]

Each object must have exactly these fields:
{{
  "num": "01",
  "title": "Simulation Title",
  "file": "simulations/{version}/01_simulation_title_{version}.html",
  "mood": "epic",
  "bgColor": "#F0F7FF",
  "pattern": "D",
  "pattern_name": "Concentric rings from center",
  "accent_set": "Set G",
  "color1": "#D62828",
  "color2": "#457B9D",
  "color3": "#F4A261",
  "physics_setup": "Detailed description of Matter.js bodies, constraints, static shapes",
  "special_mechanic": "What makes this sim unique, satisfying, and looping",
  "tone_mood": "epic",
  "matter_bodies": "Count of dynamic + static bodies or Mathematical only"
}}

Rules for the file field:
  - num is zero-padded: "01", "02", etc starting from {start_num:02d}
  - file slug: lowercase title, spaces→underscores, no special chars
  - Example: "simulations/{version}/03_marble_race_{version}.html"

Generate exactly {count} objects in the array now:"""

    return prompt


# ─────────────────────────────────────────────────────────────────────────────
#  API CALLERS
# ─────────────────────────────────────────────────────────────────────────────

def call_openai(prompt: str) -> str:
    """Call OpenAI GPT API."""
    try:
        from openai import OpenAI
    except ImportError:
        print("  [ERROR] openai package not installed. Run: pip install openai")
        sys.exit(1)

    client = OpenAI(api_key=CONFIG["openai_api_key"])
    print(f"  [API] Calling OpenAI {CONFIG['openai_model']}...")

    response = client.chat.completions.create(
        model=CONFIG["openai_model"],
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a creative physics simulation designer. "
                    "You output ONLY valid JSON arrays, nothing else. "
                    "No markdown fences, no explanation text, just the raw JSON array."
                )
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.85,
        max_tokens=8000,
    )
    return response.choices[0].message.content.strip()


def call_claude(prompt: str) -> str:
    """Call Anthropic Claude API."""
    try:
        import anthropic
    except ImportError:
        print("  [ERROR] anthropic package not installed. Run: pip install anthropic")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=CONFIG["anthropic_api_key"])
    print(f"  [API] Calling Anthropic {CONFIG['anthropic_model']}...")

    message = client.messages.create(
        model=CONFIG["anthropic_model"],
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
        system=(
            "You are a creative physics simulation designer. "
            "You output ONLY valid JSON arrays. "
            "No markdown, no code fences, no explanation. Just the raw JSON array starting with [ and ending with ]."
        )
    )
    return message.content[0].text.strip()


def call_gemini(prompt: str) -> str:
    """Call Google Gemini API."""
    try:
        import google.generativeai as genai
    except ImportError:
        print("  [ERROR] google-generativeai not installed. Run: pip install google-generativeai")
        sys.exit(1)

    genai.configure(api_key=CONFIG["gemini_api_key"])
    model = genai.GenerativeModel(CONFIG["gemini_model"])
    print(f"  [API] Calling Google {CONFIG['gemini_model']}...")

    full_prompt = (
        "You are a creative physics simulation designer. "
        "Output ONLY valid JSON arrays — no markdown, no code fences, no explanation.\n\n"
        + prompt
    )
    response = model.generate_content(full_prompt)
    return response.text.strip()


def call_api(prompt: str, api: str) -> str:
    """Route to the correct API."""
    if api == "openai":
        return call_openai(prompt)
    elif api == "claude":
        return call_claude(prompt)
    elif api == "gemini":
        return call_gemini(prompt)
    else:
        print(f"  [ERROR] Unknown API: {api}. Choose: openai, claude, gemini")
        sys.exit(1)


# ─────────────────────────────────────────────────────────────────────────────
#  JSON PARSING & CLEANING
# ─────────────────────────────────────────────────────────────────────────────

def clean_json_response(raw: str) -> str:
    """Strip markdown fences and other non-JSON wrapping from API response."""
    # Remove ```json ... ``` or ``` ... ```
    raw = re.sub(r"```(?:json)?\s*", "", raw)
    raw = re.sub(r"```\s*$", "", raw, flags=re.MULTILINE)

    # Find the JSON array
    start = raw.find('[')
    end   = raw.rfind(']')
    if start != -1 and end != -1:
        return raw[start:end+1]

    return raw.strip()


def parse_response(raw: str) -> list:
    """Parse and validate the JSON response from the AI."""
    cleaned = clean_json_response(raw)

    try:
        data = json.loads(cleaned)
        if not isinstance(data, list):
            raise ValueError("Response is not a JSON array")
        return data
    except json.JSONDecodeError as e:
        print(f"  [ERROR] JSON parse failed: {e}")
        print(f"  [DEBUG] Raw response (first 500 chars):\n{raw[:500]}")
        return []


# ─────────────────────────────────────────────────────────────────────────────
#  VALIDATION & DEDUPLICATION
# ─────────────────────────────────────────────────────────────────────────────

REQUIRED_FIELDS = [
    "num", "title", "file", "mood", "bgColor", "pattern",
    "pattern_name", "accent_set", "color1", "color2", "color3",
    "physics_setup", "special_mechanic", "tone_mood", "matter_bodies"
]


def validate_and_fix(sims: list, analysis: dict, version: str, start_num: int) -> tuple:
    """
    Validate generated simulations.
    Returns (valid_sims, rejected_sims, warnings)
    """
    valid    = []
    rejected = []
    warnings = []

    existing_titles = set(t.lower() for t in analysis["used_titles"])
    seen_titles_this_batch = set()

    for i, sim in enumerate(sims):
        issues  = []
        fixed   = dict(sim)
        num_str = str(start_num + i).zfill(2)

        # ── Fix num ──────────────────────────────────────────────
        fixed["num"] = num_str

        # ── Check required fields ────────────────────────────────
        for field in REQUIRED_FIELDS:
            if field not in fixed or not fixed[field]:
                issues.append(f"Missing field: {field}")
                if field == "num":
                    fixed["num"] = num_str
                elif field == "tone_mood":
                    fixed["tone_mood"] = fixed.get("mood", "bouncy")
                elif field == "matter_bodies":
                    fixed["matter_bodies"] = "Unknown"

        # ── Check title uniqueness ───────────────────────────────
        title_lower = fixed.get("title", "").strip().lower()
        if not title_lower:
            issues.append("Empty title")
        elif title_lower in existing_titles:
            issues.append(f"Title already exists: '{fixed['title']}'")
        elif title_lower in seen_titles_this_batch:
            issues.append(f"Duplicate title in batch: '{fixed['title']}'")
        else:
            seen_titles_this_batch.add(title_lower)

        # ── Check mood ────────────────────────────────────────────
        if fixed.get("mood", "") not in MOODS:
            old = fixed.get("mood", "")
            fixed["mood"] = "bouncy"
            warnings.append(f"Sim {num_str}: Invalid mood '{old}' → set to 'bouncy'")

        if fixed.get("tone_mood", "") not in MOODS:
            fixed["tone_mood"] = fixed["mood"]

        # ── Check pattern ─────────────────────────────────────────
        pat = fixed.get("pattern", "")
        if pat not in PATTERNS:
            warnings.append(f"Sim {num_str}: Unknown pattern '{pat}'")
        else:
            # Auto-set pattern_name from pattern letter
            fixed["pattern_name"] = PATTERNS[pat]

        # ── Fix file path ─────────────────────────────────────────
        if "title" in fixed:
            slug = re.sub(r'[^a-z0-9]+', '_', fixed["title"].lower()).strip('_')
            expected_file = f"simulations/{version}/{num_str}_{slug}_{version}.html"
            if not fixed.get("file", "").startswith(f"simulations/{version}/"):
                fixed["file"] = expected_file
                warnings.append(f"Sim {num_str}: Fixed file path → {expected_file}")

        # ── Validate colors ───────────────────────────────────────
        color_errors = validate_simulation_colors(fixed)
        if color_errors:
            for err in color_errors:
                issues.append(f"Color issue: {err}")

        # ── Decision ──────────────────────────────────────────────
        if issues:
            rejected.append({"sim": fixed, "issues": issues})
        else:
            valid.append(fixed)

    return valid, rejected, warnings


# ─────────────────────────────────────────────────────────────────────────────
#  BACKUP & SAVE
# ─────────────────────────────────────────────────────────────────────────────

def backup_existing(filepath: str):
    """Create a timestamped backup before overwriting."""
    path = Path(filepath)
    if not path.exists():
        return

    backup_dir = Path(CONFIG["backup_folder"])
    backup_dir.mkdir(exist_ok=True)

    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"manifest_backup_{timestamp}.json"
    backup_path = backup_dir / backup_name

    import shutil
    shutil.copy2(path, backup_path)
    print(f"  [BACKUP] Saved backup → {backup_path}")


def save_json(data: dict, filepath: str):
    """Save the updated JSON manifest."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  [SAVED] → {filepath}")


# ─────────────────────────────────────────────────────────────────────────────
#  PRETTY PRINT SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

def print_summary(valid: list, rejected: list, warnings: list, version: str):
    """Print a colored summary of results."""
    print()
    print("═" * 60)
    print(f"  GENERATION SUMMARY — {version}")
    print("═" * 60)
    print(f"  ✅ Valid simulations generated : {len(valid)}")
    print(f"  ❌ Rejected (had issues)       : {len(rejected)}")
    print(f"  ⚠️  Warnings (auto-fixed)       : {len(warnings)}")

    if valid:
        print()
        print("  ACCEPTED:")
        for s in valid:
            print(f"    [{s['num']}] {s['title']:<30} mood={s['mood']:<10} pattern={s['pattern']}  bg={s['bgColor']}")

    if rejected:
        print()
        print("  REJECTED:")
        for r in rejected:
            sim    = r["sim"]
            issues = r["issues"]
            print(f"    [{sim.get('num','??')}] {sim.get('title','?')}")
            for issue in issues:
                print(f"         ✗ {issue}")

    if warnings:
        print()
        print("  WARNINGS (auto-fixed):")
        for w in warnings:
            print(f"    ⚠ {w}")

    print("═" * 60)


# ─────────────────────────────────────────────────────────────────────────────
#  RETRY LOGIC
# ─────────────────────────────────────────────────────────────────────────────

def generate_with_retry(prompt: str, api: str, max_retries: int = 3) -> list:
    """Call API with retry on failure."""
    for attempt in range(1, max_retries + 1):
        try:
            raw = call_api(prompt, api)
            sims = parse_response(raw)
            if sims:
                return sims
            else:
                print(f"  [RETRY] Attempt {attempt}: Empty response, retrying...")
        except Exception as e:
            print(f"  [RETRY] Attempt {attempt} failed: {e}")
            if attempt < max_retries:
                wait = attempt * 5
                print(f"  [RETRY] Waiting {wait}s before retry...")
                time.sleep(wait)

    print("  [ERROR] All retries failed")
    return []


# ─────────────────────────────────────────────────────────────────────────────
#  COLOR PREVIEW TOOL (bonus utility)
# ─────────────────────────────────────────────────────────────────────────────

def preview_colors(hex_list: list):
    """Print color validation results for a list of hex colors."""
    print("\nColor Validation Preview:")
    print("-" * 50)
    for hex_c in hex_list:
        h, s, l = hex_to_hsl(hex_c)
        bg_valid, bg_reason  = is_valid_bg_color(hex_c)
        ac_valid, ac_reason  = is_valid_accent_color(hex_c)
        print(f"  {hex_c}  H={h:.2f} S={s:.2f} L={l:.2f}")
        print(f"    As BG:     {'✅' if bg_valid else '❌'} {bg_reason}")
        print(f"    As Accent: {'✅' if ac_valid else '❌'} {ac_reason}")


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="CodeAndGravity — AI Simulation Idea Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_ideas.py
  python generate_ideas.py --count 5 --version v4
  python generate_ideas.py --api claude --count 15 --version v2
  python generate_ideas.py --preview-colors "#F0F7FF" "#D62828" "#1A1A2E"
        """
    )
    parser.add_argument("--count",   type=int, default=CONFIG["default_count"],
                        help="Number of ideas to generate (default: 15)")
    parser.add_argument("--version", type=str, default=CONFIG["default_version"],
                        choices=["v1", "v2", "v3", "v4"],
                        help="Version to generate for (default: v4)")
    parser.add_argument("--api",     type=str, default=CONFIG["default_api"],
                        choices=["openai", "claude", "gemini"],
                        help="AI API to use (default: openai)")
    parser.add_argument("--input",   type=str, default=CONFIG["existing_json"],
                        help="Input JSON manifest path")
    parser.add_argument("--output",  type=str, default=CONFIG["output_json"],
                        help="Output JSON manifest path")
    parser.add_argument("--no-backup", action="store_true",
                        help="Skip backup of existing file")
    parser.add_argument("--preview-colors", nargs="+", metavar="HEX",
                        help="Preview color validation for hex values and exit")
    parser.add_argument("--dry-run", action="store_true",
                        help="Generate and validate but don't save to file")

    args = parser.parse_args()

    # ── Color preview mode ────────────────────────────────────────
    if args.preview_colors:
        preview_colors(args.preview_colors)
        return

    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║   CodeAndGravity — Simulation Idea Generator                ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"  API      : {args.api}")
    print(f"  Version  : {args.version}")
    print(f"  Count    : {args.count}")
    print(f"  Input    : {args.input}")
    print(f"  Output   : {args.output}")
    print()

    # ── Step 1: Load existing data ────────────────────────────────
    print("[1/5] Loading existing manifest...")
    existing_data = load_existing_json(args.input)
    analysis      = analyze_existing(existing_data)
    total_existing = analysis["total_existing"]
    print(f"  Found {total_existing} existing simulations across versions: {analysis['versions_present']}")

    # ── Step 2: Determine start number ───────────────────────────
    version_sims  = existing_data.get(args.version, [])
    start_num     = len(version_sims) + 1
    print(f"  {args.version} currently has {len(version_sims)} sims → new sims start at {start_num:02d}")

    # ── Step 3: Build prompt ──────────────────────────────────────
    print("[2/5] Building AI prompt...")
    prompt = build_prompt(analysis, args.version, args.count, start_num)
    print(f"  Prompt built ({len(prompt)} chars)")

    # ── Step 4: Call API ──────────────────────────────────────────
    print(f"[3/5] Calling {args.api} API...")
    raw_sims = generate_with_retry(prompt, args.api, max_retries=3)

    if not raw_sims:
        print("  [ERROR] Failed to generate ideas. Check your API key and try again.")
        sys.exit(1)

    print(f"  Received {len(raw_sims)} raw simulations from API")

    # ── Step 5: Validate ──────────────────────────────────────────
    print("[4/5] Validating and checking for duplicates...")
    valid, rejected, warnings = validate_and_fix(raw_sims, analysis, args.version, start_num)

    print_summary(valid, rejected, warnings, args.version)

    if not valid:
        print("\n  [ERROR] No valid simulations generated. Try again.")
        sys.exit(1)

    # ── Step 6: Save ──────────────────────────────────────────────
    if args.dry_run:
        print("\n[DRY RUN] Not saving. Use without --dry-run to save.")
        return

    print("[5/5] Saving to manifest...")

    if not args.no_backup:
        backup_existing(args.output)

    # Merge valid sims into existing data
    if args.version not in existing_data:
        existing_data[args.version] = []

    existing_data[args.version].extend(valid)
    save_json(existing_data, args.output)

    print()
    print(f"  ✅ Done! Added {len(valid)} new simulations to {args.version}")
    print(f"  📁 Saved → {args.output}")
    print()


if __name__ == "__main__":
    main()
