# Claude Setup Guide

This guide covers how to set up Claude Code CLI as the AI provider for Wingman. Claude is the default provider — it's a language model that understands both images and text, so it can look at profile screenshots and read bios just like you would.

## Overview

Wingman uses the **Claude Code CLI** — a local command-line tool that sends your profile screenshots to Claude for analysis. Claude sees the photos, reads the bio text, and evaluates the full profile against your criteria. It does not use the Anthropic API directly; instead, it invokes the `claude` CLI with your profile screenshots and evaluation criteria.

## Prerequisites

- An active [Claude Code](https://docs.anthropic.com/en/docs/claude-code) subscription (Claude Max or equivalent)
- Node.js (for CLI installation) or pip

## Installation

### Install Claude Code CLI

Follow the official installation instructions at [docs.anthropic.com](https://docs.anthropic.com/en/docs/claude-code):

```bash
# Via npm
npm install -g @anthropic-ai/claude-code

# Or via pip
pip install claude-code
```

Verify the installation:
```bash
claude --version
```

### Authenticate

```bash
claude auth login
```

Follow the prompts to authenticate with your Anthropic account. This stores your credentials locally so the CLI can make API calls on your behalf.

Verify authentication:
```bash
claude "Hello, are you working?"
```

You should receive a response from Claude.

## Configuration

### Set Claude as Your Provider

In `config.yaml`:
```yaml
provider: claude
provider_model: haiku          # or "sonnet" for higher quality
provider_timeout: 60           # seconds to wait for a response
```

### Available Models

| Model | Speed | Quality | Best For |
|-------|-------|---------|----------|
| `haiku` | Fast | Good | Default choice, cost-effective |
| `sonnet` | Moderate | Higher | More nuanced profile evaluation |

### CLI Override

```bash
# Use Claude with default model (haiku)
python -m wingman --provider claude

# Use Claude with Sonnet
python -m wingman --provider claude --model sonnet
```

### Environment Variable Override

```bash
export WINGMAN_PROVIDER=claude
export WINGMAN_PROVIDER_MODEL=sonnet
```

## How It Works

When Wingman evaluates a profile, it:

1. Captures screenshots of the profile (default: 2 screenshots from scrolling)
2. Saves them to a temporary directory as `screenshot_0.png`, `screenshot_1.png`, etc.
3. Invokes the Claude CLI:
   ```
   claude -p "<evaluation prompt with your criteria>" \
          --model <model> \
          --allowedTools "" \
          <screenshot_directory>
   ```
4. Parses Claude's response for a JSON decision:
   ```json
   {"decision": "LIKE", "reason": "Profile shows active lifestyle..."}
   ```
5. Falls back to keyword matching (`SWIPE RIGHT`/`SWIPE LEFT`) if JSON parsing fails

## Writing Good Criteria

Your `criteria.txt` file is sent directly to Claude as part of the evaluation prompt. Tips for writing effective criteria:

- **Be specific** — Claude responds well to concrete rules rather than vague preferences
- **Prioritize dealbreakers** — list automatic rejection criteria first
- **Use visual cues** — describe what Claude should look for in photos
- **Request the exact output format** — the default criteria file already does this

See the included `criteria.txt` for a working example.

## Troubleshooting

### "claude: command not found"
- Verify the CLI is installed: `which claude`
- If installed via npm, ensure your npm global bin is in your PATH:
  ```bash
  export PATH="$PATH:$(npm config get prefix)/bin"
  ```

### "Authentication required" or timeout errors
- Re-authenticate: `claude auth login`
- Check your subscription is active

### Slow or inconsistent responses
- Switch to `haiku` for faster responses:
  ```yaml
  provider_model: haiku
  ```
- Increase the timeout if responses are being cut off:
  ```yaml
  provider_timeout: 90
  ```

### Unexpected decisions
- Enable screenshot saving to review what Claude sees:
  ```yaml
  save_screenshots: true
  screenshot_dir: debug_screenshots
  ```
- Check `swiper.log` for Claude's raw response text
- Refine your `criteria.txt` with more specific instructions
