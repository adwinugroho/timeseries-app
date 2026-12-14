# Timeseries Lab

A FastAPI web application for **biomedical & healthcare time-series analysis**. It pairs an editorial-style portfolio site (project write-ups, blog archive, contact form) with an interactive **basal body temperature (BBT) forecasting sandbox** that fits a state-space model to uploaded CSV data and renders the smoothed series plus a forecast band.

Live stack: Python 3.13 · FastAPI · Jinja2 · Pydantic v2 · pandas / NumPy / statsmodels · Tailwind CSS (CDN)

---

## Features

- **Landing page** — overview of the BBT thermal-shift pipeline, feature cards, selected projects, latest monographs, and a contact form rendered from Jinja2 templates.
- **Blog archive** — `/blog-archive` lists monograph entries loaded from `src/app/data/blog-archive.json`.
- **Forecasting sandbox** — upload a `date,temperature` CSV and get back:
  - the observed series,
  - the Kalman-smoothed state estimate,
  - a forecast mean with 95% confidence bounds,
  - estimated observation/state variances, log-likelihood, and AIC.
- **Sample data** — a ready-to-use CSV at `src/app/data/bbt_sample.csv`, downloadable from the UI/API.
- **Self-contained static assets** — favicons and the PWA web manifest are served from `src/app/static` at `/static/...`.

---

## Project structure

```text
timeseries-app/
├── src/
│   └── app/
│       ├── __init__.py
│       ├── main.py                  # FastAPI app, page routes, static mount
│       ├── api/
│       │   └── v1/
│       │       ├── endpoints.py     # /api/v1 router aggregator
│       │       └── routes/
│       │           └── sandbox.py   # Upload + sample CSV endpoints
│       ├── core/
│       │   └── config.py            # Environment-based settings
│       ├── data/
│       │   ├── bbt_sample.csv       # Example BBT dataset
│       │   └── blog-archive.json    # Blog/monograph metadata
│       ├── models/
│       │   └── schemas.py           # Pydantic request/response models
│       ├── repositories/            # Reserved for data-access layer
│       ├── services/
│       │   ├── bbt_model.py         # statsmodels MLEModel definition
│       │   ├── data_loader.py       # CSV parsing & validation
│       │   └── forecasting.py       # Model fit, smoothing, forecast
│       ├── static/                  # Favicons, web manifest
│       │   ├── favicon.ico
│       │   ├── favicon-16x16.png
│       │   ├── favicon-32x32.png
│       │   ├── apple-touch-icon.png
│       │   ├── android-chrome-192x192.png
│       │   ├── android-chrome-512x512.png
│       │   └── site.webmanifest
│       ├── templates/
│       │   ├── index.html           # Landing page
│       │   └── blog-archive.html    # Blog archive page
│       └── utils/                   # Reserved for helpers
├── pyproject.toml
├── uv.lock
├── .env.example
├── .python-version                  # 3.13
└── README.md
```

---

## Getting started

Requires [uv](https://docs.astral.sh/uv/) and Python 3.13+.

```bash
# Install dependencies and the project (editable)
uv sync

# Run the app with auto-reload
uv run fastapi dev src/app/main.py --port 9003
```

Then open:

- <http://127.0.0.1:9003/> — landing page
- <http://127.0.0.1:9003/blog-archive> — blog archive
- <http://127.0.0.1:9003/docs> — interactive OpenAPI docs

Alternatively, if the project is installed in the environment:

```bash
uv run uvicorn app.main:app --reload --port 9003
```

---

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Landing page (HTML) |
| `GET` | `/blog-archive` | Blog archive page (HTML) |
| `POST` | `/api/v1/sandbox/upload` | Upload a BBT CSV (`file`) with optional `horizon` form field (default `7`, clamped to `1–60`). Returns observations, smoothed series, forecast band, fitted parameters, log-likelihood, and AIC. |
| `GET` | `/api/v1/sandbox/sample-csv` | Download `bbt_sample.csv` |
| `GET` | `/static/{path}` | Static assets (favicons, web manifest) |
| `GET` | `/docs`, `/redoc` | Generated API documentation |

Example:

```bash
curl -F "file=@src/app/data/bbt_sample.csv" -F "horizon=14" \
  http://127.0.0.1:9003/api/v1/sandbox/upload
```

### CSV format

```csv
date,temperature
2026-01-01,36.45
2026-01-02,36.52
```

Validation rules (`src/app/services/data_loader.py`):

- Required columns: `date`, `temperature` (case/whitespace tolerant).
- Maximum upload size: **5 MB**; maximum **5000** rows.
- Dates are sorted, duplicates keep the last value, and calendar gaps are linearly interpolated to a daily index.
- Minimum **10** daily observations; constant series are rejected.
- Non-parseable rows are dropped; a file with no valid rows is rejected.

### Model

`BBTStateSpaceModel` is a local-level (random-walk plus observation noise) state-space model built on `statsmodels`' `MLEModel`:

- state: latent BBT level; observation: measured temperature,
- variances `sigma2_state` and `sigma2_obs` estimated by maximum likelihood,
- smoothed state from the Kalman smoother,
- forecast confidence intervals from the fitted model.

---

## Static assets & favicons

Favicons are **not** served from the project root. They live in `src/app/static/`, which is mounted in `src/app/main.py`:

```python
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
```

Both templates reference them with absolute `/static/...` paths:

```html
<link rel="icon" href="/static/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/static/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/static/favicon-16x16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/static/apple-touch-icon.png">
<link rel="manifest" href="/static/site.webmanifest">
```

If you regenerate favicons, place the files in `src/app/static/` and keep the manifest icon paths (`/static/android-chrome-*.png`) in sync with `site.webmanifest`.

---

## Configuration

Settings are read from environment variables in `src/app/core/config.py`:

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_NAME` | `timeseries-app` | Application name |
| `APP_ENV` | `local` | Runtime environment label |
| `PORT` | `9003` | Intended server port |
| `SECRET_KEY` | `your-secret-key` | Placeholder secret |

> The current pages and API do not consume these values yet; the app uses FastAPI/uvicorn defaults. `.env` files are not auto-loaded, so export variables in your shell or configure them in your deployment platform.

---

## Deployment

The repository includes a Vercel entrypoint in `pyproject.toml`:

```toml
[tool.vercel]
entrypoint = "src.app.main:app"
```

Static mounting uses paths resolved relative to `src/app/main.py`, so it works in serverless deployments as long as the `src/app/static` and `src/app/templates` directories are included in the build output.

---

## Notes

- Styling is delivered through the Tailwind CDN at runtime, with a custom design-token theme in each template; fonts are loaded from Google Fonts.
- `src/app/repositories/` and `src/app/utils/` are reserved for future data-access and helper code.
- There is currently no automated test suite.
