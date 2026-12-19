from __future__ import annotations

"""Care Circle Streamlit frontend for the supplied FastAPI backend.

Run the FastAPI backend first, then start this file with:
    streamlit run app.py

Set CARE_CIRCLE_API_URL or enter the API URL in the sidebar. The default is
http://127.0.0.1:8000. This frontend does not create a second database; all
persistent changes are sent to the FastAPI endpoints in backend/main.py.
"""

from datetime import date, datetime, time, timedelta
from html import escape
import os
import random
from typing import Any
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

try:
    from streamlit_autorefresh import st_autorefresh
    AUTO_REFRESH_AVAILABLE = True
except ImportError:  # The app still works; refresh manually if package is absent.
    st_autorefresh = None
    AUTO_REFRESH_AVAILABLE = False


# -----------------------------------------------------------------------------
# Page setup and theme
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Care Circle | Connected Care",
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


# -----------------------------------------------------------------------------
# Defaults and API helpers
# -----------------------------------------------------------------------------
def configured_api_url() -> str:
    value = os.getenv("CARE_CIRCLE_API_URL", "").strip()
    if value:
        return value.rstrip("/")
    try:
        value = str(st.secrets.get("CARE_CIRCLE_API_URL", "")).strip()
        if value:
            return value.rstrip("/")
    except Exception:
        pass
    return "http://127.0.0.1:8000"


class APIError(RuntimeError):
    pass


def api_request(method: str, path: str, *, json: dict | None = None,
                params: dict | None = None, timeout: int = 12) -> Any:
    base_url = st.session_state.get("api_url", "http://127.0.0.1:8000").rstrip("/")
    url = f"{base_url}{path}"
    try:
        response = requests.request(
            method=method.upper(), url=url, json=json, params=params,
            timeout=timeout, headers={"Accept": "application/json"},
        )
    except requests.RequestException as exc:
        raise APIError(f"Could not reach the backend at {base_url}. {exc}") from exc

    try:
        payload = response.json()
    except ValueError:
        payload = response.text

    if not response.ok:
        if isinstance(payload, dict):
            detail = payload.get("detail", payload)
        else:
            detail = payload
        raise APIError(f"Backend returned HTTP {response.status_code}: {detail}")
    return payload


def load_backend_data() -> tuple[bool, str | None]:
    """Fetch backend status and its bootstrap payload; retain last good data on error."""
    try:
        health = api_request("GET", "/health")
        data = api_request("GET", "/bootstrap")
        if not isinstance(data, dict):
            raise APIError("The /bootstrap endpoint did not return a JSON object.")
        st.session_state.backend_data = data
        st.session_state.backend_health = health
        st.session_state.backend_error = None
        st.session_state.backend_last_refresh = datetime.now()
        return True, None
    except APIError as exc:
        st.session_state.backend_error = str(exc)
        return False, str(exc)


