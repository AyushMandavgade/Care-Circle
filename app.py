from __future__ import annotations

from datetime import datetime, date, timedelta
from html import escape
import random

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# -----------------------------------------------------------------------------
# CARE CIRCLE — FRONTEND-ONLY, SINGLE-PATIENT STREAMLIT PROTOTYPE
# No backend, database, API, or physical device connection is used in this file.
# The "Load demo sensor packet" button provides illustrative values for UI demo.
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Care Circle | Personal Health",
    page_icon="💚",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--ink:#183331;--muted:#71827f;--teal:#087f78;--teal2:#0b6a64;--mint:#e8f5f0;--bg:#f4f8f6;--line:#e3ece8;--red:#c94e58;--orange:#bd7a28;--green:#20835f;}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
.stApp{background:var(--bg);color:var(--ink);}
[data-testid="stHeader"]{background:rgba(244,248,246,.92);}
.block-container{max-width:1480px;padding-top:1.35rem;padding-bottom:2.5rem;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#103c39 0%,#0b302e 100%);border-right:0;}
[data-testid="stSidebar"] *{color:#eef7f3!important;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#b9d0ca!important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:8px 10px;border-radius:11px;font-size:13px;}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:rgba(255,255,255,.09);}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.15);}
.brand{display:flex;align-items:center;gap:11px;padding:6px 3px 20px;}
.brand-icon{width:43px;height:43px;border-radius:14px;background:#d9f4e9;color:#08756c;display:flex;align-items:center;justify-content:center;font-size:23px;font-weight:800;box-shadow:0 8px 22px rgba(0,0,0,.14);}
.brand-name{font:800 20px 'Manrope',sans-serif;letter-spacing:-.7px;color:#fff;}
.brand-sub{font-size:9px;letter-spacing:1.55px;text-transform:uppercase;color:#a9c9c0;margin-top:3px;}
.eyebrow{font-size:10px;letter-spacing:1.65px;text-transform:uppercase;font-weight:800;color:var(--teal);margin-bottom:7px;}
.page-title{font:800 clamp(25px,3vw,35px) 'Manrope',sans-serif;color:var(--ink);letter-spacing:-1.1px;line-height:1.12;}
.page-sub{font-size:13px;color:var(--muted);margin-top:7px;}
.hero{background:linear-gradient(112deg,#0c5a55 0%,#087f78 58%,#39a18b 100%);padding:26px 29px;border-radius:22px;color:#fff;position:relative;overflow:hidden;box-shadow:0 14px 34px rgba(7,95,85,.17);}
.hero:after{content:'+';position:absolute;right:7%;top:-70px;font-size:260px;line-height:1;color:rgba(255,255,255,.065);font-weight:300;}
.hero-kicker{font-size:10px;text-transform:uppercase;letter-spacing:1.8px;font-weight:800;color:#c6eee2;}
.hero-title{font:800 27px 'Manrope',sans-serif;letter-spacing:-.8px;margin:8px 0 6px;color:white;}
.hero-copy{font-size:13px;color:#e0f4ed;max-width:700px;line-height:1.6;}
.hero-chip{display:inline-flex;margin-top:15px;padding:7px 11px;border-radius:30px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.18);font-size:10px;color:#fff;}
.card{background:#fff;border:1px solid var(--line);border-radius:17px;padding:17px 18px;box-shadow:0 5px 19px rgba(21,59,51,.035);height:100%;}
.card-title{font:800 16px 'Manrope',sans-serif;color:var(--ink);letter-spacing:-.3px;}
.card-sub{font-size:11px;color:var(--muted);margin-top:4px;line-height:1.5;}
.metric-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:15px 16px;min-height:142px;box-shadow:0 5px 18px rgba(21,59,51,.035);}
.metric-icon{height:36px;width:36px;display:flex;align-items:center;justify-content:center;border-radius:12px;font-size:17px;margin-bottom:12px;}
.metric-label{font-size:11px;color:#758580;font-weight:700;}
.metric-value{font:800 26px 'Manrope',sans-serif;color:var(--ink);letter-spacing:-.9px;margin-top:5px;}
.metric-unit{font-size:10px;color:#8a9995;margin-top:1px;}
.pill{display:inline-block;padding:5px 9px;border-radius:30px;font-size:9px;font-weight:800;letter-spacing:.4px;white-space:nowrap;}
.good{background:#e7f5ed;color:#1a805b;}.warn{background:#fff2df;color:#a66a1f;}.bad{background:#fdebed;color:#b73f4c;}.info{background:#e9f3f5;color:#317b84;}
.alert{border:1px solid var(--line);border-left:4px solid #d69a45;border-radius:12px;background:#fff;padding:13px 14px;margin:9px 0;}
.alert.critical{border-left-color:#cc5059;}.alert.cleared{border-left-color:#29936d;}
.alert-head{display:flex;justify-content:space-between;align-items:center;gap:10px;}
.alert-name{font-size:12px;font-weight:800;color:var(--ink);}.alert-detail{font-size:10px;color:var(--muted);margin-top:5px;}
.info-tile{background:#f8fbf9;border:1px solid var(--line);border-radius:12px;padding:12px 13px;}
.info-label{font-size:9px;letter-spacing:1px;text-transform:uppercase;color:#81908c;font-weight:800;}
.info-value{font-size:13px;font-weight:700;color:var(--ink);margin-top:5px;overflow-wrap:anywhere;}
.device-row{display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid #edf2ef;gap:10px;}
.device-row:last-child{border-bottom:0;}.device-name{font-size:12px;color:var(--ink);font-weight:700;}.device-pin{font-size:10px;color:var(--muted);margin-top:3px;}
div[data-testid="stButton"]>button,div[data-testid="stDownloadButton"]>button{border-radius:11px;min-height:40px;font-weight:700;border:1px solid #dce8e3;transition:all .15s ease;}
div[data-testid="stButton"]>button[kind="primary"]{background:#087f78;border-color:#087f78;color:#fff;}
div[data-testid="stButton"]>button[kind="primary"]:hover{background:#066a64;border-color:#066a64;}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:12px 14px;border-radius:14px;}
[data-testid="stMetricLabel"]{color:#71827f;}[data-testid="stMetricValue"]{font-family:'Manrope',sans-serif;color:var(--ink);}
[data-testid="stForm"]{background:#fff;padding:17px;border:1px solid var(--line);border-radius:16px;}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden;}
hr{border-color:var(--line);}.footer{font-size:9px;color:#91a09b;text-align:center;padding:24px 0 0;letter-spacing:.35px;}
.small-note{font-size:10px;color:#8a9995;line-height:1.5;}
@media(max-width:700px){.block-container{padding-left:1rem;padding-right:1rem;}.hero{padding:22px;}.hero-title{font-size:23px;}}
"""
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

# ---------------------------- Session state ---------------------------------
DEFAULTS = {
    "patient": {
        "name": "Alex Morgan", "age": 68, "gender": "Not specified", "blood_group": "Not specified",
        "patient_id": "CC-PAT-001", "medical_notes": "Add relevant medical notes here.",
        "guardian_name": "Jamie Morgan", "guardian_phone": "+91 98765 43210", "guardian_email": "guardian@example.com",
        "caregiver_name": "Not assigned", "caregiver_phone": "Not added",
    },
    "thresholds": {
        "heart_rate_min": 50, "heart_rate_max": 120, "spo2_min": 92,
        "systolic_min": 90, "systolic_max": 150, "diastolic_min": 60, "diastolic_max": 95,
        "temperature_min": 35.5, "temperature_max": 38.0,
    },
    "reading": None,
    "history": [],
    "appointments": [],
    "care_tasks": [
        {"task": "Morning wellness check", "owner": "Primary caregiver", "due": "Today", "done": False},
        {"task": "Review medication schedule", "owner": "Guardian", "due": "Today", "done": False},
    ],
    "acknowledged": set(),
    "demo_loaded": False,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (dict, list, set)) else value

patient = st.session_state.patient
thresholds = st.session_state.thresholds

# ---------------------------- Helper functions ------------------------------
def heading(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="eyebrow">{escape(kicker)}</div><div class="page-title">{escape(title)}</div><div class="page-sub">{escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def pill(text: str, kind: str = "good") -> str:
    return f'<span class="pill {kind}">{escape(text)}</span>'


def info_tile(label: str, value: str) -> None:
    st.markdown(
        f'<div class="info-tile"><div class="info-label">{escape(label)}</div><div class="info-value">{escape(str(value or "Not added"))}</div></div>',
        unsafe_allow_html=True,
    )


def load_demo_packet() -> None:
    now = datetime.now()
    # Values are illustrative, not medically accurate or clinically actionable.
    reading = {
        "heart_rate": random.choice([76, 82, 88, 126, 72]),
        "spo2": random.choice([97, 96, 95, 89, 98]),
        "systolic": random.choice([124, 132, 145, 162, 118]),
        "diastolic": random.choice([78, 84, 91, 102, 76]),
        "temperature": random.choice([36.7, 36.9, 37.1, 38.4, 36.5]),
        "device_id": "WOKWI-ESP32-01",
        "recorded_at": now,
        "source": "Illustrative demo packet",
    }
    st.session_state.reading = reading
    st.session_state.demo_loaded = True
    st.session_state.history.append(reading.copy())
    st.session_state.history = st.session_state.history[-100:]


def get_alerts(reading: dict | None) -> list[dict]:
    if not reading:
        return []
    rules = [
        ("Heart rate", reading["heart_rate"], thresholds["heart_rate_min"], thresholds["heart_rate_max"], "BPM", "heart"),
        ("SpO₂", reading["spo2"], thresholds["spo2_min"], 100, "%", "low_only"),
        ("Systolic blood pressure", reading["systolic"], thresholds["systolic_min"], thresholds["systolic_max"], "mmHg", "range"),
        ("Diastolic blood pressure", reading["diastolic"], thresholds["diastolic_min"], thresholds["diastolic_max"], "mmHg", "range"),
        ("Body temperature", reading["temperature"], thresholds["temperature_min"], thresholds["temperature_max"], "°C", "range"),
    ]
    alerts = []
    for label, value, low, high, unit, _ in rules:
        issue = None
        if value < low:
            issue = f"{label} is below the configured demo limit ({value} {unit}; minimum {low} {unit})."
        elif value > high:
            issue = f"{label} is above the configured demo limit ({value} {unit}; maximum {high} {unit})."
        if issue:
            alerts.append({"name": label, "detail": issue, "value": value, "unit": unit, "severity": "Review"})
    return alerts


def metric_card(icon: str, label: str, value: str, unit: str, tint: str, state: str = "Awaiting data") -> None:
    st.markdown(
        f'<div class="metric-card"><div class="metric-icon" style="background:{tint}">{icon}</div><div class="metric-label">{escape(label)}</div><div class="metric-value">{escape(value)}</div><div class="metric-unit">{escape(unit)}</div><div style="margin-top:9px">{pill(state, "warn" if state == "Awaiting data" else "good")}</div></div>',
        unsafe_allow_html=True,
    )


def history_df() -> pd.DataFrame:
    items = st.session_state.history
    if not items:
        return pd.DataFrame()
    df = pd.DataFrame(items)
    df["recorded_at"] = pd.to_datetime(df["recorded_at"])
    return df.sort_values("recorded_at")


def chart_line(df: pd.DataFrame, y: str, label: str, color: str, unit: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["recorded_at"], y=df[y], mode="lines+markers", name=label,
        line=dict(color=color, width=2.8, shape="spline"), marker=dict(size=6),
        hovertemplate=f"%{{x|%d %b · %I:%M %p}}<br><b>%{{y}} {unit}</b><extra></extra>",
    ))
    fig.update_layout(
        height=250, margin=dict(l=4, r=8, t=12, b=5),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", size=10, color="#71827f"),
        xaxis=dict(showgrid=False, linecolor="#e7eeeb"),
        yaxis=dict(showgrid=True, gridcolor="#edf2f0", zeroline=False, title=None),
        showlegend=False,
    )
    return fig


def show_reading_cards() -> None:
    reading = st.session_state.reading
    values = [
        ("♥", "Blood pressure", f"{reading['systolic']}/{reading['diastolic']}" if reading else "—", "mmHg · systolic / diastolic", "#fff0ed"),
        ("◉", "Oxygen saturation", str(reading["spo2"]) if reading else "—", "% SpO₂", "#eaf4ff"),
        ("↗", "Heart rate", str(reading["heart_rate"]) if reading else "—", "Beats per minute", "#f2edff"),
        ("♨", "Body temperature", f"{reading['temperature']:.1f}" if reading else "—", "Degrees Celsius", "#fff3e7"),
    ]
    cols = st.columns(4)
    for col, item in zip(cols, values):
        with col:
            metric_card(*item, state="Demo reading" if reading else "Awaiting data")
    if reading:
        st.caption(f"Last demo packet: {reading['recorded_at'].strftime('%d %b %Y · %I:%M:%S %p')}  ·  Device: {reading['device_id']}")
    else:
        st.caption("No device packet is connected in this frontend-only preview. Values will appear here after a data source is connected.")


def show_alert_list() -> None:
    alerts = get_alerts(st.session_state.reading)
    if not alerts:
        if st.session_state.reading:
            st.success("No configured demo threshold is currently crossed.")
        else:
            st.info("Alerts will appear here when readings are available.")
        return
    for index, alert in enumerate(alerts):
        is_ack = alert["name"] in st.session_state.acknowledged
        state = "ACKNOWLEDGED" if is_ack else "REVIEW REQUIRED"
        kind = "good" if is_ack else "bad"
        st.markdown(
            f'<div class="alert critical"><div class="alert-head"><div class="alert-name">{escape(alert["name"])}</div>{pill(state, kind)}</div><div class="alert-detail">{escape(alert["detail"])}</div></div>',
            unsafe_allow_html=True,
        )
        if not is_ack:
            if st.button(f"Acknowledge {alert['name']}", key=f"ack_{index}"):
                st.session_state.acknowledged.add(alert["name"])
                st.rerun()


def section_card_start(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="card"><div class="card-title">{escape(title)}</div><div class="card-sub">{escape(subtitle)}</div><div style="height:10px"></div>', unsafe_allow_html=True)


def section_card_end() -> None:
    st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------- Sidebar -----------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-icon">✚</div><div><div class="brand-name">Care Circle</div><div class="brand-sub">Personal connected care</div></div></div>', unsafe_allow_html=True)
    st.markdown("<div style='font-size:9px;letter-spacing:1.6px;color:#8fb8af;font-weight:800;margin:8px 0'>MY CARE SPACE</div>", unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        ["Overview", "Health Monitoring", "Alerts & Notifications", "Care Team", "Appointments", "Health History", "My Profile", "Settings"],
        label_visibility="collapsed",
        format_func=lambda x: {
            "Overview": "⌂   Overview",
            "Health Monitoring": "♡   Health monitoring",
            "Alerts & Notifications": "◉   Alerts & notifications",
            "Care Team": "♧   Care team",
            "Appointments": "▦   Appointments",
            "Health History": "⌁   Health history",
            "My Profile": "◎   My profile",
            "Settings": "⚙   Settings",
        }[x],
    )
    st.divider()
    st.markdown(f"<div style='font-size:9px;color:#a9cbc3;letter-spacing:1.1px'>PATIENT</div><div style='font-size:15px;font-weight:800;color:#fff;margin-top:5px'>{escape(patient['name'])}</div><div style='font-size:10px;color:#9fc2b9;margin-top:3px'>{escape(patient['patient_id'])}</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    if st.session_state.reading:
        st.success("Demo packet loaded", icon="🟢")
    else:
        st.info("Waiting for device data", icon="📡")
    st.markdown("<div style='background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.13);border-radius:13px;padding:12px;margin-top:8px'><div style='font-size:9px;color:#b9d0cb'>FRONTEND PREVIEW</div><div style='font-size:11px;font-weight:800;color:#fff;margin-top:4px'>● Simulated values only</div><div style='font-size:9px;color:#9fc2b9;margin-top:5px'>ESP32 DevKit V1 · Wokwi target</div></div>", unsafe_allow_html=True)
    st.markdown("<div style='height:18px'></div><div style='font-size:9px;color:#82aaa1'>SINGLE-PATIENT EXPERIENCE</div>", unsafe_allow_html=True)

# -------------------------------- Overview -----------------------------------
if page == "Overview":
    heading("YOUR CARE, CONNECTED", f"Hello, {patient['name']} 👋", "Your personal health space — one patient, one connected device, one care circle.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    st.markdown(
        f'<div class="hero"><div class="hero-kicker">Your Care Circle overview</div><div class="hero-title">Your health updates, all in one place.</div><div class="hero-copy">This patient-level dashboard is designed to display readings from your Wokwi ESP32 simulation, track configured thresholds and surface alerts for your guardian.</div><div class="hero-chip">● Patient monitoring preview &nbsp; | &nbsp; {datetime.now().strftime("%A, %d %B %Y")}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:17px'></div>", unsafe_allow_html=True)
    show_reading_cards()
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        section_card_start("Recent health trend", "Illustrative readings from this browser session. A connected data source will populate the live history.")
        df = history_df()
        if not df.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["recorded_at"], y=df["systolic"], name="Systolic", mode="lines+markers", line=dict(color="#087f78", width=2.5)))
            fig.add_trace(go.Scatter(x=df["recorded_at"], y=df["diastolic"], name="Diastolic", mode="lines+markers", line=dict(color="#e5a04b", width=2.5)))
            fig.update_layout(height=245, margin=dict(l=0, r=0, t=14, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans", size=10, color="#71827f"), legend=dict(orientation="h", y=1.12, x=0), xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#edf2f0", title=None))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Your trend chart will appear here when readings are available.")
        section_card_end()
    with right:
        section_card_start("Guardian contact", "This is the person who should receive health alerts once notification delivery is connected.")
        info_tile("Guardian", patient["guardian_name"])
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        info_tile("Phone", patient["guardian_phone"])
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        info_tile("Email", patient["guardian_email"])
        section_card_end()
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        section_card_start("Current alert status")
        show_alert_list()
        section_card_end()

# ---------------------------- Health monitoring ------------------------------
elif page == "Health Monitoring":
    heading("SMART HEALTH MONITORING", "Patient health monitor", "Read-only sensor display for one patient. No manual measurement sliders are used.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.info("All values shown in this standalone frontend are illustrative demo data. Live ESP32 readings require a connected data service; this file does not receive device packets.", icon="ℹ️")
    if st.button("↻  Load sample sensor packet", type="primary"):
        load_demo_packet()
        st.rerun()
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    show_reading_cards()
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.15, .85], gap="large")
    with left:
        section_card_start("Wokwi sensor mapping", "These Wokwi controls represent the measurements displayed above.")
        mapping = pd.DataFrame([
            ["Potentiometer 1", "GPIO 34", "Heart rate", "BPM"],
            ["Potentiometer 2", "GPIO 35", "SpO₂", "%"],
            ["Potentiometer 3", "GPIO 32", "Systolic blood pressure", "mmHg"],
            ["Potentiometer 4", "GPIO 33", "Diastolic blood pressure", "mmHg"],
            ["DS18B20", "GPIO 4", "Body temperature", "°C"],
        ], columns=["Wokwi component", "ESP32 pin", "Patient measurement", "Unit"])
        st.dataframe(mapping, use_container_width=True, hide_index=True)
        section_card_end()
    with right:
        section_card_start("Device connection", "Connection indicator reserved for the ESP32 data stream.")
        if st.session_state.reading:
            st.success("Demo packet is loaded in this browser session.")
            st.caption("This does not mean Wokwi or a physical ESP32 is connected.")
        else:
            st.warning("Waiting for ESP32 data source.")
            st.caption("The device status will become live after an API or compatible data bridge is added.")
        st.markdown("**Planned data path**")
        st.code("Wokwi ESP32\n   ↓ HTTP packet\nData service\n   ↓\nCare Circle UI", language="text")
        section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Current threshold check", "The frontend checks the currently displayed demo packet against the limits configured in Settings.")
    show_alert_list()
    section_card_end()

# --------------------------- Alerts & notifications -------------------------
elif page == "Alerts & Notifications":
    heading("GUARDIAN NOTIFICATIONS", "Alerts & notifications", "A patient-level view of readings that cross the configured demonstration limits.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.warning("These are on-screen prototype alerts only. This frontend does not send SMS, push notifications, or messages to a guardian's phone.", icon="⚠️")
    section_card_start("Current alerts", "Alert state is calculated from the latest demo reading and your configured threshold values.")
    show_alert_list()
    section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Alert delivery preview", "Guardian details are shown here for the future notification integration.")
    c1, c2 = st.columns(2)
    with c1:
        info_tile("Guardian name", patient["guardian_name"])
    with c2:
        info_tile("Delivery destination", patient["guardian_phone"] or patient["guardian_email"])
    st.caption("Future connection: trigger a guardian notification whenever an incoming ESP32 reading crosses a threshold.")
    section_card_end()

# -------------------------------- Care Team ----------------------------------
elif page == "Care Team":
    heading("YOUR SUPPORT NETWORK", "Care team", "The people connected to this patient's care — not a multi-patient directory.")
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        section_card_start("Guardian", "Primary person to be informed when a health alert is raised.")
        st.markdown("<div style='font-size:31px'>🧑‍🤝‍🧑</div>", unsafe_allow_html=True)
        st.markdown(f"**{escape(patient['guardian_name'])}**")
        st.caption(patient["guardian_phone"])
        st.caption(patient["guardian_email"])
        st.markdown(pill("GUARDIAN", "info"), unsafe_allow_html=True)
        section_card_end()
    with c2:
        section_card_start("Primary caregiver", "The caregiver assigned to assist this patient.")
        st.markdown("<div style='font-size:31px'>🩺</div>", unsafe_allow_html=True)
        st.markdown(f"**{escape(patient['caregiver_name'])}**")
        st.caption(patient["caregiver_phone"])
        st.markdown(pill("PRIMARY CAREGIVER", "good"), unsafe_allow_html=True)
        section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Care tasks", "Simple task list for this patient's care circle. Tasks are stored only in this browser session.")
    for idx, task in enumerate(st.session_state.care_tasks):
        cols = st.columns([.12, .55, .22, .11])
        with cols[0]:
            done = st.checkbox(" ", value=task["done"], key=f"task_done_{idx}", label_visibility="collapsed")
            st.session_state.care_tasks[idx]["done"] = done
        with cols[1]:
            st.markdown(f"**{escape(task['task'])}**  \n<span class='small-note'>{escape(task['owner'])} · {escape(task['due'])}</span>", unsafe_allow_html=True)
        with cols[2]:
            st.markdown(pill("COMPLETED" if done else "PENDING", "good" if done else "warn"), unsafe_allow_html=True)
        with cols[3]:
            if st.button("✕", key=f"delete_task_{idx}"):
                st.session_state.care_tasks.pop(idx)
                st.rerun()
    with st.form("new_task_form", clear_on_submit=True):
        a, b, c = st.columns([.52, .25, .23])
        with a:
            new_task = st.text_input("Add a care task", placeholder="e.g. Check evening medication")
        with b:
            owner = st.selectbox("Assigned to", ["Guardian", "Primary caregiver", "Patient"])
        with c:
            due = st.selectbox("Due", ["Today", "Tomorrow", "This week"])
        submitted = st.form_submit_button("Add task", type="primary")
        if submitted and new_task.strip():
            st.session_state.care_tasks.append({"task": new_task.strip(), "owner": owner, "due": due, "done": False})
            st.rerun()
    section_card_end()

# ------------------------------- Appointments --------------------------------
elif page == "Appointments":
    heading("PERSONAL CARE PLANNER", "Appointments", "Appointments and follow-ups for this patient only.")
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Book an appointment", "Add a visit or follow-up to this prototype schedule.")
    with st.form("appointment_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            provider = st.text_input("Doctor / provider", placeholder="Enter provider name")
            appt_date = st.date_input("Date", value=date.today() + timedelta(days=1), min_value=date.today())
        with c2:
            purpose = st.selectbox("Appointment type", ["Routine check-up", "Cardiology", "General consultation", "Follow-up", "Other"])
            appt_time = st.time_input("Time")
        notes = st.text_area("Notes", placeholder="Optional appointment details", height=80)
        book = st.form_submit_button("Add appointment", type="primary", use_container_width=True)
        if book:
            st.session_state.appointments.append({"provider": provider.strip() or "Provider not specified", "date": appt_date, "time": appt_time.strftime("%I:%M %p"), "purpose": purpose, "notes": notes.strip()})
            st.success("Appointment added to this session.")
            st.rerun()
    section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Upcoming appointments", "This schedule is local to the current browser session.")
    if not st.session_state.appointments:
        st.info("No appointments added yet.")
    else:
        for i, appt in enumerate(sorted(st.session_state.appointments, key=lambda x: (x["date"], x["time"]))):
            cols = st.columns([.16, .63, .13, .08])
            with cols[0]:
                st.markdown(f"<div class='info-tile'><div class='info-label'>{appt['date'].strftime('%b')}</div><div class='info-value' style='font-size:23px'>{appt['date'].day}</div></div>", unsafe_allow_html=True)
            with cols[1]:
                st.markdown(f"**{escape(appt['purpose'])}** · {escape(appt['provider'])}  \n<span class='small-note'>{escape(appt['time'])} · {escape(appt['notes'])}</span>", unsafe_allow_html=True)
            with cols[2]:
                st.markdown(pill("SCHEDULED", "info"), unsafe_allow_html=True)
            with cols[3]:
                if st.button("✕", key=f"delete_appt_{i}"):
                    st.session_state.appointments.pop(i)
                    st.rerun()
    section_card_end()

# ------------------------------ Health history -------------------------------
elif page == "Health History":
    heading("YOUR HEALTH RECORD", "Health history", "Review the readings loaded during this demo session.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    df = history_df()
    if df.empty:
        st.info("No readings have been added to the preview yet. Open Health Monitoring and load a sample sensor packet.")
    else:
        a, b, c, d = st.columns(4)
        a.metric("Recorded packets", len(df))
        b.metric("Latest heart rate", f"{df.iloc[-1]['heart_rate']} BPM")
        c.metric("Latest SpO₂", f"{df.iloc[-1]['spo2']}%")
        d.metric("Latest temperature", f"{df.iloc[-1]['temperature']:.1f} °C")
        x1, x2 = st.columns(2, gap="large")
        with x1:
            section_card_start("Oxygen saturation", "SpO₂ over the preview session.")
            st.plotly_chart(chart_line(df, "spo2", "SpO₂", "#4d91c8", "%"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        with x2:
            section_card_start("Heart rate", "Beats per minute over the preview session.")
            st.plotly_chart(chart_line(df, "heart_rate", "Heart rate", "#8c76c7", "BPM"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        x3, x4 = st.columns(2, gap="large")
        with x3:
            section_card_start("Systolic blood pressure", "Systolic pressure in mmHg.")
            st.plotly_chart(chart_line(df, "systolic", "Systolic", "#087f78", "mmHg"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        with x4:
            section_card_start("Body temperature", "Degrees Celsius.")
            st.plotly_chart(chart_line(df, "temperature", "Temperature", "#e99b43", "°C"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        display = df.sort_values("recorded_at", ascending=False).copy()
        display["recorded_at"] = display["recorded_at"].dt.strftime("%d %b %Y · %I:%M:%S %p")
        st.dataframe(display[["recorded_at", "device_id", "heart_rate", "spo2", "systolic", "diastolic", "temperature", "source"]], use_container_width=True, hide_index=True)
        st.download_button("↓  Export preview history (CSV)", df.to_csv(index=False).encode("utf-8"), file_name="care_circle_demo_health_history.csv", mime="text/csv")

# -------------------------------- My Profile ----------------------------------
elif page == "My Profile":
    heading("PATIENT INFORMATION", "My profile", "A single patient's profile, guardian contact and assigned caregiver.")
    st.markdown("<div style='height:13px'></div>", unsafe_allow_html=True)
    section_card_start("Patient and guardian details", f"Patient record · {patient['patient_id']}")
    with st.form("profile_form"):
        st.markdown("**Patient details**")
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Patient name", value=patient["name"])
            age = st.number_input("Age", min_value=0, max_value=120, value=int(patient["age"]))
            gender = st.selectbox("Gender", ["Not specified", "Female", "Male", "Other"], index=["Not specified", "Female", "Male", "Other"].index(patient["gender"]))
        with c2:
            blood_options = ["Not specified", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
            blood = st.selectbox("Blood group", blood_options, index=blood_options.index(patient["blood_group"]))
            notes = st.text_area("Medical notes (prototype only)", value=patient["medical_notes"], height=95)
        st.markdown("**Guardian contact**")
        g1, g2 = st.columns(2)
        with g1:
            guardian_name = st.text_input("Guardian name", value=patient["guardian_name"])
            guardian_phone = st.text_input("Guardian phone", value=patient["guardian_phone"])
        with g2:
            guardian_email = st.text_input("Guardian email", value=patient["guardian_email"])
        st.markdown("**Primary caregiver**")
        k1, k2 = st.columns(2)
        with k1:
            caregiver_name = st.text_input("Caregiver name", value=patient["caregiver_name"])
        with k2:
            caregiver_phone = st.text_input("Caregiver phone", value=patient["caregiver_phone"])
        saved = st.form_submit_button("Save profile changes", type="primary", use_container_width=True)
        if saved:
            patient.update({"name": name.strip() or "Patient", "age": int(age), "gender": gender, "blood_group": blood,
                            "medical_notes": notes, "guardian_name": guardian_name.strip(), "guardian_phone": guardian_phone.strip(),
                            "guardian_email": guardian_email.strip(), "caregiver_name": caregiver_name.strip(), "caregiver_phone": caregiver_phone.strip()})
            st.success("Profile updated for this session.")
            st.rerun()
    section_card_end()
    st.caption("Profile edits are held in Streamlit session state only. They are not saved to a database in this frontend-only version.")

# ---------------------------------- Settings ---------------------------------
elif page == "Settings":
    heading("PERSONAL MONITORING SETTINGS", "Alert thresholds", "Set demonstration limits for the on-screen threshold preview.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.warning("These values are prototype settings, not medical advice or clinically validated alert thresholds. A real care product requires clinician-approved patient-specific limits.", icon="⚠️")
    left, right = st.columns([1.1, .9], gap="large")
    with left:
        section_card_start("Measurement limits", "An on-screen alert is shown when a displayed demo reading falls outside these ranges.")
        with st.form("threshold_form"):
            a, b = st.columns(2)
            with a:
                hr_min = st.number_input("Heart rate minimum (BPM)", 25, 120, int(thresholds["heart_rate_min"]))
                spo_min = st.number_input("SpO₂ minimum (%)", 50, 100, int(thresholds["spo2_min"]))
                sys_min = st.number_input("Systolic minimum (mmHg)", 50, 150, int(thresholds["systolic_min"]))
                dia_min = st.number_input("Diastolic minimum (mmHg)", 30, 100, int(thresholds["diastolic_min"]))
                temp_min = st.number_input("Temperature minimum (°C)", 30.0, 38.0, float(thresholds["temperature_min"]), step=.1, format="%.1f")
            with b:
                hr_max = st.number_input("Heart rate maximum (BPM)", 60, 240, int(thresholds["heart_rate_max"]))
                st.markdown("<div style='height:49px'></div>", unsafe_allow_html=True)
                sys_max = st.number_input("Systolic maximum (mmHg)", 90, 260, int(thresholds["systolic_max"]))
                dia_max = st.number_input("Diastolic maximum (mmHg)", 50, 180, int(thresholds["diastolic_max"]))
                temp_max = st.number_input("Temperature maximum (°C)", 35.0, 45.0, float(thresholds["temperature_max"]), step=.1, format="%.1f")
            save_limits = st.form_submit_button("Save threshold settings", type="primary", use_container_width=True)
            if save_limits:
                if hr_min >= hr_max or sys_min >= sys_max or dia_min >= dia_max or temp_min >= temp_max:
                    st.error("Each minimum must be lower than its maximum.")
                else:
                    thresholds.update({"heart_rate_min": hr_min, "heart_rate_max": hr_max, "spo2_min": spo_min,
                                       "systolic_min": sys_min, "systolic_max": sys_max, "diastolic_min": dia_min,
                                       "diastolic_max": dia_max, "temperature_min": temp_min, "temperature_max": temp_max})
                    st.success("Thresholds updated for this session.")
                    st.rerun()
        section_card_end()
    with right:
        section_card_start("Active demo rules", "Current configured limits.")
        rules = [
            ("Heart rate", f"{thresholds['heart_rate_min']}–{thresholds['heart_rate_max']} BPM"),
            ("SpO₂", f"Minimum {thresholds['spo2_min']}%"),
            ("Systolic BP", f"{thresholds['systolic_min']}–{thresholds['systolic_max']} mmHg"),
            ("Diastolic BP", f"{thresholds['diastolic_min']}–{thresholds['diastolic_max']} mmHg"),
            ("Temperature", f"{thresholds['temperature_min']:.1f}–{thresholds['temperature_max']:.1f} °C"),
        ]
        for label, value in rules:
            st.markdown(f"<div class='device-row'><div class='device-name'>{escape(label)}</div><div class='device-pin'>{escape(value)}</div></div>", unsafe_allow_html=True)
        section_card_end()

st.markdown('<div class="footer">CARE CIRCLE · SINGLE-PATIENT HEALTH MONITORING · FRONTEND-ONLY PREVIEW · SIMULATED DATA ONLY</div>', unsafe_allow_html=True)
