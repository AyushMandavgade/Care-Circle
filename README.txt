CARE CIRCLE — INTEGRATED FRONTEND + BACKEND

PROJECT STRUCTURE
- app.py                         Streamlit frontend
- backend/main.py                FastAPI application
- backend/models.py              SQLAlchemy database models
- backend/database.py            Database connection (SQLite by default)
- backend/agents/                Optional AI care-summary/research integration
- backend/services/              Health rules, notifications, task scheduler
- requirements.txt               Combined frontend/backend dependencies
- .env.example                   Optional environment configuration

IMPORTANT
- The frontend calls the FastAPI backend at http://127.0.0.1:8000 by default.
- Both frontend and backend use the same backend database. The Streamlit app does not create a second database.
- The backend creates tables and demo records on first startup.
- The current demo patient names remain Ananya Sharma, Rajesh Sharma and Meera Patel. No patient data was renamed or deleted during integration.
- No existing database file was included in the uploaded backend ZIP. If you already have care_circle.db in your original project, copy it into this integrated project root before starting the backend, or configure DATABASE_URL appropriately.
- Do not use real patient data or expose this API publicly until authentication and authorization are implemented. The API routes currently do not enforce user login/ownership.
- Health thresholds are demonstration rules, not validated clinical guidance.

SETUP (Windows PowerShell)
1. Extract this ZIP.
2. Open VS Code terminal in the extracted care_circle_integrated folder.
3. Create and activate a virtual environment:
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
4. Install dependencies:
   python -m pip install --upgrade pip
   pip install -r requirements.txt

START THE BACKEND — TERMINAL 1
From the project root (the folder containing app.py and backend/):
   python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

Check:
   http://127.0.0.1:8000/health
API documentation:
   http://127.0.0.1:8000/docs

START THE FRONTEND — TERMINAL 2
Open a second terminal in the same project root, activate the same virtual environment:
   .\.venv\Scripts\Activate.ps1
Then run:
   streamlit run app.py

Open the Streamlit URL shown in the terminal, normally:
   http://localhost:8501

CONNECTION
- In the Streamlit sidebar, the FastAPI base URL should be http://127.0.0.1:8000.
- Click “Refresh backend data” if needed.
- Keep both terminals running while using the dashboard.

OPTIONAL ENVIRONMENT FILE
Copy .env.example to .env and fill only the keys you actually use.
Gemini/Olostep AI features are optional. The dashboard and standard API endpoints can run without those keys.
Do not paste API keys into chat or commit .env to Git.

OPTIONAL AI PACKAGES
If you want CrewAI care-summary and Olostep research features, install compatible versions separately:
   pip install crewai crewai-olostep
Check compatibility with your Python version and the package versions used by your team.

IOT
- Physical/Wokwi sensor data should POST to /iot/readings.
- If IOT_API_KEY is configured, send it in the X-IOT-Key header.
- The sample-reading button in Streamlit sends a demo packet to /health/readings; it is not a physical sensor reading.
