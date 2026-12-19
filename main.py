from contextlib import asynccontextmanager
from datetime import date, timedelta
from fastapi import FastAPI, Depends, Header, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import desc
from sqlalchemy.orm import Session
from backend.database import Base, engine, get_db, SessionLocal
from backend.models import Patient, HealthReading, Alert, CareTask, Appointment, Threshold, MessageLog
from backend.schemas import ReadingIn, TaskIn, AppointmentIn, ThresholdsIn, ProfileIn
from backend.services.health_monitor import evaluate, DEFAULTS, threshold_dict
from backend.services.notification_service import simulate_notification
from backend.services.scheduler import start_scheduler, stop_scheduler
from backend.agents.care_coordinator import build_care_summary, olostep_research
from backend.config import settings

PATIENTS = ["Ananya Sharma", "Rajesh Sharma", "Meera Patel"]
CAREGIVERS = ["Priya Nair", "Rohan Das", "Kavita Rao"]

class ConnectionManager:
    def __init__(self): self.active = set()
    async def connect(self, ws):
        await ws.accept(); self.active.add(ws)
    def disconnect(self, ws): self.active.discard(ws)
    async def broadcast(self, payload):
        stale = []
        for ws in list(self.active):
            try: await ws.send_json(payload)
            except Exception: stale.append(ws)
        for ws in stale: self.disconnect(ws)

manager = ConnectionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        for name in PATIENTS:
            if not db.query(Patient).filter_by(name=name).first():
                db.add(Patient(name=name))
        if not db.query(Threshold).first(): db.add(Threshold(id=1, **DEFAULTS))
        if db.query(CareTask).count() == 0:
            db.add_all([
                CareTask(task="Morning wellness check", patient=PATIENTS[0], caregiver=CAREGIVERS[0], due="Today · 10:00 AM"),
                CareTask(task="Pick up prescribed medicines", patient=PATIENTS[1], caregiver=CAREGIVERS[1], due="Today · 01:00 PM"),
                CareTask(task="Evening walk assistance", patient=PATIENTS[2], caregiver=CAREGIVERS[2], due="Today · 05:30 PM", done=True),
            ])
        if db.query(Appointment).count() == 0:
            db.add_all([
                Appointment(patient=PATIENTS[0], type="General check-up", date=date.today()+timedelta(days=1), time="10:30 AM", provider="Dr. Mehta"),
                Appointment(patient=PATIENTS[1], type="Cardiology follow-up", date=date.today()+timedelta(days=3), time="12:00 PM", provider="Dr. Shah"),
            ])
        db.commit()
    finally: db.close()
    start_scheduler()
    yield
    stop_scheduler()

app = FastAPI(title="Care Circle API", version="2.0.0", lifespan=lifespan)
# Restrict this list to your frontend's origin before deployment.
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def r_out(x):
    return {"id":x.id,"patient":x.patient,"systolic":x.systolic,"diastolic":x.diastolic,"spo2":x.spo2,"heart_rate":x.heart_rate,"temperature":x.temperature,"source":x.source,"recorded_at":x.recorded_at.isoformat()}
def a_out(x):
    return {"id":x.id,"patient":x.patient,"title":x.title,"detail":x.detail,"time":x.created_at.strftime("%d %b %Y, %I:%M %p"),"severity":x.severity,"acknowledged":x.acknowledged}
def t_out(x):
    return {"id":x.id,"task":x.task,"patient":x.patient,"caregiver":x.caregiver,"due":x.due,"done":x.done}
def p_out(x):
    return {"id":x.id,"patient":x.patient,"type":x.type,"date":x.date.isoformat(),"time":x.time,"provider":x.provider}

@app.get("/health")
def health(): return {"status":"ok", "service":"Care Circle API", "version":"2.0.0"}

@app.get("/bootstrap")
def bootstrap(db: Session = Depends(get_db)):
    threshold = db.query(Threshold).first()
    return {
        "patients": PATIENTS, "caregivers": CAREGIVERS,
        "readings": [r_out(x) for x in db.query(HealthReading).order_by(HealthReading.recorded_at).all()],
        "alerts": [a_out(x) for x in db.query(Alert).order_by(desc(Alert.created_at)).all()],
        "tasks": [t_out(x) for x in db.query(CareTask).order_by(desc(CareTask.id)).all()],
        "appointments": [p_out(x) for x in db.query(Appointment).order_by(Appointment.date).all()],
        "thresholds": threshold_dict(threshold) if threshold else DEFAULTS,
        "profiles": [{"name":p.name,"age":p.age,"guardian_name":p.guardian_name,"guardian_phone":p.guardian_phone,"guardian_email":p.guardian_email,"caregiver_name":p.caregiver_name,"device_id":p.device_id} for p in db.query(Patient).all()],
    }

@app.get("/patients")
def patients(db: Session = Depends(get_db)):
    return [{"id":p.id,"name":p.name,"age":p.age,"guardian_name":p.guardian_name,"guardian_phone":p.guardian_phone,"guardian_email":p.guardian_email,"caregiver_name":p.caregiver_name,"device_id":p.device_id} for p in db.query(Patient).order_by(Patient.name).all()]

