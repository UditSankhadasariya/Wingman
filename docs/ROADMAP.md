# Roadmap

What's coming next for Wingman.

---

## More Dating Apps

Wingman currently works with Dil Mil. Support for these apps is planned:

- **Hinge**
- **Bumble**

Each app has different UI layouts, navigation patterns, and profile structures. Adding support means building app-specific screen readers and swipe handlers for each one.

## iPhone Support

Right now Wingman requires an Android phone (via ADB). iOS support is on the list — the goal is to let iPhone users run Wingman the same way, wirelessly from their laptop.

## More LLM Providers

Currently supported: Claude and Gemini. We plan to expand to more models so you can use whichever provider you prefer or already have access to.

## Smarter Evaluation

The current approach sends profile screenshots to a vision language model with a single prompt and asks for a LIKE or PASS decision. It works, but it's a blunt instrument. We want to make evaluation significantly more personalized and accurate.

### Learn from Your Taste

Instead of relying only on written criteria, you'll be able to submit ~10 profiles you've already liked or swiped right on. Wingman will analyze these to build a preference model that captures what you're actually drawn to — not just what you think you're drawn to.

### Multi-Dimensional Profile Analysis

Rather than a single-shot "look at this profile and decide," evaluation will break down across multiple dimensions:

- **Face embeddings** — learn facial feature preferences from your liked profiles
- **Appearance** — body type, style, grooming, skin tone
- **Bio and text quality** — writing style, effort, humor, depth
- **Lifestyle signals** — habits, interests, hobbies, values
- **Dealbreakers** — hard filters that override everything else

Each dimension gets scored independently, then combined into a final decision. This means the system can explain *why* it liked or passed on a profile, and you can tune individual dimensions up or down.
