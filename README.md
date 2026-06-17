# Reception Slide

Python utilities for generating and displaying a daily reception slide.

The repository contains:

- `generate_daily_slide.py`: Creates a daily quote and power fact PDF slide.
- `reception_slide.py`: Serves files from the reception slide network folder as a browser-based slideshow.
- `quotes.csv` and `fact.csv`: Source data for daily quote and fact content.
- `assets/`: Background images and logo files used in the generated slide.
- `fonts/`: Montserrat fonts used for slide text.

---

## Table of Contents
1. [Requirements](#requirements)
2. [Data Formats & Source Files](#data-formats--source-files)
3. [Generate the Daily Slide](#generate-the-daily-slide)
   - [Logic and Background Image Rules](#logic-and-background-image-rules)
   - [Configuration Options](#configuration-options)
4. [Run the Browser Slideshow](#run-the-browser-slideshow)
   - [Supported File Types](#supported-file-types)
   - [Web Application Endpoints](#web-application-endpoints)
   - [Configuration Settings](#configuration-settings)
5. [Automated Scheduling (Windows)](#automated-scheduling-windows)

---

## Requirements

- **Python**: 3.10+
- **Access**: Connection to the configured network share:
  `\\10.10.0.111\TrainingModules\Reception_Slide`

Install Python dependencies:

```powershell
pip install pandas pillow flask markupsafe
```

---

## Data Formats & Source Files

### Quotes (`quotes.csv`)
Used to draw daily motivational quotes. Must be encoded in `cp1252` and contain the following headers:
- `quote`: The text of the quote.
- `author`: The name of the author.

### Facts (`fact.csv` or `facts.csv`)
Used to present daily grid statistics or facts. Must be encoded in `cp1252` and contain the header:
- `fact`: The statement representing the power fact.

### Typography (`fonts/`)
Uses the Montserrat font family located in the `fonts/` directory:
- `fonts/Montserrat-Bold.ttf` (used for quotes)
- `fonts/Montserrat-Regular.ttf` (used for authors, facts, footer, and dates)

---

## Generate the Daily Slide

Run the generator script:

```powershell
python generate_daily_slide.py
```

OR 

```powershell
py -3 generate_daily_slide.py
```

### Logic and Background Image Rules
1. **Selection Index**: The script calculates the day of the year (`tm_yday`). It picks the quote and fact using a modulo offset:
   - `selected_index = (day_of_year % total_items) + 1` (to skip the header row accurately).
2. **Image Resolution**: The background image is resized to `1920x1000` pixels to fit reception screens.
3. **Legibility Overlay**: A semi-transparent black overlay (opacity 120/255) is rendered on top of the image to ensure high text contrast.
4. **Logo & Footer**: Renders the Grid-India logo (positioned at top-left) and the tagline `"Excellence • Reliability • Grid Security"` along with the current date (positioned at the bottom).
5. **Weekday Background Rules**:
   - **Monday (0)**: `assets/solar.jpg` or `assets/solar.png`
   - **Tuesday (1)**: `assets/wind.jpg` or `assets/wind-farm.png`
   - **Wednesday (2)**: `assets/hydro.jpg` or `assets/hydro.png`
   - **Thursday (3)**: `assets/thermal.jpg` or `assets/thermal.png`
   - **Friday (4) / Saturday (5) / Sunday (6)**: `assets/grid_india.jpg`, `assets/grid-india.png`, or `assets/grid.png`

### Configuration Options
Open `generate_daily_slide.py` to modify these configurations:
- `LOCAL_OUTPUT`: Local path fallback if the network path is unreachable (defaults to `output/daily_quote.pdf`).
- `NETWORK_OUTPUT`: Destination share folder path (defaults to `\\10.10.0.111\TrainingModules\Reception_Slide\daily_quote.pdf`).

---

## Run the Browser Slideshow

Start the Flask-based web application:

```powershell
python reception_slide.py
```

OR

```powershell
py -3 reception_slide.py
```

Open a web browser and navigate to:
```text
http://127.0.0.1:5000/
```

### Supported File Types
The slideshow filters files in the target folder by extension:
- **Images**: `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.bmp`, `.svg`
- **Documents / Text**: `.pdf` (uses browser embed), `.txt`, `.md`, `.html`, `.htm`
- **Video**: `.mp4`, `.webm`
- **Audio**: `.mp3`, `.wav`

### Web Application Endpoints
- **`GET /`**: Renders the active slide/file.
  - If multiple browseable files exist, the page automatically refreshes every `INTERVAL_SECONDS` using the HTML meta-refresh tag.
  - Auto-selection shifts files using `(timestamp // INTERVAL_SECONDS) % count` to progress through slides without maintaining state.
  - Cache-busting queries are appended to avoid stale caching.
- **`GET /files/<filename>`**: Serves files safely, preventing path-traversal directory attacks.
- **`GET /list`**: Displays a complete, clickable list of all browseable files currently in the folder.

### Configuration Settings
Open `reception_slide.py` to customize behavior:
- `FOLDER`: Path to the directory containing files to display (default: `\\10.10.0.111\TrainingModules\Reception_Slide`).
- `INTERVAL_SECONDS`: Duration in seconds to display each slide (default: `10`).
- `ORDER`: Sort order of slides. Set to `"name"` (alphabetic) or `"mtime"` (modification date).
- `REVERSE`: Sort order direction (set to `True` or `False`).

---

## Automated Scheduling (Windows)

To automate the daily slide generation, configure a **Windows Task Scheduler** job:

1. Open **Task Scheduler** and select **Create Basic Task**.
2. Set the trigger to **Daily** and choose a morning start time (e.g., 07:00 AM).
3. Set the action to **Start a Program**.
4. Configure the settings:
   - **Program/script**: Path to your Python executable (e.g., `C:\Python310\python.exe` or `python`).
   - **Add arguments**: `generate_daily_slide.py`
   - **Start in**: The absolute path to this reception folder (e.g., `C:\Users\Administrator.NRLDCDC\Desktop\reception`).
5. Save the task.