@app.put("/patients/{patient_name}/profile")
def update_profile(patient_name: str, data: ProfileIn, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter_by(name=patient_name).first()
    if not patient: raise HTTPException(404, "Patient not found")
    for key, value in data.model_dump().items(): setattr(patient, key, value)
    db.commit(); db.refresh(patient)
    return {"name":patient.name,"age":patient.age,"guardian_name":patient.guardian_name,"guardian_phone":patient.guardian_phone,"guardian_email":patient.guardian_email,"caregiver_name":patient.caregiver_name,"device_id":patient.device_id}

@app.get("/health/readings")
def readings(patient: str | None = None, limit: int = 1000, db: Session = Depends(get_db)):
    q = db.query(HealthReading)
    if patient: q = q.filter(HealthReading.patient == patient)
    return [r_out(x) for x in q.order_by(desc(HealthReading.recorded_at)).limit(min(max(limit, 1), 5000)).all()]

async def persist_reading(data: ReadingIn, db: Session):
    row = HealthReading(**data.model_dump()); db.add(row); db.flush()
    threshold = db.query(Threshold).first(); limits = threshold_dict(threshold) if threshold else DEFAULTS
    created = []
    patient = db.query(Patient).filter_by(name=data.patient).first()
    recipient = patient.guardian_name if patient and patient.guardian_name else "Guardian"
    for title, detail, severity in evaluate(data.model_dump(), limits):
        alert = Alert(patient=data.patient, title=title, detail=detail, severity=severity)
        db.add(alert); db.flush(); created.append(a_out(alert))
        simulate_notification(db, recipient, f"{severity.upper()}: {data.patient} — {title}: {detail}")
    db.commit()
    result = {"reading":r_out(row), "alerts":created}
    await manager.broadcast({"type":"health_reading", **result})
    return result

@app.post("/health/readings")
async def add_reading(data: ReadingIn, db: Session = Depends(get_db)):
    return await persist_reading(data, db)

@app.post("/iot/readings")
async def iot_reading(data: ReadingIn, x_iot_key: str | None = Header(default=None), db: Session = Depends(get_db)):
    if settings.iot_api_key and x_iot_key != settings.iot_api_key:
        raise HTTPException(401, "Invalid IoT key")
    return await persist_reading(data, db)

@app.get("/alerts")
def alerts(db: Session = Depends(get_db)):
    return [a_out(x) for x in db.query(Alert).order_by(desc(Alert.created_at)).all()]

@app.patch("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.get(Alert, alert_id)
    if not alert: raise HTTPException(404, "Alert not found")
    alert.acknowledged = True; db.commit()
    await manager.broadcast({"type":"alert_acknowledged", "alert_id":alert_id})
    return a_out(alert)

@app.get("/tasks")
def tasks(db: Session = Depends(get_db)):
    return [t_out(x) for x in db.query(CareTask).order_by(desc(CareTask.id)).all()]

@app.post("/tasks")
async def create_task(data: TaskIn, db: Session = Depends(get_db)):
    row = CareTask(**data.model_dump()); db.add(row); db.commit(); db.refresh(row)
    result = t_out(row); await manager.broadcast({"type":"task_created", "task":result}); return result

@app.patch("/tasks/{task_id}/complete")
async def complete_task(task_id: int, db: Session = Depends(get_db)):
    row = db.get(CareTask, task_id)
    if not row: raise HTTPException(404, "Task not found")
    row.done = True; db.commit()
    await manager.broadcast({"type":"task_completed", "task_id":task_id})
    return t_out(row)

@app.get("/appointments")
def appointments(db: Session = Depends(get_db)):
    return [p_out(x) for x in db.query(Appointment).order_by(Appointment.date).all()]

@app.post("/appointments")
async def create_appointment(data: AppointmentIn, db: Session = Depends(get_db)):
    row = Appointment(**data.model_dump()); db.add(row); db.commit(); db.refresh(row)
    result = p_out(row); await manager.broadcast({"type":"appointment_created", "appointment":result}); return result

@app.put("/settings/thresholds")
def update_thresholds(data: ThresholdsIn, db: Session = Depends(get_db)):
    row = db.query(Threshold).first()
    if not row: row = Threshold(id=1, **data.model_dump()); db.add(row)
    else:
        for key, value in data.model_dump().items(): setattr(row, key, value)
    db.commit(); return threshold_dict(row)

@app.post("/ai/care-summary")
def ai_care_summary(db: Session = Depends(get_db)):
    open_alerts = db.query(Alert).filter(Alert.acknowledged.is_(False)).all()
    open_tasks = db.query(CareTask).filter(CareTask.done.is_(False)).all()
    upcoming = db.query(Appointment).filter(Appointment.date >= date.today()).order_by(Appointment.date).all()
    context = "Open alerts: " + "; ".join(f"{x.patient}: {x.title} ({x.severity})" for x in open_alerts)
    context += "\nOpen tasks: " + "; ".join(f"{x.task} for {x.patient}, assigned to {x.caregiver}, due {x.due}" for x in open_tasks)
    context += "\nUpcoming appointments: " + "; ".join(f"{x.patient}: {x.type} on {x.date} at {x.time}" for x in upcoming)
    return {"summary":build_care_summary(context)}

@app.post("/ai/research")
def ai_research(data: dict):
    question = str(data.get("question", "")).strip()
    if not question: raise HTTPException(400, "question is required")
    return {"result":olostep_research(question)}

@app.get("/messages")
def messages(db: Session = Depends(get_db)):
    rows = db.query(MessageLog).order_by(desc(MessageLog.created_at)).limit(100).all()
    return [{"id":x.id,"recipient":x.recipient,"channel":x.channel,"message":x.message,"status":x.status,"created_at":x.created_at.isoformat()} for x in rows]

@app.websocket("/ws/updates")
async def websocket_updates(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws)
