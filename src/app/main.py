import json
import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from app.api.v1.endpoints import router as api_v1_router

app = FastAPI()
app.include_router(api_v1_router)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
DATA_FILE = BASE_DIR / "data" / "blog-archive.json"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
def read_index(request: Request):
    blog_items = []
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            blog_items = json.load(f)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "site_title": "Timeseries Lab — Biomedical & Healthcare Informatics",
            "blog_items": blog_items,
            "projects": [
                {
                    "title": "FertilityShift: BBT Ovulation & Thermal Shift Detection",
                    "dataset": "Sympto-Thermal Daily Logs / Pandas Time-Series",
                    "metrics": ["3-over-6 Rule", "Rolling Baseline Analysis"],
                    "description": "Automated time-series pipeline designed to parse daily basal body temperature records, smooth physiological noise, and reliably identify post-ovulatory thermal shifts for menstrual cycle tracking.",
                    "highlights": [
                        "6-day rolling baseline and coverline thresholding",
                        "Consecutive thermal shift verification to confirm ovulation",
                        "Clinical telemetry visualization with Matplotlib",
                    ],
                    "tags": ["Python", "Pandas", "NumPy", "SciPy"],
                    "github_url": "https://github.com",
                },
            ],
            "researcher": {
                "name": "Adwin Nugroho",
                "role": "Backend Engineer & Healthcare Enthusiast",
                "email": "adwin@cryppy.id",
                "bio": "Backend engineer with a keen passion for healthcare technology and sequential data. Archiving past academic data science research and reproducible time-series pipelines.",
            },
        },
    )


@app.get("/blog-archive", response_class=HTMLResponse)
def read_blog_archive(request: Request):
    monographs = []
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            monographs = json.load(f)

    return templates.TemplateResponse(
        request=request,
        name="blog-archive.html",
        context={
            "page_title": "Blog Archive — Timeseries Lab",
            "monographs": monographs,
            "total_count": len(monographs),
        },
    )