def heading(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="eyebrow">{escape(kicker)}</div><div class="page-title">{escape(title)}</div><div class="page-sub">{escape(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def pill(text: str, kind: str = "good") -> str:
    return f'<span class="pill {kind}">{escape(str(text))}</span>'


def info_tile(label: str, value: str | int | float | None) -> None:
    display = str(value) if value not in (None, "") else "Not added"
    st.markdown(
        f'<div class="info-tile"><div class="info-label">{escape(label)}</div><div class="info-value">{escape(display)}</div></div>',
        unsafe_allow_html=True,
    )


def section_card_start(title: str, subtitle: str = "") -> None:
    st.markdown(
        f'<div class="card"><div class="card-title">{escape(title)}</div><div class="card-sub">{escape(subtitle)}</div><div style="height:10px"></div>',
        unsafe_allow_html=True,
    )


def section_card_end() -> None:
    st.markdown("</div>", unsafe_allow_html=True)


def parse_datetime(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        result = pd.to_datetime(value, utc=True).to_pydatetime()
        return result.astimezone().replace(tzinfo=None)
    except Exception:
        try:
            return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
        except Exception:
            return None


def readings_for_patient(data: dict, patient_name: str) -> pd.DataFrame:
    items = [x for x in data.get("readings", []) if x.get("patient") == patient_name]
    if not items:
        return pd.DataFrame()
    frame = pd.DataFrame(items)
    frame["recorded_at"] = pd.to_datetime(frame["recorded_at"], errors="coerce", utc=True)
    frame = frame.dropna(subset=["recorded_at"]).sort_values("recorded_at")
    return frame


def latest_reading(data: dict, patient_name: str) -> dict | None:
    frame = readings_for_patient(data, patient_name)
    if frame.empty:
        return None
    row = frame.iloc[-1].to_dict()
    row["recorded_at"] = row["recorded_at"].to_pydatetime()
    return row


def metric_card(icon: str, label: str, value: str, unit: str,
                tint: str, state: str = "Awaiting data") -> None:
    state_kind = "good" if state in {"Live backend data", "Recent reading"} else "warn"
    st.markdown(
        f'<div class="metric-card"><div class="metric-icon" style="background:{tint}">{icon}</div>'
        f'<div class="metric-label">{escape(label)}</div><div class="metric-value">{escape(value)}</div>'
        f'<div class="metric-unit">{escape(unit)}</div><div style="margin-top:9px">{pill(state, state_kind)}</div></div>',
        unsafe_allow_html=True,
    )


def show_reading_cards(reading: dict | None) -> None:
    values = [
        ("♥", "Blood pressure", f"{reading['systolic']}/{reading['diastolic']}" if reading else "—", "mmHg · systolic / diastolic", "#fff0ed"),
        ("◉", "Oxygen saturation", str(reading["spo2"]) if reading else "—", "% SpO₂", "#eaf4ff"),
        ("↗", "Heart rate", str(reading["heart_rate"]) if reading else "—", "Beats per minute", "#f2edff"),
        ("♨", "Body temperature", f"{float(reading['temperature']):.1f}" if reading else "—", "Degrees Celsius", "#fff3e7"),
    ]
    cols = st.columns(4)
    for col, item in zip(cols, values):
        with col:
            metric_card(*item, state="Live backend data" if reading else "Awaiting data")
    if reading:
        recorded = reading.get("recorded_at")
        if isinstance(recorded, datetime):
            recorded_text = recorded.strftime("%d %b %Y · %I:%M:%S %p")
        else:
            recorded_text = str(recorded or "Unknown time")
        st.caption(f"Latest backend reading: {recorded_text} · Source: {reading.get('source', 'Not specified')}")
    else:
        st.caption("No readings for this patient have reached the backend yet.")


def chart_line(df: pd.DataFrame, y: str, label: str, unit: str,
               color: str | None = None, height: int = 250) -> go.Figure:
    fig = go.Figure()
    line_args: dict[str, Any] = {"width": 2.8, "shape": "spline"}
    if color:
        line_args["color"] = color
    fig.add_trace(go.Scatter(
        x=df["recorded_at"], y=df[y], mode="lines+markers", name=label,
        line=line_args, marker={"size": 6},
        hovertemplate=f"%{{x|%d %b · %I:%M %p}}<br><b>%{{y}} {unit}</b><extra></extra>",
    ))
    fig.update_layout(
        height=height, margin={"l": 4, "r": 8, "t": 12, "b": 5},
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "DM Sans", "size": 10, "color": "#71827f"},
        xaxis={"showgrid": False, "linecolor": "#e7eeeb"},
        yaxis={"showgrid": True, "gridcolor": "#edf2f0", "zeroline": False, "title": None},
        showlegend=False,
    )
    return fig


def patient_profile(data: dict, selected_patient: str) -> dict:
    for profile in data.get("profiles", []):
        if profile.get("name") == selected_patient:
            return profile
    return {
        "name": selected_patient, "age": 0, "guardian_name": "", "guardian_phone": "",
        "guardian_email": "", "caregiver_name": "", "device_id": "",
    }


def patient_records(data: dict, key: str, selected_patient: str) -> list[dict]:
    return [row for row in data.get(key, []) if row.get("patient") == selected_patient]


def show_backend_error() -> None:
    err = st.session_state.get("backend_error")
    if err:
        st.error(f"Backend connection problem: {err}")
        if st.session_state.get("backend_data"):
            st.warning("Showing the last successfully loaded data. It may be out of date.")
        else:
            st.info("Start the FastAPI backend and check the API URL in the sidebar.")


def post_action(method: str, path: str, *, json: dict | None = None) -> bool:
    try:
        api_request(method, path, json=json)
        ok, error = load_backend_data()
        if not ok:
            st.warning(f"The change was sent, but the refresh failed: {error}")
        else:
            st.success("Saved successfully to the backend database.")
        return True
    except APIError as exc:
        st.error(str(exc))
        return False


# -----------------------------------------------------------------------------
# Initialize session state and sidebar connection settings
# -----------------------------------------------------------------------------
if "api_url" not in st.session_state:
    st.session_state.api_url = configured_api_url()
if "backend_data" not in st.session_state:
    st.session_state.backend_data = {}
if "backend_health" not in st.session_state:
    st.session_state.backend_health = None
if "backend_error" not in st.session_state:
    st.session_state.backend_error = None
if "ai_summary" not in st.session_state:
    st.session_state.ai_summary = ""
if "ai_research_result" not in st.session_state:
    st.session_state.ai_research_result = ""

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-icon">✚</div><div><div class="brand-name">Care Circle</div><div class="brand-sub">Personal connected care</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='font-size:9px;letter-spacing:1.6px;color:#8fb8af;font-weight:800;margin:8px 0'>BACKEND CONNECTION</div>", unsafe_allow_html=True)
    api_url_input = st.text_input("FastAPI base URL", value=st.session_state.api_url, help="Example: http://127.0.0.1:8000 or your active ngrok HTTPS URL.")
    api_url_input = api_url_input.strip().rstrip("/")
    if api_url_input and api_url_input != st.session_state.api_url:
        st.session_state.api_url = api_url_input
    auto_refresh = st.checkbox("Auto-refresh every 10 seconds", value=False)
    if auto_refresh and AUTO_REFRESH_AVAILABLE:
        st_autorefresh(interval=10_000, key="care_circle_auto_refresh")
    elif auto_refresh and not AUTO_REFRESH_AVAILABLE:
        st.caption("Install streamlit-autorefresh to enable automatic refresh.")
    refresh_clicked = st.button("↻  Refresh backend data", use_container_width=True)

# Load fresh data on each Streamlit rerun. Auto-refresh is optional.
connected, connection_error = load_backend_data()
if refresh_clicked:
    connected, connection_error = load_backend_data()

backend_data = st.session_state.backend_data or {}
patients = backend_data.get("patients", []) if isinstance(backend_data, dict) else []
if not isinstance(patients, list):
    patients = []

with st.sidebar:
    st.divider()
    st.markdown("<div style='font-size:9px;letter-spacing:1.6px;color:#8fb8af;font-weight:800;margin:8px 0'>MY CARE SPACE</div>", unsafe_allow_html=True)
    pages = [
        "Overview", "Health Monitoring", "Alerts & Notifications", "Care Team",
        "Appointments", "Health History", "My Profile", "Settings", "Care Assistant",
    ]
    page = st.radio(
        "Navigation", pages, label_visibility="collapsed",
        format_func=lambda value: {
            "Overview": "⌂   Overview",
            "Health Monitoring": "♡   Health monitoring",
            "Alerts & Notifications": "◉   Alerts & notifications",
            "Care Team": "♧   Care team",
            "Appointments": "▦   Appointments",
            "Health History": "⌁   Health history",
            "My Profile": "◎   My profile",
            "Settings": "⚙   Settings",
            "Care Assistant": "✦   Care assistant",
        }[value],
    )
    if patients:
        current_selection = st.session_state.get("selected_patient", patients[0])
        if current_selection not in patients:
            current_selection = patients[0]
        selected_patient = st.selectbox("Patient", patients, index=patients.index(current_selection))
        st.session_state.selected_patient = selected_patient
    else:
        selected_patient = ""
        st.session_state.selected_patient = ""
    st.divider()
    if connected:
        st.success("Backend connected", icon="🟢")
    else:
        st.error("Backend unavailable", icon="🔴")
    if selected_patient:
        profile_for_sidebar = patient_profile(backend_data, selected_patient)
        st.markdown(
            f"<div style='font-size:9px;color:#a9cbc3;letter-spacing:1.1px'>PATIENT</div>"
            f"<div style='font-size:15px;font-weight:800;color:#fff;margin-top:5px'>{escape(selected_patient)}</div>"
            f"<div style='font-size:10px;color:#9fc2b9;margin-top:3px'>Device: {escape(profile_for_sidebar.get('device_id') or 'Not assigned')}</div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        "<div style='background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.13);border-radius:13px;padding:12px;margin-top:14px'>"
        "<div style='font-size:9px;color:#b9d0cb'>CONNECTED MODE</div>"
        "<div style='font-size:11px;font-weight:800;color:#fff;margin-top:4px'>● FastAPI + backend database</div>"
        "<div style='font-size:9px;color:#9fc2b9;margin-top:5px'>Readings and changes are loaded from the API.</div></div>",
        unsafe_allow_html=True,
    )

if not connected and not backend_data:
    heading("BACKEND CONNECTION REQUIRED", "Care Circle", "Connect this frontend to the FastAPI backend from your backend ZIP.")
    show_backend_error()
    st.markdown("**Start the backend first**, then enter its base URL in the sidebar. For a local setup, the default is `http://127.0.0.1:8000`.")
    st.markdown("API health check: `GET /health` · API documentation: `/docs`.")
    st.stop()

if not selected_patient:
    heading("PATIENT SETUP", "No patients found", "The backend did not return any patient names from `/bootstrap`.")
    show_backend_error()
    st.stop()

profile = patient_profile(backend_data, selected_patient)
thresholds = backend_data.get("thresholds", {})
reading = latest_reading(backend_data, selected_patient)
history = readings_for_patient(backend_data, selected_patient)
patient_alerts = patient_records(backend_data, "alerts", selected_patient)
patient_tasks = patient_records(backend_data, "tasks", selected_patient)
patient_appointments = patient_records(backend_data, "appointments", selected_patient)


# -----------------------------------------------------------------------------
# Overview
# -----------------------------------------------------------------------------
if page == "Overview":
    heading("YOUR CARE, CONNECTED", f"Hello, {selected_patient} 👋", "Your health space — readings, alerts and care coordination from the connected backend.")
    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)
    latest_time = reading.get("recorded_at") if reading else None
    time_label = latest_time.strftime("%A, %d %B %Y") if isinstance(latest_time, datetime) else datetime.now().strftime("%A, %d %B %Y")
    st.markdown(
        f'<div class="hero"><div class="hero-kicker">Your Care Circle overview</div>'
        f'<div class="hero-title">Your health updates, all in one place.</div>'
        f'<div class="hero-copy">This dashboard reads patient information, sensor readings, alerts, care tasks and appointments from your FastAPI backend.</div>'
        f'<div class="hero-chip">● Backend-connected dashboard &nbsp; | &nbsp; {escape(time_label)}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:17px'></div>", unsafe_allow_html=True)
    show_reading_cards(reading)
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        section_card_start("Recent blood pressure trend", "Stored backend readings for the selected patient.")
        if not history.empty:
            bp_fig = go.Figure()
            bp_fig.add_trace(go.Scatter(x=history["recorded_at"], y=history["systolic"], name="Systolic", mode="lines+markers", line={"color": "#087f78", "width": 2.5}))
            bp_fig.add_trace(go.Scatter(x=history["recorded_at"], y=history["diastolic"], name="Diastolic", mode="lines+markers", line={"color": "#e5a04b", "width": 2.5}))
            bp_fig.update_layout(height=245, margin={"l": 0, "r": 0, "t": 14, "b": 0}, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={"family": "DM Sans", "size": 10, "color": "#71827f"}, legend={"orientation": "h", "y": 1.12, "x": 0}, xaxis={"showgrid": False}, yaxis={"showgrid": True, "gridcolor": "#edf2f0", "title": None})
            st.plotly_chart(bp_fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("The trend chart will appear after readings are saved by the backend.")
        section_card_end()
    with right:
        section_card_start("Guardian contact", "Contact details saved in the backend patient profile.")
        info_tile("Guardian", profile.get("guardian_name"))
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        info_tile("Phone", profile.get("guardian_phone"))
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        info_tile("Email", profile.get("guardian_email"))
        section_card_end()
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        section_card_start("Current alert status")
        open_count = sum(1 for item in patient_alerts if not item.get("acknowledged"))
        if open_count:
            st.warning(f"{open_count} alert(s) need review.")
        elif patient_alerts:
            st.success("All current alerts are acknowledged.")
        else:
            st.info("No alerts are recorded for this patient.")
        section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Recorded readings", len(history))
    b.metric("Open alerts", sum(1 for item in patient_alerts if not item.get("acknowledged")))
    c.metric("Pending care tasks", sum(1 for item in patient_tasks if not item.get("done")))
    if st.session_state.get("backend_last_refresh"):
        st.caption(f"Last API refresh: {st.session_state.backend_last_refresh.strftime('%d %b %Y · %I:%M:%S %p')}")


# -----------------------------------------------------------------------------
# Health Monitoring
# -----------------------------------------------------------------------------
elif page == "Health Monitoring":
    heading("SMART HEALTH MONITORING", "Patient health monitor", "Live sensor readings saved by your backend for this patient.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.info("Measurements below come from the backend database. A sample packet sent from this page is marked as a Streamlit demo reading, not a physical-device reading.", icon="ℹ️")
    if st.button("↻  Send sample sensor packet to backend", type="primary"):
        sample = {
            "patient": selected_patient,
            "heart_rate": random.choice([76, 82, 88, 126, 72]),
            "spo2": random.choice([97, 96, 95, 89, 98]),
            "systolic": random.choice([124, 132, 145, 162, 118]),
            "diastolic": random.choice([78, 84, 91, 102, 76]),
            "temperature": random.choice([36.7, 36.9, 37.1, 38.4, 36.5]),
            "source": "streamlit-demo",
        }
        if post_action("POST", "/health/readings", json=sample):
            st.rerun()
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    show_reading_cards(reading)
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.15, .85], gap="large")
    with left:
        section_card_start("Wokwi sensor mapping", "Mapping shown in the original Care Circle prototype.")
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
        section_card_start("Device connection", "Connection freshness is estimated from the latest saved reading.")
        if reading:
            reading_time = reading.get("recorded_at")
            age_seconds = (datetime.now().astimezone() - reading_time).total_seconds() if isinstance(reading_time, datetime) else None
            if age_seconds is not None and age_seconds <= 120:
                st.success("A recent reading reached the backend.")
            else:
                st.warning("The latest reading is older than two minutes.")
            st.caption(f"Device ID in profile: {profile.get('device_id') or 'Not assigned'}")
            st.caption(f"Latest reading source: {reading.get('source', 'Not specified')}")
            st.caption("This timestamp-based indicator does not prove that the physical ESP32 is currently online.")
        else:
            st.warning("Waiting for the first backend reading.")
            st.caption("Start the Wokwi/ESP32-to-backend connection and check that POST /iot/readings succeeds.")
        st.markdown("**Configured data path**")
        st.code("Wokwi ESP32 → HTTP → FastAPI → database → Care Circle UI", language="text")
        section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Latest stored readings", "Recent records returned by the backend.")
    if history.empty:
        st.info("No readings have been stored for this patient yet.")
    else:
        display = history.sort_values("recorded_at", ascending=False).head(20).copy()
        display["recorded_at"] = display["recorded_at"].dt.strftime("%d %b %Y · %I:%M:%S %p")
        st.dataframe(display[["recorded_at", "heart_rate", "spo2", "systolic", "diastolic", "temperature", "source"]], use_container_width=True, hide_index=True)
    section_card_end()
    show_backend_error()


# -----------------------------------------------------------------------------
# Alerts and notifications
# -----------------------------------------------------------------------------
elif page == "Alerts & Notifications":
    heading("GUARDIAN NOTIFICATIONS", "Alerts & notifications", "Alerts generated by the backend health-monitoring rules.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.warning("Alerts are rule-based project notifications, not a medical diagnosis. The backend's notification service currently simulates message delivery.", icon="⚠️")
    section_card_start("Current alerts", "Acknowledge alerts after they have been reviewed.")
    if not patient_alerts:
        st.info("No alerts are recorded for this patient.")
    else:
        for alert in sorted(patient_alerts, key=lambda x: x.get("id", 0), reverse=True):
            severity = str(alert.get("severity", "warning")).lower()
            kind = "critical" if severity == "critical" else ""
            status = "ACKNOWLEDGED" if alert.get("acknowledged") else severity.upper()
            state_kind = "good" if alert.get("acknowledged") else ("bad" if severity == "critical" else "warn")
            st.markdown(
                f'<div class="alert {kind}"><div class="alert-head"><div class="alert-name">{escape(alert.get("title", "Health alert"))}</div>{pill(status, state_kind)}</div>'
                f'<div class="alert-detail">{escape(alert.get("detail", ""))} · {escape(alert.get("time", ""))}</div></div>',
                unsafe_allow_html=True,
            )
            if not alert.get("acknowledged"):
                if st.button(f"Acknowledge alert #{alert.get('id')}", key=f"ack_alert_{alert.get('id')}"):
                    if post_action("PATCH", f"/alerts/{int(alert['id'])}/acknowledge"):
                        st.rerun()
    section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Alert delivery preview", "Guardian contact and simulated notification records from the backend.")
    c1, c2 = st.columns(2)
    with c1:
        info_tile("Guardian name", profile.get("guardian_name"))
    with c2:
        info_tile("Delivery destination", profile.get("guardian_phone") or profile.get("guardian_email"))
    try:
        message_rows = api_request("GET", "/messages")
        message_rows = [row for row in message_rows if profile.get("guardian_name") and row.get("recipient") == profile.get("guardian_name")]
        if message_rows:
            st.markdown("**Recent notification log**")
            st.dataframe(pd.DataFrame(message_rows)[["created_at", "recipient", "channel", "message", "status"]].head(10), use_container_width=True, hide_index=True)
        else:
            st.caption("No matching notification log entries were returned for this guardian.")
    except APIError as exc:
        st.caption(f"Notification log unavailable: {exc}")
    section_card_end()


# -----------------------------------------------------------------------------
# Care Team
# -----------------------------------------------------------------------------
elif page == "Care Team":
    heading("YOUR SUPPORT NETWORK", "Care team", "Guardian, caregiver and task coordination for the selected patient.")
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        section_card_start("Guardian", "Primary person to be informed when a health alert is raised.")
        st.markdown("<div style='font-size:31px'>🧑‍🤝‍🧑</div>", unsafe_allow_html=True)
        st.markdown(f"**{escape(profile.get('guardian_name') or 'Not assigned')}**")
        st.caption(profile.get("guardian_phone") or "Phone not added")
        st.caption(profile.get("guardian_email") or "Email not added")
        st.markdown(pill("GUARDIAN", "info"), unsafe_allow_html=True)
        section_card_end()
    with c2:
        section_card_start("Primary caregiver", "Caregiver saved in the backend patient profile.")
        st.markdown("<div style='font-size:31px'>🩺</div>", unsafe_allow_html=True)
        st.markdown(f"**{escape(profile.get('caregiver_name') or 'Not assigned')}**")
        st.markdown(pill("PRIMARY CAREGIVER", "good"), unsafe_allow_html=True)
        section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Care tasks", "Tasks are stored in the backend and can be marked complete.")
    if not patient_tasks:
        st.info("No care tasks are currently assigned to this patient.")
    else:
        for task in sorted(patient_tasks, key=lambda x: x.get("id", 0), reverse=True):
            cols = st.columns([.12, .58, .20, .10])
            with cols[0]:
                st.markdown("✅" if task.get("done") else "◻️")
            with cols[1]:
                st.markdown(f"**{escape(task.get('task', 'Care task'))}**  \n<span class='small-note'>{escape(task.get('caregiver', 'Unassigned'))} · {escape(task.get('due', 'No due date'))}</span>", unsafe_allow_html=True)
            with cols[2]:
                st.markdown(pill("COMPLETED" if task.get("done") else "PENDING", "good" if task.get("done") else "warn"), unsafe_allow_html=True)
            with cols[3]:
                if not task.get("done") and st.button("✓", key=f"complete_task_{task.get('id')}", help="Mark task complete"):
                    if post_action("PATCH", f"/tasks/{int(task['id'])}/complete"):
                        st.rerun()
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    caregivers = backend_data.get("caregivers", []) or [profile.get("caregiver_name") or "Primary caregiver"]
    with st.form("new_task_form", clear_on_submit=True):
        st.markdown("**Add a care task**")
        a, b, c = st.columns([.52, .25, .23])
        with a:
            new_task = st.text_input("Task", placeholder="e.g. Check evening medication")
        with b:
            caregiver_choice = st.selectbox("Assigned to", caregivers)
        with c:
            due = st.selectbox("Due", ["Today", "Tomorrow", "This week", "Next week"])
        submitted = st.form_submit_button("Add task", type="primary")
        if submitted:
            if not new_task.strip():
                st.error("Enter a task description.")
            else:
                payload = {"task": new_task.strip(), "patient": selected_patient, "caregiver": caregiver_choice, "due": due}
                if post_action("POST", "/tasks", json=payload):
                    st.rerun()
    st.caption("The supplied backend has no task-delete endpoint. Tasks can be marked complete, but not deleted from this frontend.")
    section_card_end()


# -----------------------------------------------------------------------------
# Appointments
# -----------------------------------------------------------------------------
elif page == "Appointments":
    heading("PERSONAL CARE PLANNER", "Appointments", "Appointments and follow-ups saved by the backend for this patient.")
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Book an appointment", "Create a visit or follow-up in the backend database.")
    with st.form("appointment_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            provider = st.text_input("Doctor / provider", placeholder="Enter provider name")
            appt_date = st.date_input("Date", value=date.today() + timedelta(days=1), min_value=date.today())
        with c2:
            purpose = st.selectbox("Appointment type", ["Routine check-up", "Cardiology", "General consultation", "Follow-up", "Other"])
            appt_time = st.time_input("Time", value=time(10, 30))
        book = st.form_submit_button("Add appointment", type="primary", use_container_width=True)
        if book:
            payload = {
                "patient": selected_patient,
                "type": purpose,
                "date": appt_date.isoformat(),
                "time": appt_time.strftime("%I:%M %p"),
                "provider": provider.strip() or "To be confirmed",
            }
            if post_action("POST", "/appointments", json=payload):
                st.rerun()
    st.caption("The backend Appointment schema does not contain a notes field, so appointment notes from the old prototype are not saved. The API also has no appointment-delete endpoint.")
    section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Upcoming appointments", "Appointments returned by the backend API.")
    upcoming = sorted(patient_appointments, key=lambda x: (x.get("date", ""), x.get("time", "")))
    if not upcoming:
        st.info("No appointments added yet.")
    else:
        for appt in upcoming:
            try:
                appt_day = date.fromisoformat(str(appt.get("date")))
                month_label, day_label = appt_day.strftime("%b"), appt_day.day
            except ValueError:
                month_label, day_label = "—", "—"
            cols = st.columns([.16, .68, .16])
            with cols[0]:
                st.markdown(f"<div class='info-tile'><div class='info-label'>{escape(str(month_label))}</div><div class='info-value' style='font-size:23px'>{escape(str(day_label))}</div></div>", unsafe_allow_html=True)
            with cols[1]:
                st.markdown(f"**{escape(appt.get('type', 'Appointment'))}** · {escape(appt.get('provider', 'To be confirmed'))}  \n<span class='small-note'>{escape(appt.get('time', ''))}</span>", unsafe_allow_html=True)
            with cols[2]:
                st.markdown(pill("SCHEDULED", "info"), unsafe_allow_html=True)
    section_card_end()


# -----------------------------------------------------------------------------
# Health History
# -----------------------------------------------------------------------------
elif page == "Health History":
    heading("YOUR HEALTH RECORD", "Health history", "Review the sensor readings stored by the backend for this patient.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    if history.empty:
        st.info("No readings have been recorded yet. Start the ESP32/Wokwi connection or send a sample packet from Health Monitoring.")
    else:
        a, b, c, d = st.columns(4)
        latest_row = history.iloc[-1]
        a.metric("Recorded packets", len(history))
        b.metric("Latest heart rate", f"{int(latest_row['heart_rate'])} BPM")
        c.metric("Latest SpO₂", f"{int(latest_row['spo2'])}%")
        d.metric("Latest temperature", f"{float(latest_row['temperature']):.1f} °C")
        x1, x2 = st.columns(2, gap="large")
        with x1:
            section_card_start("Oxygen saturation", "SpO₂ readings over time.")
            st.plotly_chart(chart_line(history, "spo2", "SpO₂", "%", "#4d91c8"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        with x2:
            section_card_start("Heart rate", "Beats per minute over time.")
            st.plotly_chart(chart_line(history, "heart_rate", "Heart rate", "BPM", "#8c76c7"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        x3, x4 = st.columns(2, gap="large")
        with x3:
            section_card_start("Systolic blood pressure", "Systolic pressure in mmHg.")
            st.plotly_chart(chart_line(history, "systolic", "Systolic", "mmHg", "#087f78"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        with x4:
            section_card_start("Body temperature", "Temperature in degrees Celsius.")
            st.plotly_chart(chart_line(history, "temperature", "Temperature", "°C", "#e99b43"), use_container_width=True, config={"displayModeBar": False})
            section_card_end()
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        display = history.sort_values("recorded_at", ascending=False).copy()
        display["recorded_at"] = display["recorded_at"].dt.strftime("%d %b %Y · %I:%M:%S %p")
        columns = ["recorded_at", "heart_rate", "spo2", "systolic", "diastolic", "temperature", "source"]
        st.dataframe(display[columns], use_container_width=True, hide_index=True)
        csv_data = history.copy()
        csv_data["recorded_at"] = csv_data["recorded_at"].astype(str)
        st.download_button(
            "↓  Export health history (CSV)", csv_data.to_csv(index=False).encode("utf-8"),
            file_name="care_circle_health_history.csv", mime="text/csv",
        )


# -----------------------------------------------------------------------------
# My Profile
# -----------------------------------------------------------------------------
elif page == "My Profile":
    heading("PATIENT INFORMATION", "My profile", "Patient and guardian details saved in the backend profile.")
    st.markdown("<div style='height:13px'></div>", unsafe_allow_html=True)
    section_card_start("Patient and guardian details", f"Patient record · {selected_patient}")
    with st.form("profile_form"):
        st.markdown("**Patient details**")
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Patient name", value=str(profile.get("name") or selected_patient), disabled=True, help="Patient names are used as the link for readings, alerts, tasks and appointments in this backend. Keep this identifier unchanged.")
            age = st.number_input("Age", min_value=0, max_value=120, value=int(profile.get("age") or 0))
        with c2:
            device_id = st.text_input("Assigned device ID", value=str(profile.get("device_id") or ""), placeholder="e.g. CC-ESP32-001")
            st.text_input("Patient record", value=selected_patient, disabled=True)
        st.markdown("**Guardian contact**")
        g1, g2 = st.columns(2)
        with g1:
            guardian_name = st.text_input("Guardian name", value=str(profile.get("guardian_name") or ""))
            guardian_phone = st.text_input("Guardian phone", value=str(profile.get("guardian_phone") or ""))
        with g2:
            guardian_email = st.text_input("Guardian email", value=str(profile.get("guardian_email") or ""))
        caregiver_name = st.text_input("Primary caregiver", value=str(profile.get("caregiver_name") or ""))
        saved = st.form_submit_button("Save profile changes", type="primary", use_container_width=True)
        if saved:
            payload = {
                "name": selected_patient, "age": int(age),
                "guardian_name": guardian_name.strip(), "guardian_phone": guardian_phone.strip(),
                "guardian_email": guardian_email.strip(), "caregiver_name": caregiver_name.strip(),
                "device_id": device_id.strip(),
            }
            if post_action("PUT", f"/patients/{quote(selected_patient, safe='')}/profile", json=payload):
                st.rerun()
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.warning("The backend ProfileIn schema does not store gender, blood group, medical notes or caregiver phone. Those fields existed in the previous prototype but cannot be saved with the supplied backend. Ask the backend developer to add database columns and API fields before enabling them here. Patient name is kept read-only because the supplied database links readings, alerts, tasks and appointments by patient name rather than a stable patient ID.")
    st.caption("Profile changes submitted above are persisted through PUT /patients/{patient_name}/profile.")
    section_card_end()


# -----------------------------------------------------------------------------
# Settings / backend thresholds
# -----------------------------------------------------------------------------
elif page == "Settings":
    heading("PERSONAL MONITORING SETTINGS", "Alert thresholds", "Change the threshold values that the backend uses when processing new readings.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.warning("These project thresholds are not medical advice or clinically validated limits. Use clinician-approved values for any real care workflow.", icon="⚠️")
    threshold_defaults = {
        "high_systolic": 140, "high_diastolic": 90, "low_systolic": 90,
        "low_spo2": 92, "high_heart_rate": 120, "low_heart_rate": 50,
        "high_temperature": 38.0,
    }
    configured = {**threshold_defaults, **(thresholds or {})}
    left, right = st.columns([1.1, .9], gap="large")
    with left:
        section_card_start("Backend measurement limits", "These are the exact threshold fields accepted by PUT /settings/thresholds.")
        with st.form("threshold_form"):
            a, b = st.columns(2)
            with a:
                high_heart_rate = st.number_input("High heart rate (BPM)", 40, 300, int(configured["high_heart_rate"]))
                low_heart_rate = st.number_input("Low heart rate (BPM)", 1, 150, int(configured["low_heart_rate"]))
                low_spo2 = st.number_input("Low SpO₂ (%)", 50, 100, int(configured["low_spo2"]))
                low_systolic = st.number_input("Low systolic BP (mmHg)", 40, 160, int(configured["low_systolic"]))
            with b:
                high_systolic = st.number_input("High systolic BP (mmHg)", 80, 300, int(configured["high_systolic"]))
                high_diastolic = st.number_input("High diastolic BP (mmHg)", 40, 200, int(configured["high_diastolic"]))
                high_temperature = st.number_input("High temperature (°C)", 30.0, 45.0, float(configured["high_temperature"]), step=0.1, format="%.1f")
            save_limits = st.form_submit_button("Save backend threshold settings", type="primary", use_container_width=True)
            if save_limits:
                if low_heart_rate >= high_heart_rate:
                    st.error("Low heart rate must be lower than high heart rate.")
                elif low_systolic >= high_systolic:
                    st.error("Low systolic pressure must be lower than high systolic pressure.")
                else:
                    payload = {
                        "high_systolic": high_systolic,
                        "high_diastolic": high_diastolic,
                        "low_systolic": low_systolic,
                        "low_spo2": low_spo2,
                        "high_heart_rate": high_heart_rate,
                        "low_heart_rate": low_heart_rate,
                        "high_temperature": high_temperature,
                    }
                    if post_action("PUT", "/settings/thresholds", json=payload):
                        st.rerun()
        section_card_end()
    with right:
        section_card_start("Active backend rules", "The backend currently checks these conditions for each new reading.")
        rules = [
            ("Heart rate", f"Below {configured['low_heart_rate']} or above {configured['high_heart_rate']} BPM"),
            ("SpO₂", f"Below {configured['low_spo2']}%"),
            ("Systolic BP", f"At/below {configured['low_systolic']} or at/above {configured['high_systolic']} mmHg"),
            ("Diastolic BP", f"At/above {configured['high_diastolic']} mmHg"),
            ("Temperature", f"At/above {configured['high_temperature']:.1f} °C"),
        ]
        for label, value in rules:
            st.markdown(f"<div class='device-row'><div class='device-name'>{escape(label)}</div><div class='device-pin'>{escape(value)}</div></div>", unsafe_allow_html=True)
        st.caption("The backend does not currently support low temperature, high SpO₂ or a low diastolic threshold.")
        section_card_end()


# -----------------------------------------------------------------------------
# Care Assistant - APIs available in supplied backend
# -----------------------------------------------------------------------------
elif page == "Care Assistant":
    heading("CARE COORDINATION", "Care assistant", "Optional AI assistance provided by the backend's care-summary and research endpoints.")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.info("The AI endpoints may return a setup message if API keys or optional CrewAI packages are not configured on the backend.")
    section_card_start("Care coordination summary", "Summarizes open alerts, incomplete tasks and upcoming appointments.")
    if st.button("Generate care summary", type="primary"):
        try:
            result = api_request("POST", "/ai/care-summary")
            st.session_state.ai_summary = str(result.get("summary", result)) if isinstance(result, dict) else str(result)
        except APIError as exc:
            st.error(str(exc))
    if st.session_state.ai_summary:
        st.markdown(st.session_state.ai_summary)
    section_card_end()
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    section_card_start("Care resource research", "Ask the backend's configured research agent a general care-coordination question.")
    with st.form("research_form", clear_on_submit=False):
        research_question = st.text_area("Question", placeholder="Example: What general resources help caregivers organize medication reminders?", height=90)
        run_research = st.form_submit_button("Ask care assistant", type="primary")
        if run_research:
            if not research_question.strip():
                st.error("Enter a question first.")
            else:
                try:
                    result = api_request("POST", "/ai/research", json={"question": research_question.strip()}, timeout=60)
                    st.session_state.ai_research_result = str(result.get("result", result)) if isinstance(result, dict) else str(result)
                except APIError as exc:
                    st.error(str(exc))
    if st.session_state.ai_research_result:
        st.markdown("**Research result**")
        st.write(st.session_state.ai_research_result)
    section_card_end()


# -----------------------------------------------------------------------------
# Footer and persistent connection notice
# -----------------------------------------------------------------------------
if st.session_state.get("backend_error"):
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    show_backend_error()

st.markdown(
    '<div class="footer">CARE CIRCLE · FASTAPI-CONNECTED STREAMLIT FRONTEND · PROJECT DEMONSTRATION · NOT FOR CLINICAL DECISIONS</div>',
    unsafe_allow_html=True,
)
