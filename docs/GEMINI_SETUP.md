# Gemini Setup Guide

This guide covers how to set up Google's Gemini CLI as the AI provider for Wingman. Gemini is an alternative to Claude — it's a language model that understands both images and text, so it can look at profile screenshots and read bios just like you would.

## Overview

Wingman integrates with the **Gemini CLI** — a local command-line tool that sends your profile screenshots to Google's Gemini models for analysis. Gemini sees the photos, reads the bio text, and evaluates the full profile against your criteria. The CLI handles authentication and API calls to Google's cloud infrastructure.

## Prerequisites

- A Google account
- Node.js and npm (for CLI installation)
- Internet connection (Gemini processes images via Google's cloud API)

## Installation

### Step 1: Install Gemini CLI

```bash
npm install -g @google/gemini-cli
```

Verify the installation:
```bash
gemini --version
```

### Step 2: Authenticate

```bash
gemini auth login
```

This opens your browser for Google account authentication. Follow the prompts to grant the CLI access to the Gemini API.

Verify authentication:
```bash
gemini -p "Hello, are you working?" --sandbox=false
```

You should receive a response from Gemini.

### Step 3: (Optional) Check API Access

If you're using a Google Cloud project with Gemini API enabled:
- Go to [Google AI Studio](https://aistudio.google.com/)
- Verify you can access the Gemini models
- Ensure your account has API quota available

## Configuration

### Set Gemini as Your Provider

In `config.yaml`:
```yaml
provider: gemini
provider_model: gemini-2.5-flash    # or "gemini-2.5-pro"
provider_timeout: 60                 # seconds to wait for a response
```

### Available Models

| Model | Speed | Quality | Best For |
|-------|-------|---------|----------|
| `gemini-2.5-flash` | Fast | Good | Default choice, lower latency |
| `gemini-2.5-pro` | Moderate | Higher | More detailed profile analysis |

### CLI Override

```bash
# Use Gemini with default model (flash)
python -m wingman --provider gemini

# Use Gemini with Pro
python -m wingman --provider gemini --model gemini-2.5-pro
```

### Environment Variable Override

```bash
export WINGMAN_PROVIDER=gemini
export WINGMAN_PROVIDER_MODEL=gemini-2.5-pro
```

## How It Works

When Wingman evaluates a profile, it:

1. Captures screenshots of the profile (default: 2 screenshots from scrolling)
2. Saves them to a temporary directory as `screenshot_0.png`, `screenshot_1.png`, etc.
3. Invokes the Gemini CLI:
   ```
   gemini -p "<evaluation prompt with your criteria>" \
          -m <model> \
          --sandbox=false \
          <screenshot_directory>
   ```
4. Parses Gemini's response for a JSON decision:
   ```json
   {"decision": "LIKE", "reason": "Profile shows active lifestyle..."}
   ```
5. Handles JSON envelope extraction (Gemini sometimes wraps responses in additional JSON)
6. Falls back to keyword matching (`SWIPE RIGHT`/`SWIPE LEFT`) if JSON parsing fails

## Gemini vs Claude

| Aspect | Claude | Gemini |
|--------|--------|--------|
| **Default model** | `haiku` | `gemini-2.5-flash` |
| **Subscription** | Claude Max | Google account (free tier available) |
| **Profile reading quality** | Excellent | Excellent |
| **Response speed** | Fast (haiku) | Fast (flash) |
| **Cost** | Subscription-based | Usage-based / free tier |

Choose based on which service you already have access to. Both produce reliable evaluations.

## Troubleshooting

### "gemini: command not found"
- Verify the CLI is installed: `which gemini`
- Ensure npm global bin is in your PATH:
  ```bash
  export PATH="$PATH:$(npm config get prefix)/bin"
  ```
- Try reinstalling:
  ```bash
  npm install -g @google/gemini-cli
  ```

### "Authentication required" or "Unauthorized"
- Re-authenticate: `gemini auth login`
- Check that your Google account has access to Gemini API
- Verify at [Google AI Studio](https://aistudio.google.com/)

### Rate limiting or quota errors
- Google's free tier has usage limits
- Switch to `gemini-2.5-flash` for lower quota consumption:
  ```yaml
  provider_model: gemini-2.5-flash
  ```
- Wait a few minutes and retry, or check your quota at the Google Cloud Console

### Timeout errors
- Increase the timeout for slower connections:
  ```yaml
  provider_timeout: 90
  ```
- `gemini-2.5-pro` takes longer than `flash` — consider switching to flash if timeouts are frequent

### Unexpected decisions
- Enable screenshot saving to review what Gemini sees:
  ```yaml
  save_screenshots: true
  screenshot_dir: debug_screenshots
  ```
- Check `swiper.log` for Gemini's raw response text
- Refine your `criteria.txt` with more specific instructions
