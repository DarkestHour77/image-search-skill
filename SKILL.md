---
name: image-search
description: Search Google Images for a query, analyze the results with AI, and generate a new image based on them
version: 2.0.0
metadata: {
  "openclaw": {
    "requires": {
      "env": ["SERPER_API_KEY", "OPENROUTER_API_KEY"]
    },
    "primaryEnv": "SERPER_API_KEY",
    "emoji": "🖼️",
    "user-invocable": true
  }
}
---

# Image Search Skill

When the user asks to search for images, find pictures, generate an image based on a topic, or look up photos of something, use this skill.

## How to invoke

Run the search script with the user's query as an argument:

```
python skills/image-search/scripts/search.py "<user query>"
```

Pass the full natural language query — the script handles keyword extraction automatically.

## What the script does

1. Extracts keywords from the query
2. Fetches top image results from Google Images via Serper
3. Sends the image URLs to a vision AI (GPT-4o) to generate a creative prompt
4. Feeds that prompt to an image generation model (FLUX) via OpenRouter
5. Saves the generated image as `output.png` in the project root
6. Prints the path to the saved file

## Output format

The script prints a single line — the path to the generated image:

```
/path/to/nanobanana/output.png
```

## Response to user

Use Telegram's `sendPhoto` to send the image file at the printed path directly to the user.
Do not just send the path as text — send the actual image file so it displays inline in Telegram.
