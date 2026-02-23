# AGENTS.md — Wingman

> Instructions for AI coding agents (Copilot, Cursor, Claude Code, Codex, etc.)

## Project Overview

Wingman is an AI-powered dating app auto-swiper. It captures screenshots of dating profiles via ADB, sends them to an AI provider (Claude or Gemini CLI) for evaluation, and executes human-like swipe gestures based on the decision.

- **Language:** Python 3.9+ (use type hints everywhere)
- **Dependencies:** Pillow>=10.0, PyYAML>=6.0
- **External tools:** ADB (Android Debug Bridge), Claude Code CLI, Gemini CLI
- **License:** MIT

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Copy config files
cp config.example.yaml config.yaml
cp criteria.example.txt criteria.txt

# Run
python -m wingman
python -m wingman --provider gemini --model gemini-2.5-flash
python -m wingman --device 192.168.1.100:5555
```

There are no tests yet. No CI/CD pipeline. Validate changes by reading the code and running `python -m wingman` with a connected ADB device.

## Architecture

```
wingman/                        # Main Python package (~1,235 LOC)
├── __init__.py                 # Package root, __version__
├── __main__.py                 # CLI entry point (argparse)
├── runner.py                   # Main automation loop — orchestrates the full pipeline
├── config.py                   # 3-tier config: DEFAULTS dict → config.yaml → WINGMAN_ env vars
├── session.py                  # Session lifecycle (duration, breaks, swipe stats)
├── logging_setup.py            # File + console logging setup
├── ui.py                       # Terminal UI for human-in-the-loop confirmation
├── adb/
│   ├── __init__.py
│   └── controller.py           # ADBController: screenshot, swipe, tap, double_tap
├── human/
│   ├── __init__.py
│   ├── simulator.py            # HumanSimulator: Gaussian delays, coordinate jitter
│   ├── gestures.py             # Swipe gesture generation, photo zoom simulation
│   └── scrolling.py            # Page scrolling with sub-swipes, corrections, fidgets
└── providers/
    ├── __init__.py             # Provider registry + get_provider() factory
    ├── base.py                 # BaseDecider ABC + DecisionResult dataclass
    ├── claude.py               # ClaudeDecider — Claude Code CLI subprocess provider
    └── gemini.py               # GeminiDecider — Gemini CLI subprocess provider
