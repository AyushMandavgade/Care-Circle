from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# -----------------------------------------------------------------------------
# CARE CIRCLE | Premium Streamlit prototype
# All health readings and people in this demo are fictional/simulated.
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Care Circle | Connected Care",
    page_icon="💚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------- Theme / CSS ---------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
  --ink: #162b2a;
  --muted: #71817f;
  --teal: #087f78;
  --teal-dark: #075d59;
  --mint: #e9f7f3;
  --canvas: #f5f8f7;
  --line: #e6eeeb;
  --white: #ffffff;
  --orange: #e99b43;
  --red: #d85b61;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: var(--canvas); color: var(--ink); }
[data-testid="stHeader"] { background: rgba(245,248,247,.88); }
.block-container { padding-top: 1.55rem; padding-bottom: 2.5rem; max-width: 1500px; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#103c3a 0%,#0c302f 100%); border-right: 0; }
[data-testid="stSidebar"] * { color: #edf7f4 !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #b9d0cb !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding: 8px 10px; border-radius: 10px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: rgba(255,255,255,.09); }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.15); }
[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] { background: rgba(255,255,255,.10); border-color: rgba(255,255,255,.20); }
.cc-brand { display:flex; align-items:center; gap:11px; padding: 8px 4px 20px 4px; }
.cc-brand-mark { width:42px; height:42px; border-radius:14px; display:flex; align-items:center; justify-content:center; background:#d9f5eb; color:#08766d; font-size:22px; box-shadow:0 8px 22px rgba(0,0,0,.12); }
.cc-brand-title { font:800 20px 'Manrope',sans-serif; letter-spacing:-.6px; color:#fff; }
.cc-brand-sub { font-size:11px; letter-spacing:1.4px; color:#a9cbc3; text-transform:uppercase; margin-top:1px; }
.eyebrow { color:var(--teal); font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:1.5px; margin-bottom:7px; }
.page-title { font:800 clamp(25px,3vw,34px) 'Manrope',sans-serif; color:var(--ink); letter-spacing:-1.15px; line-height:1.12; margin:0; }
.page-subtitle { color:var(--muted); font-size:14px; margin-top:7px; }
.hero { background:linear-gradient(115deg,#0d615c 0%,#0c8178 55%,#36a38f 100%); border-radius:22px; padding:26px 30px; color:white; position:relative; overflow:hidden; box-shadow:0 14px 32px rgba(9,94,87,.16); }
.hero:after { content:'+'; position:absolute; right:7%; top:-62px; font-size:250px; line-height:1; color:rgba(255,255,255,.07); font-weight:300; }
.hero-kicker { font-size:11px; letter-spacing:1.8px; text-transform:uppercase; color:#c5eee3; font-weight:700; }
.hero-title { font:800 27px 'Manrope',sans-serif; color:#fff; letter-spacing:-.8px; margin:7px 0 6px; }
.hero-copy { color:#ddf4ec; font-size:13px; max-width:600px; }
.hero-chip { display:inline-flex; align-items:center; gap:7px; background:rgba(255,255,255,.15); border:1px solid rgba(255,255,255,.22); padding:7px 11px; border-radius:30px; color:#fff; font-size:11px; margin-top:16px; }
.cc-card { background:#fff; border:1px solid var(--line); border-radius:17px; padding:18px 19px; box-shadow:0 5px 18px rgba(29,65,57,.035); height:100%; }
.cc-card-title { color:#71817f; font-size:12px; font-weight:600; }
.cc-card-value { color:var(--ink); font:800 27px 'Manrope',sans-serif; letter-spacing:-.8px; margin-top:8px; }
.cc-card-note { color:#82918f; font-size:11px; margin-top:5px; }
.cc-icon { width:37px; height:37px; display:flex; align-items:center; justify-content:center; border-radius:12px; font-size:17px; margin-bottom:13px; }
.cc-section { font:800 17px 'Manrope',sans-serif; color:var(--ink); letter-spacing:-.3px; margin:3px 0 3px; }
.cc-muted { color:var(--muted); font-size:12px; }
.cc-row { display:flex; justify-content:space-between; align-items:center; gap:12px; }
.pill { display:inline-block; padding:5px 9px; border-radius:30px; font-size:10px; font-weight:700; letter-spacing:.2px; }
.pill-good { background:#e7f6ef; color:#18845d; }
.pill-warn { background:#fff3e4; color:#b87520; }
.pill-bad { background:#fdebec; color:#bf454d; }
.pill-info { background:#e8f3f5; color:#287783; }
.alert-item { border:1px solid var(--line); border-left:4px solid var(--orange); background:#fff; padding:13px 14px; border-radius:12px; margin:9px 0; }
.alert-item.critical { border-left-color:var(--red); }
.alert-item.normal { border-left-color:#2b9b70; }
.alert-title { font-size:13px; font-weight:700; color:var(--ink); }
.alert-meta { font-size:11px; color:var(--muted); margin-top:4px; }
.person-avatar { width:42px; height:42px; border-radius:14px; background:#e9f5f1; display:flex; align-items:center; justify-content:center; color:#08786f; font-weight:800; font-size:14px; }
.device-tile { border:1px solid var(--line); border-radius:15px; padding:15px; background:#fff; }
.device-name { color:#768582; font-size:11px; font-weight:600; }
.device-value { color:var(--ink); font:800 25px 'Manrope',sans-serif; margin:7px 0 2px; }
.device-unit { color:#8a9996; font-size:11px; }
div[data-testid="stButton"] > button { border-radius:10px; min-height:40px; font-weight:700; border:1px solid #dbe8e4; transition:all .15s ease; }
div[data-testid="stButton"] > button[kind="primary"] { background:#087f78; border-color:#087f78; color:white; }
div[data-testid="stButton"] > button[kind="primary"]:hover { background:#066a64; border-color:#066a64; }
div[data-testid="stDownloadButton"] > button { border-radius:10px; font-weight:700; }
[data-testid="stTabs"] button { font-weight:700; }
[data-testid="stMetric"] { background:#fff; border:1px solid var(--line); padding:14px 16px; border-radius:15px; }
[data-testid="stMetricLabel"] { color:#71817f; }
[data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
[data-testid="stForm"] { background:#fff; padding:18px; border:1px solid var(--line); border-radius:16px; }
hr { border-color:var(--line); }
.small-footer { color:#91a09d; font-size:10px; text-align:center; padding:22px 0 0; }
@media (max-width: 700px) {
  .block-container { padding-left:1rem; padding-right:1rem; }
  .hero { padding:22px; }
  .hero-title { font-size:23px; }
}
</style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------- State --------------------------------------
PATIENTS = ["Ananya Sharma", "Rajesh Sharma", "Meera Patel"]
CAREGIVERS = ["Priya Nair", "Rohan Das", "Kavita Rao"]

DEFAULT_THRESHOLDS = {
    "high_systolic": 140,
    "high_diastolic": 90,
    "low_systolic": 90,
    "low_spo2": 92,
    "high_heart_rate": 120,
    "low_heart_rate": 50,
    "high_temperature": 38.0,
}


def seed_history() -> list[dict[str, Any]]:
    rows = []
    now = datetime.now()
    for i in range(17, -1, -1):
        rows.append({
            "Time": now - timedelta(hours=i * 2),
            "Patient": "Ananya Sharma",
            "Systolic": random.randint(112, 132),
            "Diastolic": random.randint(72, 86),
            "SpO₂": random.randint(95, 99),
            "Heart rate": random.randint(68, 88),
            "Temperature": round(random.uniform(36.4, 37.2), 1),
        })
    return rows


if "history" not in st.session_state:
    st.session_state.history = seed_history()
if "alerts" not in st.session_state:
    st.session_state.alerts = [
        {"id": 1, "patient": "Rajesh Sharma", "title": "Blood pressure slightly elevated", "detail": "148/92 mmHg · Repeat reading recommended", "time": "Today, 09:42 AM", "severity": "warning", "acknowledged": False},
        {"id": 2, "patient": "Ananya Sharma", "title": "Daily medication reminder", "detail": "Morning medication marked as pending", "time": "Today, 08:30 AM", "severity": "info", "acknowledged": False},
    ]
if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {"task": "Morning wellness check", "patient": "Ananya Sharma", "caregiver": "Priya Nair", "due": "Today · 10:00 AM", "done": False},
        {"task": "Pick up prescribed medicines", "patient": "Rajesh Sharma", "caregiver": "Rohan Das", "due": "Today · 01:00 PM", "done": False},
        {"task": "Evening walk assistance", "patient": "Meera Patel", "caregiver": "Kavita Rao", "due": "Today · 05:30 PM", "done": True},
    ]
if "appointments" not in st.session_state:
    st.session_state.appointments = [
        {"patient": "Ananya Sharma", "type": "General check-up", "date": date.today() + timedelta(days=1), "time": "10:30 AM", "provider": "Dr. Mehta"},
        {"patient": "Rajesh Sharma", "type": "Cardiology follow-up", "date": date.today() + timedelta(days=3), "time": "12:00 PM", "provider": "Dr. Shah"},
    ]
if "thresholds" not in st.session_state:
    st.session_state.thresholds = DEFAULT_THRESHOLDS.copy()
if "next_alert_id" not in st.session_state:
    st.session_state.next_alert_id = 3


def add_alert(patient: str, title: str, detail: str, severity: str = "warning") -> None:
    st.session_state.alerts.insert(0, {
        "id": st.session_state.next_alert_id,
        "patient": patient,
        "title": title,
        "detail": detail,
        "time": datetime.now().strftime("Today, %I:%M %p"),
        "severity": severity,
        "acknowledged": False,
    })
    st.session_state.next_alert_id += 1


def assess_reading(reading: dict[str, Any], thresholds: dict[str, float]) -> list[tuple[str, str, str]]:
    issues = []
    if reading["Systolic"] >= thresholds["high_systolic"] or reading["Diastolic"] >= thresholds["high_diastolic"]:
        issues.append(("High blood pressure reading", f"{reading['Systolic']}/{reading['Diastolic']} mmHg", "warning"))
    if reading["Systolic"] <= thresholds["low_systolic"]:
        issues.append(("Low systolic blood pressure", f"{reading['Systolic']} mmHg", "warning"))
    if reading["SpO₂"] < thresholds["low_spo2"]:
        issues.append(("Low oxygen saturation reading", f"SpO₂ {reading['SpO₂']}%", "critical"))
    if reading["Heart rate"] > thresholds["high_heart_rate"]:
        issues.append(("High heart rate reading", f"{reading['Heart rate']} BPM", "warning"))
    if reading["Heart rate"] < thresholds["low_heart_rate"]:
        issues.append(("Low heart rate reading", f"{reading['Heart rate']} BPM", "warning"))
    if reading["Temperature"] >= thresholds["high_temperature"]:
        issues.append(("Elevated temperature reading", f"{reading['Temperature']} °C", "warning"))
    return issues


def page_heading(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="eyebrow">{eyebrow}</div><div class="page-title">{title}</div><div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def metric_card(icon: str, label: str, value: str, note: str, tint: str = "#e9f7f3") -> None:
    st.markdown(
        f'''<div class="cc-card"><div class="cc-icon" style="background:{tint}">{icon}</div>
        <div class="cc-card-title">{label}</div><div class="cc-card-value">{value}</div>
        <div class="cc-card-note">{note}</div></div>''',
        unsafe_allow_html=True,
    )


def status_pill(text: str, kind: str = "good") -> str:
    return f'<span class="pill pill-{kind}">{text}</span>'


def build_chart(df: pd.DataFrame, y: str, color: str, title: str, unit: str = "") -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["Time"], y=df[y], mode="lines+markers", name=title,
        line=dict(color=color, width=3, shape="spline"),
        marker=dict(size=6, color=color),
        fill="tozeroy", fillcolor="rgba(8,127,120,0.08)",
        hovertemplate=f"%{{x|%d %b, %I:%M %p}}<br><b>%{{y}} {unit}</b><extra></extra>",
    ))
    fig.update_layout(
        height=265, margin=dict(l=4, r=8, t=12, b=5),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#71817f", size=10),
        xaxis=dict(showgrid=False, linecolor="#e7eeeb", tickformat="%I %p"),
        yaxis=dict(showgrid=True, gridcolor="#edf2f0", zeroline=False, title=None),
        showlegend=False,
    )
    return fig


# --------------------------------- Sidebar ------------------------------------
with st.sidebar:
    st.markdown(
        '<div class="cc-brand"><div class="cc-brand-mark">✚</div><div><div class="cc-brand-title">Care Circle</div><div class="cc-brand-sub">Connected care platform</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='font-size:10px;letter-spacing:1.5px;color:#8fb8af;font-weight:700;margin:8px 0'>WORKSPACE</div>", unsafe_allow_html=True)
    page = st.radio(
        "Navigate",
        ["Overview", "Health Monitoring", "Alerts & Notifications", "Care Team", "Appointments", "Health History", "Settings"],
        label_visibility="collapsed",
        format_func=lambda x: {
            "Overview": "⌂   Overview",
            "Health Monitoring": "♡   Health monitoring",
            "Alerts & Notifications": "◉   Alerts & notifications",
            "Care Team": "♧   Care team",
            "Appointments": "▦   Appointments",
            "Health History": "⌁   Health history",
            "Settings": "⚙   Settings",
        }[x],
    )
    st.divider()
    role = st.selectbox("VIEW AS", ["Guardian", "Patient", "Caregiver", "Administrator"], index=0)
    selected_patient = st.selectbox("PATIENT PROFILE", PATIENTS, index=0)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.markdown(
        '<div style="background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.13);border-radius:13px;padding:13px"><div style="font-size:11px;color:#b9d0cb">DEMO ENVIRONMENT</div><div style="font-size:13px;font-weight:700;color:#fff;margin-top:4px">● Simulation mode active</div><div style="font-size:10px;color:#9fc2b9;margin-top:5px">No physical medical device connected</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:20px'></div><div style='font-size:10px;color:#82aaa1'>CARE CIRCLE · PROTOTYPE v2.0</div>", unsafe_allow_html=True)

# Common data
history_df = pd.DataFrame(st.session_state.history)
patient_rows = history_df[history_df["Patient"] == selected_patient]
latest = patient_rows.iloc[-1].to_dict() if not patient_rows.empty else {
    "Systolic": 124, "Diastolic": 80, "SpO₂": 97, "Heart rate": 76, "Temperature": 36.8, "Time": datetime.now()
}
active_alerts = [a for a in st.session_state.alerts if not a["acknowledged"]]

# --------------------------------- Overview -----------------------------------
if page == "Overview":
    page_heading("YOUR CARE, CONNECTED", "Good day 👋", "A clear picture of the people and health updates that matter today.")
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    st.markdown(
        f'''<div class="hero"><div class="hero-kicker">Care Circle overview</div>
        <div class="hero-title">A little more care. A lot more peace of mind.</div>
        <div class="hero-copy">Stay connected to patient wellness, caregiver activity and important health updates — all in one place.</div>
        <div class="hero-chip">● Demo system online <span style="opacity:.65">|</span> {datetime.now().strftime('%A, %d %B %Y')}</div></div>''',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:17px'></div>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("♡", "Connected patients", "03", "All profiles up to date")
    with c2: metric_card("♧", "Care team members", "03", "2 currently on duty", "#edf2ff")
    with c3: metric_card("◉", "Open notifications", f"{len(active_alerts):02d}", "Needs your attention", "#fff3e4")
    with c4: metric_card("▦", "Scheduled visits", f"{len(st.session_state.appointments):02d}", "Upcoming appointments", "#f1edff")

    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown('<div class="cc-section">Patient wellness snapshot</div><div class="cc-muted">Latest simulated readings for your selected patient</div>', unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        a, b, c, d = st.columns(4)
        with a: metric_card("♥", "Blood pressure", f"{latest['Systolic']}/{latest['Diastolic']}", "mmHg · latest reading", "#fff0ed")
        with b: metric_card("◉", "Oxygen level", f"{latest['SpO₂']}%", "SpO₂ · latest reading", "#eaf4ff")
        with c: metric_card("↗", "Heart rate", f"{latest['Heart rate']}", "BPM · latest reading", "#f4efff")
        with d: metric_card("♨", "Temperature", f"{latest['Temperature']}°", "Celsius · latest reading", "#fff4e8")
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        if not patient_rows.empty:
            chart_df = patient_rows.tail(12).copy()
            st.markdown('<div class="cc-card"><div class="cc-row"><div><div class="cc-section">Blood pressure trend</div><div class="cc-muted">Recent readings · systolic and diastolic</div></div><span class="pill pill-info">LIVE DEMO DATA</span></div>', unsafe_allow_html=True)
            fig = go.Figure()
            for col, label, color in [("Systolic", "Systolic", "#087f78"), ("Diastolic", "Diastolic", "#e5a04b")]:
                fig.add_trace(go.Scatter(x=chart_df["Time"], y=chart_df[col], mode="lines+markers", name=label, line=dict(color=color, width=2.5), marker=dict(size=5), hovertemplate=f"{label}: %{{y}} mmHg<extra></extra>"))
            fig.update_layout(height=245, margin=dict(l=0,r=0,t=14,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans",size=10,color="#71817f"), legend=dict(orientation="h",y=1.12,x=0), xaxis=dict(showgrid=False), yaxis=dict(showgrid=True,gridcolor="#edf2f0",title=None))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="cc-section">Needs your attention</div><div class="cc-muted">Recent notifications and reminders</div>', unsafe_allow_html=True)
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        if active_alerts:
            for alert in active_alerts[:4]:
                cls = "critical" if alert["severity"] == "critical" else ""
                pill = "bad" if alert["severity"] == "critical" else ("warn" if alert["severity"] == "warning" else "info")
                st.markdown(f'<div class="alert-item {cls}"><div class="cc-row"><div class="alert-title">{alert["title"]}</div>{status_pill(alert["severity"].upper(), pill)}</div><div class="alert-meta">{alert["patient"]} · {alert["time"]}</div><div class="alert-meta">{alert["detail"]}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="cc-card"><div class="alert-title">You are all caught up 🎉</div><div class="alert-meta">No new notifications right now.</div></div>', unsafe_allow_html=True)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="cc-card"><div class="cc-section">Today’s care schedule</div><div class="cc-muted">A quick look at assigned support</div><div style="height:10px"></div>', unsafe_allow_html=True)
        for task in st.session_state.tasks[:3]:
            icon = "✓" if task["done"] else "○"
            color = "#2b9b70" if task["done"] else "#d59a42"
            st.markdown(f'<div class="cc-row" style="padding:8px 0;border-bottom:1px solid #edf2f0"><div><div style="font-size:12px;font-weight:700;color:#203735">{task["task"]}</div><div style="font-size:10px;color:#82918f">{task["caregiver"]} · {task["due"]}</div></div><span style="font-size:16px;color:{color}">{icon}</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------- Health monitoring -----------------------------
elif page == "Health Monitoring":
    page_heading("SMART HEALTH MONITORING", "Patient health monitor", "Simulate connected medical devices and see how Care Circle responds to readings.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    st.info("Prototype mode: these values are generated for demonstration only. They are not medical measurements or a substitute for clinical advice.", icon="ℹ️")

    current = patient_rows.iloc[-1].to_dict() if not patient_rows.empty else latest
    st.markdown('<div class="cc-section">Connected device readings</div><div class="cc-muted">Last saved reading for ' + selected_patient + '</div>', unsafe_allow_html=True)
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    cols = st.columns(4)
    device_info = [
        ("Blood pressure", f"{current['Systolic']}/{current['Diastolic']}", "mmHg", "♥", "#fff0ed"),
        ("Oxygen saturation", f"{current['SpO₂']}", "% SpO₂", "◉", "#eaf4ff"),
        ("Heart rate", f"{current['Heart rate']}", "BPM", "↗", "#f4efff"),
        ("Body temperature", f"{current['Temperature']}", "°C", "♨", "#fff4e8"),
    ]
    for col, item in zip(cols, device_info):
        with col:
            st.markdown(f'<div class="device-tile"><div class="cc-icon" style="background:{item[4]}">{item[3]}</div><div class="device-name">{item[0]}</div><div class="device-value">{item[1]}</div><div class="device-unit">{item[2]}</div><div style="margin-top:12px">{status_pill("SIMULATED", "info")}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.1, .9], gap="large")
    with left:
        st.markdown('<div class="cc-card"><div class="cc-section">Device simulator</div><div class="cc-muted">Adjust the controls to create a new patient reading.</div><div style="height:8px"></div>', unsafe_allow_html=True)
        with st.form("reading_form"):
            col_a, col_b = st.columns(2)
            with col_a:
                systolic = st.slider("Systolic BP (mmHg)", 70, 210, int(current["Systolic"]), 1)
                spo2 = st.slider("Oxygen saturation (%)", 70, 100, int(current["SpO₂"]), 1)
            with col_b:
                diastolic = st.slider("Diastolic BP (mmHg)", 40, 130, int(current["Diastolic"]), 1)
                heart_rate = st.slider("Heart rate (BPM)", 35, 180, int(current["Heart rate"]), 1)
            temperature = st.slider("Body temperature (°C)", 34.0, 41.0, float(current["Temperature"]), .1, format="%.1f")
            submitted = st.form_submit_button("＋  Save simulated reading", type="primary", use_container_width=True)
        if submitted:
            reading = {"Time": datetime.now(), "Patient": selected_patient, "Systolic": systolic, "Diastolic": diastolic, "SpO₂": spo2, "Heart rate": heart_rate, "Temperature": temperature}
            st.session_state.history.append(reading)
            issues = assess_reading(reading, st.session_state.thresholds)
            for title, detail, severity in issues:
                add_alert(selected_patient, title, detail, severity)
            if issues:
                st.warning(f"Saved reading. {len(issues)} alert(s) generated for the guardian dashboard.")
            else:
                st.success("Reading saved. No configured alert threshold was crossed.")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="cc-card"><div class="cc-section">Quick test scenarios</div><div class="cc-muted">Load a preset to demonstrate the alert workflow.</div><div style="height:12px"></div>', unsafe_allow_html=True)
        if st.button("✓  Normal health scenario", use_container_width=True):
            preset = {"Time": datetime.now(), "Patient": selected_patient, "Systolic": 120, "Diastolic": 78, "SpO₂": 98, "Heart rate": 76, "Temperature": 36.8}
            st.session_state.history.append(preset)
            st.success("Normal demo reading saved.")
            st.rerun()
        if st.button("⚠  High BP scenario", use_container_width=True):
            preset = {"Time": datetime.now(), "Patient": selected_patient, "Systolic": 166, "Diastolic": 102, "SpO₂": 97, "Heart rate": 88, "Temperature": 36.9}
            st.session_state.history.append(preset)
            for title, detail, severity in assess_reading(preset, st.session_state.thresholds):
                add_alert(selected_patient, title, detail, severity)
            st.success("High BP scenario saved and guardian alert generated.")
            st.rerun()
        if st.button("🚨  Low oxygen scenario", use_container_width=True):
            preset = {"Time": datetime.now(), "Patient": selected_patient, "Systolic": 126, "Diastolic": 82, "SpO₂": 87, "Heart rate": 112, "Temperature": 37.0}
            st.session_state.history.append(preset)
            for title, detail, severity in assess_reading(preset, st.session_state.thresholds):
                add_alert(selected_patient, title, detail, severity)
            st.success("Low oxygen scenario saved and priority alert generated.")
            st.rerun()
        st.markdown("<hr><div class='cc-muted'>Demo flow: device value → Python threshold check → saved reading → guardian notification centre.</div></div>", unsafe_allow_html=True)

# ----------------------------------- Alerts -----------------------------------
elif page == "Alerts & Notifications":
    page_heading("NOTIFICATION CENTRE", "Alerts & notifications", "Review health alerts and care reminders generated by the prototype.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    total = len(st.session_state.alerts)
    pending = len(active_alerts)
    acknowledged = total - pending
    a, b, c = st.columns(3)
    with a: metric_card("◉", "Total notifications", str(total), "Across all patient profiles")
    with b: metric_card("!", "Awaiting review", str(pending), "Needs acknowledgement", "#fff3e4")
    with c: metric_card("✓", "Acknowledged", str(acknowledged), "Reviewed notifications", "#e9f7f3")
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    filter_choice = st.radio("Show", ["All", "Needs review", "Acknowledged"], horizontal=True, label_visibility="collapsed")
    for alert in st.session_state.alerts:
        if filter_choice == "Needs review" and alert["acknowledged"]: continue
        if filter_choice == "Acknowledged" and not alert["acknowledged"]: continue
        severity = alert["severity"]
        pill = "bad" if severity == "critical" else ("warn" if severity == "warning" else "info")
        st.markdown(f'<div class="alert-item {"critical" if severity == "critical" else ""}"><div class="cc-row"><div class="alert-title">{alert["title"]}</div>{status_pill("ACKNOWLEDGED" if alert["acknowledged"] else severity.upper(), "good" if alert["acknowledged"] else pill)}</div><div class="alert-meta">{alert["patient"]} · {alert["time"]}</div><div class="alert-meta">{alert["detail"]}</div></div>', unsafe_allow_html=True)
        if not alert["acknowledged"]:
            if st.button("Acknowledge", key=f"ack_{alert['id']}"):
                alert["acknowledged"] = True
                st.rerun()

# ---------------------------------- Care team ---------------------------------
elif page == "Care Team":
    page_heading("PEOPLE WHO MAKE CARE HAPPEN", "Your care team", "Coordinate support, assign tasks and keep everyone on the same page.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    team = [
        ("PN", "Priya Nair", "Primary caregiver", "Available", "#e7f6ef", "Morning care · Medication support"),
        ("RD", "Rohan Das", "Home care assistant", "On a visit", "#eaf2ff", "Daily assistance · Patient transport"),
        ("KR", "Kavita Rao", "Wellness companion", "Available", "#f4efff", "Mobility support · Companionship"),
    ]
    cards = st.columns(3)
    for col, (initials, name, role_text, status, tint, skills) in zip(cards, team):
        with col:
            st.markdown(f'<div class="cc-card"><div class="cc-row"><div class="person-avatar" style="background:{tint}">{initials}</div>{status_pill(status.upper(), "good" if status == "Available" else "info")}</div><div style="font:800 16px Manrope;color:#162b2a;margin-top:13px">{name}</div><div class="cc-muted">{role_text}</div><div style="font-size:11px;color:#71817f;margin-top:13px">{skills}</div></div>', unsafe_allow_html=True)
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        st.markdown('<div class="cc-card"><div class="cc-section">Assign a care task</div><div class="cc-muted">Create a task for a caregiver.</div><div style="height:10px"></div>', unsafe_allow_html=True)
        with st.form("task_form"):
            task_name = st.text_input("Task description", placeholder="e.g. Assist with evening walk")
            task_patient = st.selectbox("Patient", PATIENTS, key="task_patient")
            task_caregiver = st.selectbox("Assign to", CAREGIVERS)
            due_time = st.selectbox("Due", ["Today · 10:00 AM", "Today · 01:00 PM", "Today · 05:30 PM", "Tomorrow · 09:00 AM"])
            add_task = st.form_submit_button("Assign task", type="primary", use_container_width=True)
        if add_task:
            if task_name.strip():
                st.session_state.tasks.insert(0, {"task": task_name.strip(), "patient": task_patient, "caregiver": task_caregiver, "due": due_time, "done": False})
                st.success("Task assigned.")
                st.rerun()
            else:
                st.error("Enter a task description first.")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="cc-card"><div class="cc-section">Task board</div><div class="cc-muted">Mark tasks complete as care is delivered.</div><div style="height:10px"></div>', unsafe_allow_html=True)
        for i, task in enumerate(st.session_state.tasks):
            col_text, col_action = st.columns([4, 1])
            with col_text:
                st.markdown(f'<div style="padding:8px 0"><div style="font-size:12px;font-weight:700;color:#203735">{task["task"]}</div><div style="font-size:10px;color:#82918f">{task["patient"]} · {task["caregiver"]} · {task["due"]}</div></div>', unsafe_allow_html=True)
            with col_action:
                if not task["done"]:
                    if st.button("Done", key=f"task_done_{i}"):
                        task["done"] = True
                        st.rerun()
                else:
                    st.markdown(status_pill("DONE", "good"), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------- Appointments --------------------------------
elif page == "Appointments":
    page_heading("PLAN AND STAY ON TRACK", "Appointments", "Keep consultations and important care visits organised.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    left, right = st.columns([.9, 1.1], gap="large")
    with left:
        st.markdown('<div class="cc-card"><div class="cc-section">Book a new appointment</div><div class="cc-muted">Add a visit to the demo schedule.</div><div style="height:10px"></div>', unsafe_allow_html=True)
        with st.form("appointment_form"):
            ap_patient = st.selectbox("Patient", PATIENTS)
            ap_type = st.selectbox("Appointment type", ["General check-up", "Cardiology follow-up", "Medication review", "Physiotherapy", "Other consultation"])
            ap_date = st.date_input("Date", value=date.today() + timedelta(days=2), min_value=date.today())
            ap_time = st.selectbox("Time", ["09:00 AM", "10:30 AM", "12:00 PM", "02:00 PM", "04:30 PM"])
            ap_provider = st.text_input("Doctor / provider", placeholder="e.g. Dr. Mehta")
            save_ap = st.form_submit_button("＋  Add appointment", type="primary", use_container_width=True)
        if save_ap:
            st.session_state.appointments.append({"patient": ap_patient, "type": ap_type, "date": ap_date, "time": ap_time, "provider": ap_provider.strip() or "To be confirmed"})
            st.success("Appointment added to the schedule.")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="cc-card"><div class="cc-section">Upcoming appointments</div><div class="cc-muted">Your household’s scheduled visits</div><div style="height:10px"></div>', unsafe_allow_html=True)
        upcoming = sorted(st.session_state.appointments, key=lambda x: (x["date"], x["time"]))
        if upcoming:
            for ap in upcoming:
                st.markdown(f'<div class="cc-row" style="padding:12px 0;border-bottom:1px solid #edf2f0"><div><div style="font-size:13px;font-weight:700;color:#203735">{ap["type"]}</div><div style="font-size:11px;color:#82918f">{ap["patient"]} · {ap["provider"]}</div></div><div style="text-align:right"><div style="font-size:12px;font-weight:700;color:#087f78">{ap["date"].strftime("%d %b %Y")}</div><div style="font-size:10px;color:#82918f">{ap["time"]}</div></div></div>', unsafe_allow_html=True)
        else:
            st.markdown("No appointments scheduled yet.")
        st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------- Health history ------------------------------
elif page == "Health History":
    page_heading("UNDERSTAND THE PATTERNS", "Health history", "Review previous simulated readings and export the data for your prototype demo.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    df = pd.DataFrame(st.session_state.history)
    df = df[df["Patient"] == selected_patient].sort_values("Time")
    if not df.empty:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown('<div class="cc-card"><div class="cc-section">Blood pressure history</div><div class="cc-muted">Systolic and diastolic · mmHg</div>', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["Time"], y=df["Systolic"], name="Systolic", mode="lines+markers", line=dict(color="#087f78", width=2.5)))
            fig.add_trace(go.Scatter(x=df["Time"], y=df["Diastolic"], name="Diastolic", mode="lines+markers", line=dict(color="#e5a04b", width=2.5)))
            fig.update_layout(height=280, margin=dict(l=0,r=0,t=16,b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans",size=10,color="#71817f"), legend=dict(orientation="h",y=1.12,x=0), xaxis=dict(showgrid=False), yaxis=dict(showgrid=True,gridcolor="#edf2f0",title=None))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="cc-card"><div class="cc-section">Oxygen saturation</div><div class="cc-muted">SpO₂ percentage over time</div>', unsafe_allow_html=True)
            st.plotly_chart(build_chart(df, "SpO₂", "#4d91c8", "SpO₂", "%"), use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="cc-section">Reading log</div><div class="cc-muted">Most recent records appear first</div>', unsafe_allow_html=True)
        display_df = df.sort_values("Time", ascending=False).copy()
        display_df["Time"] = display_df["Time"].dt.strftime("%d %b %Y, %I:%M %p")
        st.dataframe(display_df[["Time", "Systolic", "Diastolic", "SpO₂", "Heart rate", "Temperature"]], use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("↓  Download patient history (CSV)", csv, file_name=f"{selected_patient.lower().replace(' ', '_')}_health_history.csv", mime="text/csv")
    else:
        st.info("No history found for this patient yet. Add a simulated reading in Health Monitoring.")

# ---------------------------------- Settings ----------------------------------
elif page == "Settings":
    page_heading("MAKE THE WORKSPACE YOURS", "Settings & thresholds", "Configure demo alert limits and review how notifications are generated.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown('<div class="cc-card"><div class="cc-section">Health alert thresholds</div><div class="cc-muted">Change the prototype’s trigger values. These are demo settings, not personalised medical advice.</div><div style="height:10px"></div>', unsafe_allow_html=True)
        t = st.session_state.thresholds
        with st.form("threshold_form"):
            x1, x2 = st.columns(2)
            with x1:
                high_sys = st.number_input("High systolic BP", 100, 220, int(t["high_systolic"]))
                low_sys = st.number_input("Low systolic BP", 60, 120, int(t["low_systolic"]))
                low_spo = st.number_input("Low SpO₂ (%)", 70, 100, int(t["low_spo2"]))
            with x2:
                high_dia = st.number_input("High diastolic BP", 60, 140, int(t["high_diastolic"]))
                low_hr = st.number_input("Low heart rate", 30, 90, int(t["low_heart_rate"]))
                high_hr = st.number_input("High heart rate", 80, 200, int(t["high_heart_rate"]))
            high_temp = st.number_input("High temperature (°C)", 37.0, 42.0, float(t["high_temperature"]), step=.1, format="%.1f")
            save_thresholds = st.form_submit_button("Save threshold settings", type="primary", use_container_width=True)
        if save_thresholds:
            st.session_state.thresholds = {"high_systolic": high_sys, "high_diastolic": high_dia, "low_systolic": low_sys, "low_spo2": low_spo, "high_heart_rate": high_hr, "low_heart_rate": low_hr, "high_temperature": high_temp}
            st.success("Threshold settings saved for this session.")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="cc-card"><div class="cc-section">How Care Circle responds</div><div class="cc-muted">The prototype checks each saved reading against your configured limits.</div><div style="height:12px"></div>', unsafe_allow_html=True)
        rows = [
            ("Blood pressure", f"≥ {t['high_systolic']} systolic or ≥ {t['high_diastolic']} diastolic", "warning"),
            ("Low systolic", f"≤ {t['low_systolic']} mmHg", "warning"),
            ("Oxygen saturation", f"< {t['low_spo2']}% SpO₂", "critical"),
            ("Heart rate", f"< {t['low_heart_rate']} or > {t['high_heart_rate']} BPM", "warning"),
            ("Temperature", f"≥ {t['high_temperature']:.1f} °C", "warning"),
        ]
        for label, rule, kind in rows:
            pill = "bad" if kind == "critical" else "warn"
            st.markdown(f'<div class="cc-row" style="padding:12px 0;border-bottom:1px solid #edf2f0"><div><div style="font-size:12px;font-weight:700;color:#203735">{label}</div><div style="font-size:10px;color:#82918f">{rule}</div></div>{status_pill(kind.upper(), pill)}</div>', unsafe_allow_html=True)
        st.markdown("<hr><div class='cc-muted'>For a real product, threshold logic must be clinically reviewed, account for individual care plans, and avoid treating one unexpected reading as a diagnosis.</div></div>", unsafe_allow_html=True)

st.markdown('<div class="small-footer">CARE CIRCLE · CONNECTED CARE PLATFORM · PROTOTYPE ONLY · ALL HEALTH DATA IS SIMULATED</div>', unsafe_allow_html=True)
