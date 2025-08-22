# Data Pipeline Monitor — Demo (Mock-only)

A lightweight, public-friendly demo of the Data Pipeline Monitor. It runs with mock data only and disables any private/pro features behind a feature flag.

- App: `demo/monitoring/dashboard.py`
- Mode: Mock-only (no cloud dependencies)
- License: Non-commercial (BUSL-1.1). See `LICENSE`.

## Feature Flag

```bash
# Default is false
ENABLE_PRO=false
```

In code:
```python
ENABLE_PRO = os.getenv("ENABLE_PRO", "false").lower() in ("1","true")
if ENABLE_PRO:
    from monitoring_core import ProFeatures  # private package (not included)
else:
    ProFeatures = None
```

## Local Run

```bash
# Python 3.10+
pip install -r requirements.txt  # streamlit, pandas, plotly
streamlit run demo/monitoring/dashboard.py
```

Create `demo/.env` (optional):
```env
ENABLE_PRO=false
```

## Streamlit Cloud (Public)

- Deploy the repo `data-pipeline-monitor-demo`.
- Add environment variable `ENABLE_PRO=false` in Streamlit Cloud settings.
- Set “Sharing: Public”.
- Grant access to private repos ONLY if you later build from private core (not needed for the demo).

## Repository Structure (Demo)

```
demo/
  monitoring/
    dashboard.py   # mock-only UI with feature flag
  README.md
  LICENSE         # BUSL-1.1 (non-commercial)
  .env.example
  requirements.txt
```

Images (optional): add dashboard screenshots under `demo/assets/` and reference them in this README.

## Notes

- PRO features (cloud connectors, lineage backends, alerts to enterprise channels…) are excluded here.
- Commercial use requires a paid license — see footer in the app.
