CARE CIRCLE — FRONTEND ONLY

This folder contains a single-patient Streamlit frontend prototype.
No backend, database, API server, ESP32 connection, or phone notification service is included.

Run on Windows PowerShell:
  python -m pip install -r requirements.txt
  python -m streamlit run app.py

Open:
  http://localhost:8501

To preview readings:
  Open Health Monitoring and click "Load sample sensor packet".
  These values are illustrative demo data only, not actual sensor measurements.

The UI includes:
  - Overview
  - Health Monitoring
  - Alerts & Notifications
  - Care Team
  - Appointments
  - Health History
  - My Profile
  - Settings / configurable demo thresholds

Important technical note:
A Streamlit frontend by itself cannot receive HTTP POST packets from a Wokwi ESP32.
A backend/API or compatible data bridge is required later for actual live device readings.
All profile edits, appointments, tasks, thresholds, and demo readings are held in
Streamlit session state and are not persisted after the session ends.