```

### Key files outside the package

| File | Purpose |
|---|---|
| `config.yaml` | Runtime configuration (80+ tunable parameters) |
| `config.example.yaml` | Template with documented defaults |
| `criteria.txt` | AI evaluation prompt (user's swiping preferences) |
| `criteria.example.txt` | Template criteria with placeholder instructions |
| `pyproject.toml` | Package metadata and build config |
| `requirements.txt` | Pinned dependencies (Pillow, PyYAML) |
| `docs/` | Setup guides (ADB, Claude, Gemini, Configuration, Roadmap) |
| `tools/test_swipe.py` | Standalone ADB swipe testing script |

## Data Flow

1. `__main__.py` parses CLI args, loads config, calls `runner.run(config)`
2. `runner.py` enters session loop: for each profile it captures N screenshots via ADB, scrolling between them with human-like behavior
3. Screenshots are saved to `debug_screenshots/profile_YYYYMMDD_HHMMSS/`
4. The AI provider (`ClaudeDecider` or `GeminiDecider`) receives the screenshot directory and returns a `DecisionResult` (LIKE/PASS + reason)
5. In non-autopilot mode, LIKE decisions prompt the user for confirmation via terminal UI
6. A swipe gesture is generated with randomized coordinates and executed via ADB

## Coding Conventions

### Style

- **snake_case** for variables, functions, modules
- **PascalCase** for classes
- Python 3.9+ type hints on all function signatures (use `tuple[...]` not `Tuple[...]`)
- Docstrings on every module, class, and public function
- Single responsibility per module — do not merge unrelated concerns

### Dependencies

- **No frameworks** — stdlib + Pillow + PyYAML only
- AI providers use **subprocess calls** to CLI tools (no SDK dependencies)
- Never add SDK/API client libraries for AI providers; the CLI-based architecture is intentional

### Timing and Randomization

- **All delays must use Gaussian distributions** — never use fixed `time.sleep(N)` values
- Use `HumanSimulator.gaussian_delay(mean, std)` for pauses
- Use `HumanSimulator.jitter_point(x, y)` for coordinate randomization
- Use `HumanSimulator.jitter_swipe()` to add noise to swipe gestures
- Configurable probability-based behaviors (fidget scrolls, correction scrolls, photo zoom) simulate natural human patterns

### Configuration

- All tunable values live in `config.py:DEFAULTS` dict as the source of truth
- Config merges three layers: `DEFAULTS` < `config.yaml` < `WINGMAN_` env vars
- When adding a new parameter: add it to `DEFAULTS` in `config.py`, then document it in `config.example.yaml`
- Range parameters (tuples) use the `_range` suffix and are stored as 2-element tuples for `random.randint()` / `random.uniform()`
- Access config values via `config["key_name"]` (plain dict, not attribute access)

### Error Handling

- AI provider errors default to PASS (safe fallback — never auto-LIKE on error)
- `DecisionResult` always includes `raw` field for debugging
- ADB and provider failures are caught and logged; the loop continues to the next profile

## Key Patterns

### Adding a New AI Provider

1. Create `wingman/providers/yourprovider.py`
2. Subclass `BaseDecider` from `wingman/providers/base.py`
3. Implement `_verify_cli()` — check that the CLI tool exists, exit with helpful message if not
4. Implement `decide(profile_dir: str) -> DecisionResult` — shell out to the CLI, parse response
5. Use `self._safe_parse_decision(raw)` for JSON/keyword parsing of the AI response
6. Set `parsed.provider = self.PROVIDER_NAME` before returning
7. Register in `wingman/providers/__init__.py`: add to `_PROVIDERS` dict
8. On errors or timeouts, return `DecisionResult("PASS", reason, raw, PROVIDER_NAME)`

### Adding a New Config Parameter

1. Add the default value to `DEFAULTS` in `wingman/config.py`
2. Add a commented entry in `config.example.yaml` explaining the parameter
3. Access it via `config["your_param"]` wherever needed
4. For range params: use a 2-tuple default and name it with a `_range` suffix

### Adding Human-Like Behavior

- Put timing/delay logic in `wingman/human/simulator.py`
- Put gesture generation in `wingman/human/gestures.py`
- Put scrolling patterns in `wingman/human/scrolling.py`
- Always use Gaussian distributions for timing, never fixed delays
- Make probabilities and ranges configurable via `config.py:DEFAULTS`
- Export new public functions from `wingman/human/__init__.py`

### Modifying the Main Loop

The automation pipeline in `runner.py` follows this sequence per profile:
1. Reading delay + optional photo zoom
2. Screenshot capture with human-like scrolling between pages
3. AI provider evaluation
4. Human confirmation (if not in autopilot mode)
5. Pre-swipe scroll-back behavior (probabilistic)
6. Swipe gesture execution
7. Post-swipe delay

Do not reorder these steps without understanding the UX and detection-avoidance implications.

## Common Tasks

### Run the app
```bash
python -m wingman
python -m wingman --provider gemini --model gemini-2.5-flash
python -m wingman --config my_config.yaml --device 192.168.1.100:5555
```

### Check ADB device connectivity
```bash
adb devices
adb -s <serial> get-state
```

### Test swipe gestures
```bash
python tools/test_swipe.py
```

### Override config via environment
```bash
WINGMAN_PROVIDER=gemini WINGMAN_FULL_AUTOPILOT=true python -m wingman
```

## Things to Avoid

- Do not add API/SDK client libraries — providers must use subprocess CLI calls
- Do not use fixed `time.sleep()` — always use Gaussian-distributed delays
- Do not auto-LIKE on errors — always default to PASS on failure
- Do not commit `config.yaml` or `criteria.txt` — these contain user-specific settings (use the `.example` versions as templates)
- Do not add heavy dependencies — the project intentionally uses only Pillow and PyYAML
