from datetime import datetime
from pathlib import Path
import logging
import textwrap

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
LOCAL_OUTPUT = OUTPUT_DIR / "daily_quote.pdf"
NETWORK_OUTPUT = r"\\10.10.0.111\TrainingModules\Reception_Slide\daily_quote.pdf"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def resolve_path(*relative_candidates):
    for candidate in relative_candidates:
        path = BASE_DIR / candidate
        if path.exists():
            return path
    return None


day = datetime.now().timetuple().tm_yday
weekday = datetime.now().weekday()

quotes = pd.read_csv(BASE_DIR / "quotes.csv", encoding="cp1252")
selected = quotes.iloc[(day % len(quotes)) + 1]  # +1 to avoid header row if day % len(quotes) == 0

facts_path = resolve_path("fact.csv", "facts.csv")
if facts_path is None:
    raise FileNotFoundError("Could not find fact.csv or facts.csv")
facts = pd.read_csv(facts_path, encoding="cp1252")
fact = facts.iloc[(day % len(facts)) + 1]["fact"]

backgrounds = {
    0: ["assets/solar.jpg", "assets/solar.png"],
    1: ["assets/wind.jpg", "assets/wind-farm.png"],
    2: ["assets/hydro.jpg", "assets/hydro.png"],
    3: ["assets/thermal.jpg", "assets/thermal.png"],
    4: ["assets/grid_india.jpg", "assets/grid-india.png", "assets/grid.png"],
    5: ["assets/nuclear.jpg", "assets/nuclear.png"],
    6: ["assets/coal-fired.jpg", "assets/coal-fired.png"],
}

bg_path = resolve_path(*backgrounds.get(weekday, backgrounds[4]))
if bg_path is None:
    raise FileNotFoundError(f"Could not find a background image for weekday {weekday}")

img = Image.open(bg_path).convert("RGBA").resize((1920, 1000)) # reduced height for better aspect ratio on reception screen 

overlay = Image.new("RGBA", img.size, (0, 0, 0, 120))
img = Image.alpha_composite(img, overlay)

logo_path = resolve_path("assets/logo/grid-india.png", "assets/logo/grid-india.jpg", "assets/logo/grid-india.jpeg")
if logo_path is not None:
    logo = Image.open(logo_path).convert("RGBA")
    logo.thumbnail((250, 250))
    img.paste(logo, (70, 50), logo)
else:
    logging.info("Logo not found; continuing without it")

draw = ImageDraw.Draw(img)

quote_font = ImageFont.truetype(str(BASE_DIR / "fonts/Montserrat-Bold.ttf"), 52)
author_font = ImageFont.truetype(str(BASE_DIR / "fonts/Montserrat-Regular.ttf"), 34)

wrapped_quote = textwrap.fill(selected["quote"], width=35)
draw.text((200, 300), f'"{wrapped_quote}"', fill="white", font=quote_font)
draw.text((250, 650), f'— {selected["author"]}', fill="white", font=author_font)

today = datetime.now().strftime("%d %B %Y")
draw.text((1450, 900), today, fill="white", font=author_font) # reduced height for better aspect ratio on reception screen 
draw.text((70, 900), "Excellence • Reliability • Grid Security", fill="white", font=author_font) # reduced height for better aspect ratio on reception screen 

draw.text((1450, 120), "Power Fact", fill="yellow", font=author_font)
draw.text((1450, 170), textwrap.fill(fact, 25), fill="white", font=author_font)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
try:
    img.convert("RGB").save(NETWORK_OUTPUT)
    logging.info("Saved slide to network share: %s", NETWORK_OUTPUT)
# except OSError as exc:
#     logging.warning("Could not save to network share (%s); saving locally to %s", exc, LOCAL_OUTPUT)
#     img.convert("RGB").save(LOCAL_OUTPUT)
except Exception as exc:
    logging.exception("NETWORK SAVE FAILED")
    img.convert("RGB").save(LOCAL_OUTPUT)

logging.info("Script completed successfully")
print("Script completed successfully")
