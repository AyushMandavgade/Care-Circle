# Care Circle — Premium Streamlit Prototype

A polished, interactive Python + Streamlit prototype for the Care Circle connected-care concept.

## Included
- Overview dashboard
- Patient health monitoring with editable simulated BP, SpO₂, heart-rate and temperature readings
- Quick normal / high-BP / low-oxygen demo scenarios
- Threshold-based in-app guardian alerts and acknowledgement
- Care team task assignment and completion
- Appointment scheduling
- Health history charts and CSV export
- Configurable demo alert thresholds
- Custom styling embedded in `app.py` (no separate HTML/CSS frontend)

## Run on Windows
Open PowerShell in the folder containing `app.py` and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Important
This is a demonstration prototype. All people and health readings are fictional/simulated. It does not connect to Wokwi, physical medical devices, a backend database, or real mobile push notifications. Alert thresholds are illustrative and are not medical advice.
