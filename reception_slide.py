import os
import time
import mimetypes
import webbrowser
from pathlib import Path
from flask import Flask, send_from_directory, abort
from markupsafe import Markup   # 👈 fix here

# === Settings ===
FOLDER = Path(r"\\10.10.0.111\TrainingModules\Reception_Slide").resolve()  # current folder
INTERVAL_SECONDS = 10
ORDER = "name"   # "name" | "mtime"
REVERSE = False  # set True for reverse order

# File types likely viewable by the browser
BROWSER_OK_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg",
    ".pdf",
    ".txt", ".md", ".html", ".htm",
    ".mp4", ".webm",
    ".mp3", ".wav"
}

app = Flask(__name__, static_folder=None)

def list_browseable_files():
    items = []
    for entry in FOLDER.iterdir():
        if entry.is_file() and not entry.name.startswith("."):
            if entry.suffix.lower() in BROWSER_OK_EXTS:
                items.append(entry.name)

    if ORDER == "name":
        items.sort(reverse=REVERSE, key=lambda n: n.lower())
    elif ORDER == "mtime":
        items.sort(reverse=REVERSE, key=lambda n: (FOLDER / n).stat().st_mtime)

    return items

def html_page(body: str, refresh_seconds: int, title: str = "Slideshow"):
    # Auto-refresh tag
    head = f"""
    <meta charset="utf-8" />
    <meta http-equiv="refresh" content="{refresh_seconds}">
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{title}</title>
    <style>
      html, body {{ height: 100%; margin: 0; background: #111; color: #eee; font-family: system-ui, sans-serif; }}
      .wrap {{ display: grid; grid-template-rows: auto 1fr auto; height: 100%; }}
      header, footer {{ padding: 8px 12px; background: #181818; }}
      header {{ font-weight: 600; letter-spacing: .3px; }}
      .stage {{ height: 100%; display: grid; place-items: center; }}
      .stage > * {{ max-width: 100%; max-height: 100%; }}
      .caption {{ opacity: .8; font-size: 14px; }}
      a, a:visited {{ color: #7cc7ff; text-decoration: none; }}
    </style>
    """
    return f"<!doctype html><html><head>{head}</head><body><div class='wrap'>{body}</div></body></html>"

@app.route("/")
def slideshow():
    files = list_browseable_files()
    # Added refresh_interval
    refresh_interval = INTERVAL_SECONDS if len(files) > 1 else 3600
    if not files:
        body = """
        <header>Browser Slideshow</header>
        <div class="stage"><div>No viewable files found in current folder.</div></div>
        <footer class="caption">Supported: images, pdf, txt/md/html, mp4/webm, mp3/wav</footer>
        """
        return html_page(body, INTERVAL_SECONDS)

    # Pick index based on current time—advances every INTERVAL_SECONDS
    # idx = int(time.time() // INTERVAL_SECONDS) % len(files)
    if len(files) == 1:
        idx = 0
    else:
        idx = int(time.time() // INTERVAL_SECONDS) % len(files)
    filename = files[idx]

    # Bust cache so reload always fetches the new file
    cache_buster = int(time.time())
    file_url = f"/files/{filename}?t={cache_buster}"

    ext = Path(filename).suffix.lower()
    mime, _ = mimetypes.guess_type(filename)
    embed_html = ""

    if ext in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"}:
        embed_html = f"<img src='{file_url}' alt='{filename}' />"
    elif ext in {".mp4", ".webm"}:
        embed_html = f"<video src='{file_url}' controls autoplay muted></video>"
    elif ext in {".mp3", ".wav"}:
        embed_html = f"<audio src='{file_url}' controls autoplay></audio>"
    elif ext in {".pdf"}:
        # <embed> works well for PDFs
        embed_html = f"<embed src='{file_url}' type='application/pdf' style='width:100%;height:100%;' />"
    elif ext in {".txt", ".md", ".html", ".htm"}:
        # Render text/html in an iframe so browser handles it natively
        embed_html = f"<iframe src='{file_url}' style='border:0;width:100%;height:100%;'></iframe>"
    else:
        # Fallback: try iframe and let browser decide
        guessed = mime or "application/octet-stream"
        embed_html = f"<iframe src='{file_url}' type='{guessed}' style='border:0;width:100%;height:100%;'></iframe>"

    # <!-- <header>Browser Slideshow — reloading every {{INTERVAL_SECONDS}}s</header> -->
    body = f"""
    <header>
    Browser Slideshow
    {"reloading every 10s" if len(files) > 1 else ""}
    </header>
    <div class="stage">{Markup(embed_html)}</div>
    <footer class="caption">
      Showing: <strong>{filename}</strong> &nbsp;|&nbsp; 
      <a href="/list">file list</a>
    </footer>
    """
    # return html_page(body, INTERVAL_SECONDS, title=f"Slideshow — {filename}")
    return html_page(body, refresh_interval, title=f"Slideshow — {filename}")

@app.route("/files/<path:filename>")
def serve_file(filename):
    # Security: ensure path stays within FOLDER
    safe_path = (FOLDER / filename).resolve()
    if not str(safe_path).startswith(str(FOLDER)) or not safe_path.exists() or not safe_path.is_file():
        return abort(404)
    return send_from_directory(FOLDER, filename)

@app.route("/list")
def list_page():
    files = list_browseable_files()
    if not files:
        body = "<header>Files</header><div class='stage'><div>No files.</div></div><footer></footer>"
        return html_page(body, INTERVAL_SECONDS)
    links = "".join(f"<li><a href='/files/{f}' target='_blank'>{f}</a></li>" for f in files)
    body = f"""
    <header>Files in {FOLDER}</header>
    <div class="stage">
      <div style="max-width:900px; width:100%; padding: 16px;">
        <ol>{links}</ol>
        <p class="caption"><a href="/">Back to slideshow</a></p>
      </div>
    </div>
    <footer class="caption">Auto-advance interval: {INTERVAL_SECONDS}s</footer>
    """
    return html_page(body, INTERVAL_SECONDS, title="File List")

if __name__ == "__main__":
    # Launch browser
    url = "http://127.0.0.1:5000/"
    print(f"Serving {FOLDER} — open {url}")
    try:
        # Try to open in a new tab
        webbrowser.open(url)
    except:
        pass
    # Run Flask
    app.run(host="127.0.0.1", port=5000, debug=False)
