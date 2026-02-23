# Wingman

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey.svg)]()
[![GitHub stars](https://img.shields.io/github/stars/UditSankhadasariya/Wingman?style=social)](https://github.com/UditSankhadasariya/Wingman)

**Your AI wingman for dating apps. It swipes so you don't have to** -- Wingman is a free and open-source AI dating app automation tool written in Python.

> Currently built for **[Dil Mil](https://dilmil.co/)** -- the South Asian dating app. Hinge and Bumble support is planned.

You know what a wingman does -- scopes the room, filters the noise, and points you to the people worth your time. Wingman does exactly that, but for your dating apps. It runs on your laptop, connects to your Android phone wirelessly, and takes over the swiping. It watches every profile that comes through, evaluates it against your criteria, and swipes -- all while your phone just sits on the table. You show up for the conversations that matter.

<div align="center">

[![Watch the demo](https://img.youtube.com/vi/ZsM1gVjIWfY/0.jpg)](https://youtube.com/shorts/ZsM1gVjIWfY)

**[▶ Watch the Demo](https://youtube.com/shorts/ZsM1gVjIWfY)**

</div>

---

## Table of Contents

- [The Problem](#the-problem)
- [How It Works](#how-it-works)
- [Why Use Wingman](#why-use-wingman)
- [How Wingman Is Different](#how-wingman-is-different)
- [Quick Start](#quick-start)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Documentation](#documentation)
- [Roadmap](#roadmap)
- [FAQ](#faq)
- [License](#license)

---

## The Problem

Dating apps throw hundreds of profiles at you. Most will not be a match. But you still have to look at each one, scroll through their photos, read their bio, and make a call -- LIKE or PASS. Over and over. It is exhausting, it is repetitive, and after a while you either stop being selective or stop opening the app altogether.

## How It Works

Wingman performs AI-powered swiping in 5 steps, automating the entire profile evaluation and swiping process:

1. **Scrolls through the profile** -- reaches into your phone via ADB automation and scrolls through photos and bio text, just like you would.
2. **Captures screenshots** -- pulls multiple screenshots back to your laptop (configurable: 1-10 per profile).
3. **AI vision analysis** -- sends screenshots to an AI vision model (Claude vision or Gemini vision) that reads and understands the photos, bio, and profile details.
4. **Decides LIKE or PASS** -- the AI evaluates everything against your written criteria file and returns a structured decision with reasoning.
5. **Executes the swipe** -- Wingman reaches back into your phone and performs the swipe with human-like swiping behavior. Next profile loads. Repeat.

It is not a matching algorithm. It does not decide who you see. Your dating app still does that. Wingman just does the tedious part -- evaluating and swiping through every profile so you do not have to sit there doing it yourself.

**You set the standards. Wingman enforces them.**

## Why Use Wingman

- **Saves hours of mindless swiping** -- it does the repetitive work while you do literally anything else
- **Consistent standards** -- profile #300 gets the same attention as profile #1, no swipe fatigue
- **You set the rules** -- your criteria file controls everything: dealbreakers, preferences, what to look for in photos and bios
- **Stay in the loop or do not** -- approve each swipe manually (human-in-the-loop mode), or turn on full autopilot
- **Human-like swiping behavior that will not get you flagged** -- simulates real human behavior with Gaussian-distributed timing, randomized scroll speeds, photo zoom gestures, natural reading pauses, jittered swipe coordinates, micro-pauses between actions, and session breaks so the app never sees bot-like patterns
- **45+ configurable parameters** -- fine-tune every aspect of timing, scrolling, gesture coordinates, session length, and anti-detection behavior
- **Works with any dating app on screen** -- it sees whatever is on your phone's screen via screenshots, no app-specific API integration or reverse engineering needed

## How Wingman Is Different

Most dating app bots and automated swiping tools take one of two approaches: they either reverse-engineer a dating app's private API (which breaks with every app update and risks account bans), or they use hardcoded rules like "swipe right on everyone" without actually understanding the profile.

Wingman takes a fundamentally different approach:

| Feature | Typical dating app bots | Wingman |
|---|---|---|
| **Profile understanding** | Hardcoded rules or no evaluation | AI vision models (Claude, Gemini) read photos and text like a human |
| **How it interacts with the app** | Reverse-engineered APIs or injected code | Screen reading via ADB screenshots -- works with any app, no hacking |
| **Criteria** | Simple filters (age, distance) | Free-form natural language criteria file -- describe exactly what you want |
| **Anti-detection** | Usually none | 45+ parameters for Gaussian-distributed timing, jittered coordinates, session breaks, photo zoom simulation |
| **App compatibility** | Locked to one app's API | App-agnostic -- reads whatever is on screen |
| **Open source** | Rarely | MIT licensed, fully open source |

Wingman uses AI vision models to perform genuine dating profile evaluation -- the same way you would look at a profile and decide. It does not need to know anything about an app's internal structure. If you can see it on screen, Wingman can evaluate it.

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/UditSankhadasariya/Wingman.git
cd Wingman

# 2. Install dependencies
pip install -r requirements.txt

# 3. Connect your Android phone via ADB (see docs/ADB_SETUP.md)
adb devices   # verify your phone appears

# 4. Copy example configs and edit with your preferences
cp config.example.yaml config.yaml
cp criteria.example.txt criteria.txt
# Edit criteria.txt with your swiping preferences, then:
python -m wingman
```

## Requirements

- **Computer**: macOS, Linux, or Windows
- **Phone**: Android with USB Debugging enabled, on the same WiFi network (or connected via USB)
- **Python**: 3.9 or higher
- **ADB**: Android Debug Bridge ([installation guide](docs/ADB_SETUP.md))
- **AI provider** (pick one):
  - [Claude](docs/CLAUDE_SETUP.md) (Anthropic) -- uses Claude vision for profile analysis
  - [Gemini](docs/GEMINI_SETUP.md) (Google) -- uses Gemini vision for profile analysis

## Configuration

Wingman uses a three-tier configuration system, where each tier overrides the previous:

```
CLI arguments  >  Environment variables (WINGMAN_ prefix)  >  config.yaml  >  Built-in defaults
```

Key settings in `config.yaml`:

```yaml
provider: claude                  # "claude" or "gemini"
provider_model: sonnet            # claude: sonnet/haiku | gemini: gemini-2.5-flash/gemini-2.5-pro
criteria_file: criteria.txt       # your swiping criteria (plain text prompt)
full_autopilot: false             # true = no human confirmation needed
screenshots_per_profile: 2        # screenshots captured per profile
session_duration_mean_min: 10     # average session length (Gaussian-distributed)
max_profiles_per_session: 50      # profiles before mandatory break
```

All timing parameters use Gaussian distribution with configurable mean and standard deviation for natural, human-like behavior. See the full [Configuration Reference](docs/CONFIGURATION.md) for all 45+ parameters.

## Documentation

| Guide | Description |
|---|---|
| [ADB Setup](docs/ADB_SETUP.md) | Connect your Android phone via USB or WiFi |
| [Claude Setup](docs/CLAUDE_SETUP.md) | Configure Claude as your AI provider |
| [Gemini Setup](docs/GEMINI_SETUP.md) | Configure Gemini as your AI provider |
| [Configuration](docs/CONFIGURATION.md) | Full reference for all 45+ configurable parameters |
| [Roadmap](docs/ROADMAP.md) | Upcoming features and planned improvements |

## Roadmap

- **More dating apps** -- Hinge and Bumble support planned
- **iPhone support** -- iOS device control (currently Android only via ADB)
- **More AI providers** -- expand beyond Claude and Gemini
- **Smarter evaluation** -- multi-dimensional profile analysis with face embeddings, appearance scoring, bio quality analysis, and learning from your past swipe history

See the full [Roadmap](docs/ROADMAP.md) for details.

## FAQ

### What is Wingman?

Wingman is an open-source, AI-powered dating app auto-swiper. It is a Python tool that connects to your Android phone via ADB, captures screenshots of dating app profiles, sends them to an AI vision model (Claude or Gemini) for evaluation, and performs automated swiping based on your custom criteria. It is free, open source, and licensed under MIT.

### Which dating apps does Wingman support?

Wingman currently has built-in support for Dil Mil, the South Asian dating app. However, because it works by reading whatever is on your phone's screen (via ADB screenshots rather than app-specific APIs), it can technically work with any dating app. Dedicated support for Hinge and Bumble is on the roadmap, which will include app-specific UI navigation and profile parsing optimized for each app.

### Is Wingman safe to use? Will I get banned?

Wingman is designed with anti-detection as a core priority. It simulates human-like swiping behavior using 45+ configurable parameters: Gaussian-distributed timing for reading pauses and post-swipe delays, jittered touch coordinates so no two swipes hit the exact same pixel, randomized scroll speeds with occasional correction scrolls and fidget scrolls, random photo zoom gestures (double-tap to zoom in, hold, zoom out), micro-pauses between sub-actions, and session breaks with configurable duration. All interactions go through standard ADB input commands -- the same interface a human's finger uses. That said, no automation tool can guarantee zero risk. Use responsibly.

### What AI models does Wingman use?

Wingman supports two AI providers for dating profile evaluation:

- **Claude** (by Anthropic) -- models include Claude Sonnet and Claude Haiku, using Claude vision to analyze profile screenshots
- **Gemini** (by Google) -- models include Gemini 2.5 Flash and Gemini 2.5 Pro, using Gemini vision to analyze profile screenshots

You choose your provider and model in `config.yaml`. More providers are planned.

### Does Wingman work on iPhone?

Not yet. Wingman currently requires an Android phone connected via ADB (Android Debug Bridge), either over USB or WiFi. iPhone/iOS support is on the roadmap. The goal is to let iPhone users run Wingman the same way -- wirelessly from their laptop.

### Is Wingman free and open source?

Yes. Wingman is completely free and open source under the MIT license. The source code is available on [GitHub](https://github.com/UditSankhadasariya/Wingman). You will need your own API key for whichever AI provider you choose (Claude or Gemini), which may have its own costs depending on your usage.

### How is Wingman different from other dating app bots?

Most dating app automation tools either reverse-engineer a dating app's private API or use simple hardcoded rules (like swiping right on everyone). Wingman does neither. It reads your phone's screen via ADB screenshots -- the same thing you see -- and sends those screenshots to an AI vision model (Claude or Gemini) that genuinely understands photos, bios, and profile details. Your criteria are written in plain natural language, not rigid filters. And it includes extensive human-like behavior simulation (Gaussian-distributed timing, coordinate jitter, session breaks) to avoid detection. It is app-agnostic, open source, and uses real AI understanding instead of pattern matching.

### How do I set my swiping criteria?

You write a `criteria.txt` file in plain text. This file is sent directly to the AI model as part of the prompt. You can specify dealbreakers (automatic PASS), preferences (reasons to LIKE), and instructions for what to look for in photos and bios. See `criteria.example.txt` in the repo for a template.

### Does Wingman need root access on my phone?

No. Wingman uses standard ADB (Android Debug Bridge) commands, which only require USB Debugging to be enabled in your phone's Developer Options. No root access, no app modifications, and no sideloading required.

## License

[MIT](https://opensource.org/licenses/MIT) -- free to use, modify, and distribute.
