# Configuration Reference

Wingman uses a three-tier configuration system. Each tier overrides the previous:

1. **Built-in defaults** — sensible values that work for most setups
2. **config.yaml** — project-level configuration file
3. **Environment variables** — runtime overrides with `WINGMAN_` prefix

## config.yaml

The primary configuration file. Place it in the project root directory.

```yaml
# --- AI Provider ---
provider: claude                    # "claude" or "gemini"
provider_model: haiku               # claude: sonnet, haiku | gemini: gemini-2.5-flash, gemini-2.5-pro
provider_timeout: 60                # max seconds to wait for AI response

# --- Criteria ---
criteria_file: criteria.txt         # path to your swiping criteria file

# --- ADB Device ---
device_serial: "XXXXXXXXXXXXXXX"    # USB serial or WiFi IP:PORT (see docs/ADB_SETUP.md)

# --- Screenshots ---
screenshots_per_profile: 2          # number of screenshots to capture per profile
save_screenshots: true              # save screenshots for debugging
screenshot_dir: debug_screenshots   # directory for saved screenshots

# --- Session Behavior ---
session_duration_mean_min: 10       # average session length in minutes (Gaussian)
max_profiles_per_session: 50        # max profiles before mandatory break
full_autopilot: false               # true = skip human confirmation prompts

# --- Timing (seconds) ---
read_delay_mean: 1.0                # average delay before scrolling (simulates reading)
post_swipe_delay_mean: 2.0          # average delay after swiping (waits for next profile)
min_action_gap: 1.5                 # minimum gap between any two actions

# --- Logging ---
log_file: swiper.log                # log file path
```

## Environment Variables

Every config key can be overridden with an environment variable using the `WINGMAN_` prefix:

| Config Key | Environment Variable | Example |
|------------|---------------------|---------|
| `provider` | `WINGMAN_PROVIDER` | `gemini` |
| `provider_model` | `WINGMAN_PROVIDER_MODEL` | `gemini-2.5-pro` |
| `provider_timeout` | `WINGMAN_PROVIDER_TIMEOUT` | `90` |
| `device_serial` | `WINGMAN_DEVICE_SERIAL` | `192.168.1.100:5555` |
| `screenshots_per_profile` | `WINGMAN_SCREENSHOTS_PER_PROFILE` | `3` |
| `save_screenshots` | `WINGMAN_SAVE_SCREENSHOTS` | `true` |
| `full_autopilot` | `WINGMAN_FULL_AUTOPILOT` | `true` |
| `session_duration_mean_min` | `WINGMAN_SESSION_DURATION_MEAN_MIN` | `15` |
| `max_profiles_per_session` | `WINGMAN_MAX_PROFILES_PER_SESSION` | `30` |
| `read_delay_mean` | `WINGMAN_READ_DELAY_MEAN` | `1.5` |
| `post_swipe_delay_mean` | `WINGMAN_POST_SWIPE_DELAY_MEAN` | `3.0` |
| `min_action_gap` | `WINGMAN_MIN_ACTION_GAP` | `2.0` |

```bash
# Example: switch to Gemini Pro without editing config.yaml
WINGMAN_PROVIDER=gemini WINGMAN_PROVIDER_MODEL=gemini-2.5-pro python -m wingman
```

## CLI Arguments

CLI arguments take highest priority and override everything:

```
python -m wingman [OPTIONS]

Options:
  -c, --config PATH      Path to config YAML file (default: config.yaml)
  -p, --provider NAME    AI provider: claude or gemini
  -m, --model NAME       Provider model name
  -h, --help             Show help
```

```bash
# Override provider and model from the command line
python -m wingman --provider gemini --model gemini-2.5-pro

# Use a different config file
python -m wingman --config my_config.yaml
```

## Priority Order (Highest to Lowest)

```
CLI arguments  >  Environment variables  >  config.yaml  >  Built-in defaults
```

## Parameter Details

### Provider Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `provider` | string | `claude` | AI provider to use (`claude` or `gemini`) |
| `provider_model` | string | `haiku` | Model name (provider-specific) |
| `provider_timeout` | int | `60` | Max seconds to wait for AI response |
| `criteria_file` | string | `criteria.txt` | Path to swiping criteria file |

### Device Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `device_serial` | string | `""` | ADB device serial. Leave empty for auto-detect (single device only) |

### Screenshot Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `screenshots_per_profile` | int | `2` | How many screenshots to capture per profile (scrolls between each) |
| `save_screenshots` | bool | `true` | Whether to save screenshots to disk for debugging |
| `screenshot_dir` | string | `debug_screenshots` | Directory to save screenshots in |

### Session Behavior

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `session_duration_mean_min` | float | `10` | Average session length in minutes before taking a break |
| `max_profiles_per_session` | int | `50` | Maximum profiles evaluated before a mandatory break |
| `full_autopilot` | bool | `false` | If `true`, skips human confirmation and acts on AI decisions automatically |

### Timing

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `read_delay_mean` | float | `1.0` | Mean delay (seconds) before scrolling, simulating reading |
| `post_swipe_delay_mean` | float | `2.0` | Mean delay (seconds) after swiping, waiting for next profile |
| `min_action_gap` | float | `1.5` | Minimum gap (seconds) between any two actions |

All timing values use Gaussian distribution with built-in variance for natural behavior.

### Logging

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `log_file` | string | `swiper.log` | Path to the log file |

## Criteria File

The `criteria.txt` file defines how the AI evaluates profiles. It is sent as part of the prompt to the AI provider.

### Structure

```text
You are an AI assistant tasked with evaluating screenshots of dating app profiles...

Evaluation Criteria:
- Dealbreakers (automatic SWIPE LEFT)
- Preferences (SWIPE RIGHT if no dealbreakers)

Output Format:
DECISION: [SWIPE RIGHT or SWIPE LEFT]
REASON: [Brief explanation]
```

### Tips

- Put **dealbreakers first** — they take priority
- Be **specific about visual cues** — tell the AI exactly what to look for in photos
- Keep the **output format section** — it ensures the AI returns parseable responses
- Test changes by enabling `save_screenshots` and reviewing `swiper.log` to see how the AI interprets your criteria
