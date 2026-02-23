# Wingman

**Your AI wingman for dating apps. It swipes so you don't have to.**

> Currently built for **[Dil Mil](https://dilmil.co/)** — the South Asian dating app.

You know what a wingman does — scopes the room, filters the noise, and points you to the people worth your time. Wingman does exactly that, but for your dating apps. It runs on your laptop, connects to your Android phone wirelessly, and takes over the swiping. It watches every profile that comes through, evaluates it against your criteria, and swipes — all while your phone just sits on the table. You show up for the conversations that matter.

## The Problem

Dating apps throw hundreds of profiles at you. Most won't be a match. But you still have to look at each one, scroll through their photos, read their bio, and make a call — LIKE or PASS. Over and over. It's exhausting, it's repetitive, and after a while you either stop being selective or stop opening the app altogether.

## What Wingman Does

You tell it what you're looking for. You open your dating app and leave your phone aside. From your laptop, Wingman connects to your phone wirelessly and as each profile appears:

1. Reaches into your phone and scrolls through the photos and bio — just like you would
2. Pulls screenshots back to your laptop and sends them to an AI model (Claude or Gemini) that understands images and text — just like you would when reading a profile
3. The AI evaluates the photos, bio, and details against your criteria and decides: **LIKE or PASS**
4. Wingman reaches back into your phone and performs the swipe
5. Next profile loads. Repeat.

It's not a matching algorithm. It doesn't decide who you see. Your dating app still does that. Wingman just does the tedious part — evaluating and swiping through every profile so you don't have to sit there doing it yourself.

**You set the standards. Wingman enforces them.**

## Why Use It

- **Saves hours of mindless swiping** — it does the repetitive work while you do literally anything else
- **Consistent standards** — profile #300 gets the same attention as profile #1, no swipe fatigue
- **You set the rules** — your criteria file controls everything: dealbreakers, preferences, what to look for in photos and bios
- **Stay in the loop or don't** — approve each swipe manually, or turn on full autopilot
- **Won't get you flagged** — simulates real human behavior throughout: randomized scroll speeds, photo zooms, natural pauses, jittered swipe coordinates, and session breaks so the app never sees bot-like patterns
- **Works with any dating app** — it sees whatever is on your phone's screen, no app-specific integration needed

## Get Started

| Guide | What You'll Do |
|-------|----------------|
| [Connect Your Phone](docs/ADB_SETUP.md) | Link your Android device via USB or WiFi |
| [Set Up Claude](docs/CLAUDE_SETUP.md) | Configure Claude as your AI provider |
| [Set Up Gemini](docs/GEMINI_SETUP.md) | Configure Gemini as your AI provider |
| [Configuration](docs/CONFIGURATION.md) | Customize timing, sessions, autopilot, and more |
| [Roadmap](docs/ROADMAP.md) | See what's coming next |

## Requirements

- A laptop or desktop (macOS, Linux, or Windows)
- An Android phone on the same WiFi network (or connected via USB)
- Python 3.9+
- One AI provider: [Claude](docs/CLAUDE_SETUP.md) or [Gemini](docs/GEMINI_SETUP.md)

## License

MIT
