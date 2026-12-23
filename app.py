import base64
import io
import os
import random
import sys
from datetime import datetime, timezone

import requests
from PIL import Image, ImageDraw, ImageFont

GUMROAD_URL = "https://ayoubbidah.gumroad.com/l/ChessScoreBook"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "")
FACEBOOK_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "")
IMAGE_MODEL = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")

PALETTE = {
    "cream": "#F7F1E3",
    "navy": "#1C2333",
    "taupe": "#A19A8E",
    "offwhite": "#F0EDE6",
}

POSTS = [
    {
        "hook": "THINK BEFORE\nYOU MOVE",
        "caption": "Strong chess starts with thoughtful decisions. Pause, scan the board, and consider your opponent's ideas before every move.\n\nBuild a better habit: track your games and learn from every position.\n\nGet the Chess Score Book: " + GUMROAD_URL,
        "theme": "a refined chessboard and a single elegant knight, minimalist editorial still life"
    },
    {
        "hook": "TRACK EVERY\nMOVE",
        "caption": "Every game has something to teach you. Record your moves, review key moments, and turn each match into progress.\n\nKeep your chess journey organized with the Chess Score Book: " + GUMROAD_URL,
        "theme": "an open chess score notebook beside a wooden chess piece, calm desk flat lay"
    },
    {
        "hook": "5 CHESS TIPS",
        "caption": "A quick reminder for your next game:\n1. Control the center.\n2. Develop your pieces.\n3. Keep your king safe.\n4. Look for your opponent's threats.\n5. Review the game afterward.\n\nSave your games in the Chess Score Book: " + GUMROAD_URL,
        "theme": "minimal chessboard composition with five subtle visual details, elegant educational design"
    },
    {
        "hook": "PLAY. LEARN.\nIMPROVE.",
        "caption": "Progress comes from playing with purpose. Record your games, notice your patterns, and focus on one lesson at a time.\n\nMake every game count with the Chess Score Book: " + GUMROAD_URL,
        "theme": "classic chess pieces arranged on a cream tabletop, understated premium stationery aesthetic"
    },
    {
        "hook": "MAKE EVERY\nGAME COUNT",
        "caption": "Don't let your best games—and your biggest lessons—disappear. Keep a record, revisit your decisions, and see how your chess improves over time.\n\nDiscover the Chess Score Book: " + GUMROAD_URL,
        "theme": "chess score sheet and pencil next to a simple chessboard, warm natural light"
    },
    {
        "hook": "YOUR NEXT\nMOVE MATTERS",
        "caption": "Before you move, ask yourself: What is threatened? What changes after my move? What is my opponent's best response?\n\nThink clearly. Track your games. Improve consistently. " + GUMROAD_URL,
        "theme": "close-up of a chess knight facing an open chessboard, strong negative space"
    },
]

def make_background(theme: str) -> Image.Image:
    prompt = (
        "Create a premium minimalist editorial photograph for a chess score book social media post. "
        "Vertical 4:5 composition, warm cream #F7F1E3, deep navy #1C2333, taupe #A19A8E, "
        "off-white #F0EDE6. Subject: " + theme + ". "
        "Flat lay or subtle three-quarter view, soft natural window light, refined shadows, "
        "clean uncluttered composition. Leave generous empty negative space in the upper third "
        "for a headline to be added later. No words, no letters, no numbers, no logos, no watermark. "
        "No mockup, no hands, no people."
    )
    response = requests.post(
        "https://api.openai.com/v1/images/generations",
        headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
        json={"model": IMAGE_MODEL, "prompt": prompt, "size": "1024x1536"},
        timeout=180,
    )
    response.raise_for_status()
    payload = response.json()
    image_bytes = base64.b64decode(payload["data"][0]["b64_json"])
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")

def add_hook(image: Image.Image, hook: str) -> Image.Image:
    # Crop generated image to a consistent 4:5 social format.
    w, h = image.size
    target_ratio = 4 / 5
    if w / h > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        image = image.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        image = image.crop((0, top, w, top + new_h))
    image = image.resize((1080, 1350), Image.Resampling.LANCZOS)

    # Subtle cream panel keeps headline legible while preserving the photograph.
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle((58, 58, 1022, 405), radius=28, fill=(247, 241, 227, 232))
    image = Image.alpha_composite(image.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(image)

    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    font_path = next((p for p in font_paths if os.path.exists(p)), None)
    font = ImageFont.truetype(font_path, 76) if font_path else ImageFont.load_default()

    lines = hook.split("\\n")
    y = 115 if len(lines) == 1 else 92
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        x = (1080 - text_w) // 2
        draw.text((x, y), line, font=font, fill=PALETTE["navy"])
        y += 100

    # Small category label; no branding printed on the book itself.
    small_font = ImageFont.truetype(font_path, 25) if font_path else ImageFont.load_default()
    label = "CHESS • THINK • RECORD • IMPROVE"
    bbox = draw.textbbox((0, 0), label, font=small_font)
    draw.text(((1080 - (bbox[2] - bbox[0])) // 2, 335), label, font=small_font, fill=PALETTE["taupe"])
    return image.convert("RGB")

def publish(image: Image.Image, caption: str) -> dict:
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=92, optimize=True)
    buffer.seek(0)
    version = os.getenv("FACEBOOK_GRAPH_API_VERSION", "v23.0")
    url = f"https://graph.facebook.com/{version}/{FACEBOOK_PAGE_ID}/photos"
    response = requests.post(
        url,
        data={"access_token": FACEBOOK_PAGE_ACCESS_TOKEN, "caption": caption},
        files={"source": ("chess-score-book.jpg", buffer, "image/jpeg")},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()

def main():
    if not all([OPENAI_API_KEY, FACEBOOK_PAGE_ID, FACEBOOK_PAGE_ACCESS_TOKEN]):
        print("SKIPPED: add OPENAI_API_KEY, FACEBOOK_PAGE_ID and FACEBOOK_PAGE_ACCESS_TOKEN in GitHub Actions secrets.")
        return

    post = random.choice(POSTS)
    print(f"Generating post at {datetime.now(timezone.utc).isoformat()} | hook={post['hook']!r}")
    background = make_background(post["theme"])
    final_image = add_hook(background, post["hook"])
    result = publish(final_image, post["caption"])
    print("Published successfully. Facebook response:", result)

if __name__ == "__main__":
    try:
        main()
    except requests.HTTPError as exc:
        print("API request failed:", exc)
        if exc.response is not None:
            print(exc.response.text[:3000])
        sys.exit(1)
    except Exception as exc:
        print("Unexpected error:", repr(exc))
        sys.exit(1)
