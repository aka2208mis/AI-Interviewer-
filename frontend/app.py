import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import html
import time
import requests
import streamlit as st
from frontend.brand import BRAND_MARK_SVG, RIMJHIM_AVATAR_SVG

try:
    BACKEND = st.secrets["BACKEND_URL"]
except (KeyError, st.errors.StreamlitSecretNotFoundError):
    BACKEND = "http://localhost:8000"


st.set_page_config(
    page_title="InterviewIQ",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DASHBOARD_STYLES = """
<style>
:root {
  --iq-navy: #102a56;
  --iq-blue: #2563eb;
  --iq-blue-dark: #1d4ed8;
  --iq-blue-light: #eff6ff;
  --iq-paper: #ffffff;
  --iq-soft: #f7faff;
  --iq-ink: #172b4d;
  --iq-muted: #64748b;
  --iq-line: #e2e8f0;
}
html, body, [data-testid="stAppViewContainer"] {
  background: var(--iq-soft);
  color: var(--iq-ink);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
[data-testid="stHeader"] { background: rgba(255,255,255,.94); border-bottom: 1px solid var(--iq-line); }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none !important; }
.main .block-container { max-width: 1120px; padding: 1rem 1.5rem 4rem; }
h1, h2, h3, h4 { color: var(--iq-navy); letter-spacing: -.025em; }
p, label, [data-testid="stMarkdownContainer"] { color: var(--iq-ink); }
a { color: var(--iq-blue); }
.st-key-dashboard_topbar {
  margin-bottom: 32px;
  padding: 11px 18px;
  border: 1px solid #dbe5f3;
  border-radius: 13px;
  background: rgba(255,255,255,.96);
  box-shadow: 0 8px 25px rgba(16,42,86,.05);
}
.iq-app-brand { display:flex; align-items:center; gap:10px; min-height:42px; color:var(--iq-navy); font-size:18px; font-weight:760; }
.iq-brand-mark { display:grid; width:34px; height:34px; place-items:center; border-radius:10px; background:var(--iq-blue-light); color:var(--iq-blue); }
.iq-brand-mark svg { width:21px; height:21px; }
.iq-account-chip { display:flex; min-height:42px; align-items:center; justify-content:flex-end; gap:9px; color:var(--iq-muted); font-size:12px; }
.iq-account-dot { width:8px; height:8px; border-radius:50%; background:#22c55e; }
.iq-dashboard-intro { margin: 0 0 25px; }
.iq-eyebrow { color:var(--iq-blue); font-size:11px; font-weight:750; letter-spacing:.12em; text-transform:uppercase; }
.iq-dashboard-intro h1 { margin:7px 0; color:var(--iq-navy); font-size:clamp(27px, 3vw, 36px); line-height:1.15; }
.iq-dashboard-intro p { margin:0; color:var(--iq-muted); font-size:14px; }
.stButton button {
  min-height:43px;
  border:1px solid var(--iq-blue);
  border-radius:8px;
  background:var(--iq-blue);
  color:#fff;
  font-weight:700;
  transition:background .16s ease, transform .16s ease, box-shadow .16s ease;
}
.stButton button:hover { border-color:var(--iq-blue-dark); background:var(--iq-blue-dark); color:#fff; transform:translateY(-1px); box-shadow:0 7px 16px rgba(37,99,235,.16); }
.stButton button[kind="secondary"] { border-color:#cbd5e1; background:#fff; color:var(--iq-navy); }
.stButton button[kind="secondary"]:hover { border-color:#93c5fd; background:var(--iq-blue-light); color:var(--iq-blue-dark); }
[data-testid="stForm"] {
  padding:22px;
  border:1px solid var(--iq-line);
  border-radius:13px;
  background:#fff;
  box-shadow:0 8px 24px rgba(16,42,86,.04);
}
[data-baseweb="input"] > div, [data-baseweb="textarea"] > div {
  border-color:#cbd5e1;
  border-radius:8px;
  background:#fff;
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { color:var(--iq-ink); }
[data-testid="stFileUploader"] section { border-color:#cbd5e1; border-radius:10px; background:#fff; }
[data-testid="stExpander"], [data-testid="stMetric"] {
  border:1px solid var(--iq-line);
  border-radius:10px;
  background:#fff;
}
[data-testid="stSpinner"] p { color:var(--iq-blue) !important; font-weight:650; }
.iq-chat-row { display:flex; align-items:flex-end; gap:10px; max-width:88%; margin:16px 0; }
.iq-chat-row-user { flex-direction:row-reverse; margin-left:auto; }
.iq-chat-avatar { display:grid; width:42px; height:42px; flex:0 0 42px; place-items:center; overflow:hidden; border:1px solid #dbeafe; border-radius:50%; background:linear-gradient(145deg,#dbeafe,#eff6ff); }
.iq-chat-avatar svg { width:40px; height:46px; transform:translateY(4px); }
.iq-chat-message { min-width:0; }
.iq-chat-name { margin:0 0 5px 3px; color:var(--iq-muted); font-size:11px; font-weight:700; }
.iq-chat-row-user .iq-chat-name { margin-right:3px; text-align:right; }
.iq-chat-bubble { padding:12px 15px; border:1px solid #dbeafe; border-radius:14px 14px 14px 4px; background:#eff6ff; color:var(--iq-navy); font-size:14px; line-height:1.65; white-space:pre-wrap; overflow-wrap:anywhere; }
.iq-chat-row-user .iq-chat-bubble { border-color:var(--iq-blue); border-radius:14px 14px 4px 14px; background:var(--iq-blue); color:#fff; }
.iq-score-card { padding:1.25rem; border:1px solid #dbeafe; border-radius:13px; background:linear-gradient(135deg,#eff6ff,#fff 75%); color:var(--iq-navy); }
.iq-score-card h1 { margin:.2rem 0; color:var(--iq-navy); }
[data-testid="stVideo"], iframe { border-radius:12px; }
@media (max-width: 700px) {
  .main .block-container { padding: .7rem 1rem 3rem; }
  .st-key-dashboard_topbar { margin-bottom:22px; padding:10px 12px; }
  .iq-account-chip { justify-content:flex-start; }
  .iq-chat-row { max-width:100%; }
}
</style>
"""


def render_chat_message(message: dict) -> None:
    is_interviewer = message["sender"] == "interviewer"
    row_class = "iq-chat-row" if is_interviewer else "iq-chat-row iq-chat-row-user"
    name = "Rimjhim" if is_interviewer else "You"
    avatar = f'<div class="iq-chat-avatar">{RIMJHIM_AVATAR_SVG}</div>' if is_interviewer else ""
    content = html.escape(message["content"])
    st.markdown(
        f'<div class="{row_class}">{avatar}<div class="iq-chat-message">'
        f'<div class="iq-chat-name">{name}</div><div class="iq-chat-bubble">{content}</div>'
        "</div></div>",
        unsafe_allow_html=True,
    )


def send_chat_message(interview_id: str, content: str):
    started_at = time.monotonic()
    with st.spinner("Rimjhim is typing..."):
        result = api(
            "POST",
            f"/api/interviews/{interview_id}/messages",
            json={"content": content},
            timeout=120,
        )
        time.sleep(max(0, 1.4 - (time.monotonic() - started_at)))
    return result

def api(method: str, path: str, **kwargs):
    authenticated = kwargs.pop("authenticated", True)
    show_errors = kwargs.pop("show_errors", True)
    token_override = kwargs.pop("token_override", None)
    headers = kwargs.pop("headers", {})
    st.session_state.last_api_error = None
    if authenticated:
        token = token_override or st.session_state.get("auth_token")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.request(
            method,
            BACKEND + path,
            timeout=kwargs.pop("timeout", 30),
            headers=headers,
            **kwargs,
        )
        st.session_state.last_api_status = response.status_code
        if response.ok:
            return response.json() if response.content else {}
        try:
            data = response.json()
            message = data.get("error", {}).get("message") or data.get("detail") or response.text
        except Exception:
            message = response.text
        st.session_state.last_api_error = str(message)
        if show_errors:
            st.error(message)
        return None
    except requests.RequestException:
        st.session_state.last_api_status = None
        st.session_state.last_api_error = "Cannot reach the backend. Start FastAPI on port 8000."
        if show_errors:
            st.error(st.session_state.last_api_error)
        return None


for key, default in {
    "screen": "details",
    "interview_id": None,
    "profile": None,
    "state": None,
    "auth_token": None,
    "auth_user": None,
    "is_demo": False,
    "last_api_status": None,
    "last_api_error": None,
    "finish_error_message": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

view = st.query_params.get("view", "")
auth_user = None
if st.session_state.auth_token:
    auth_user = api("GET", "/api/auth/me", show_errors=False)
    if auth_user:
        st.session_state.auth_user = auth_user
        st.session_state.is_demo = auth_user.get("is_demo", False)
    elif st.session_state.last_api_status == 401:
        st.session_state.auth_token = None
        st.session_state.auth_user = None
        st.session_state.is_demo = False
    else:
        auth_user = st.session_state.auth_user

if not auth_user:
    if view in ("login", "signup") or st.query_params.get("dashboard") == "1":
        from frontend.auth_ui import render_auth_page

        auth_result = render_auth_page("login" if view != "signup" else "signup", api)
        if auth_result:
            st.session_state.auth_token = auth_result["access_token"]
            st.session_state.auth_user = auth_result["user"]
            st.session_state.is_demo = False
            st.session_state.screen = "details"
            st.session_state.interview_id = None
            st.session_state.profile = None
            st.query_params.clear()
            st.query_params["dashboard"] = "1"
            st.rerun()
        st.stop()
    if view == "demo":
        from frontend.auth_ui import render_demo_page

        if render_demo_page(api):
            st.query_params.clear()
            st.query_params["dashboard"] = "1"
            st.rerun()
        st.stop()
    from frontend.landing import render_landing_page

    render_landing_page()
    st.stop()

st.markdown(DASHBOARD_STYLES, unsafe_allow_html=True)
with st.container(key="dashboard_topbar"):
    brand_column, account_column, logout_column = st.columns([2, 4, 1])
    brand_column.markdown(
        f'<div class="iq-app-brand"><span class="iq-brand-mark">{BRAND_MARK_SVG}</span>'
        "<span>InterviewIQ</span></div>",
        unsafe_allow_html=True,
    )
    account_name = (
        "Live demo · Provider usage applies"
        if st.session_state.is_demo
        else st.session_state.auth_user["email"]
    )
    account_column.markdown(
        f'<div class="iq-account-chip"><span class="iq-account-dot"></span>'
        f'<span>{html.escape(account_name)}</span></div>',
        unsafe_allow_html=True,
    )
    with logout_column:
        if st.button("Log out", type="secondary", use_container_width=True):
            api("POST", "/api/auth/logout", show_errors=False)
            st.session_state.auth_token = None
            st.session_state.auth_user = None
            st.session_state.is_demo = False
            st.session_state.screen = "details"
            st.session_state.interview_id = None
            st.session_state.profile = None
            st.query_params.clear()
            st.rerun()

st.markdown(
    '<div class="iq-dashboard-intro"><div class="iq-eyebrow">Interview practice workspace</div>'
    "<h1>Practice with Rimjhim</h1>"
    "<p>Build confidence with thoughtful questions and practical feedback.</p></div>",
    unsafe_allow_html=True,
)


if st.session_state.screen == "details":
    st.subheader("1. Your details")
    with st.form("details"):
        name = st.text_input("Name", max_chars=80)
        role = st.text_input("Target role", max_chars=100)
        job_description = st.text_area("Optional job description", max_chars=3000)
        resume = st.file_uploader("Resume PDF (text-based, maximum 5 MB and 5 pages)", type=["pdf"])
        consent = st.checkbox(
            "I understand that Groq processes my resume and answers, and Beyond Presence processes video and transcript data."
        )
        submitted = st.form_submit_button("Start", use_container_width=True)

    if submitted:
        if not name.strip():
            st.error("Enter a name.")
        elif len(role.strip()) < 2:
            st.error("Enter a role with at least 2 characters.")
        elif resume is None:
            st.error("Upload one PDF resume.")
        elif not consent:
            st.error("Accept the data processing notice to continue.")
        else:
            created = api("POST", "/api/interviews", json={
                "name": name,
                "role": role,
                "job_description": job_description,
            })
            if created:
                interview_id = created["id"]
                uploaded = api(
                    "POST",
                    f"/api/interviews/{interview_id}/resume",
                    files={"resume": (resume.name, resume.getvalue(), "application/pdf")},
                )
                if uploaded:
                    st.session_state.interview_id = interview_id
                    st.session_state.profile = uploaded["profile"]
                    st.session_state.screen = "resume"
                    st.rerun()

elif st.session_state.screen == "resume":
    st.subheader("2. Resume summary")
    profile = st.session_state.profile
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Summary**")
        st.write(profile.get("summary") or "No summary found.")
        st.markdown("**Skills**")
        st.write(", ".join(profile.get("skills", [])) or "None found")
        st.markdown("**Education**")
        st.write("\n".join(profile.get("education", [])) or "None found")
    with c2:
        st.markdown("**Experience**")
        st.write("\n".join(profile.get("experience", [])) or "None found")
        st.markdown("**Projects**")
        st.write("\n".join(profile.get("projects", [])) or "None found")

    st.markdown("Choose an interview")
    left, right = st.columns(2)
    with left:
        if st.button("Text interview", use_container_width=True):
            with st.spinner("Rimjhim is preparing your questions..."):
                result = api(
                    "POST",
                    f"/api/interviews/{st.session_state.interview_id}/start",
                    json={"mode": "text"},
                    timeout=120,
                )
            if result:
                st.session_state.state = result
                st.session_state.screen = "text"
                st.rerun()
    with right:
        if st.button("Video interview", use_container_width=True):
            with st.spinner("Rimjhim is preparing your questions..."):
                result = api(
                    "POST",
                    f"/api/interviews/{st.session_state.interview_id}/start",
                    json={"mode": "video"},
                    timeout=120,
                )
            if result:
                st.session_state.state = result
                st.session_state.screen = "video"
                st.rerun()

elif st.session_state.screen == "text":
    interview_id = st.session_state.interview_id
    state = api("GET", f"/api/interviews/{interview_id}")
    if state:
        st.subheader(
            f"Question {min(state['questions'] and len([m for m in state['messages'] if m['sender'] == 'candidate']) + 1, len(state['questions']))} of {len(state['questions'])}"
        )
        seconds = state["seconds_left"]
        minutes, secs = divmod(seconds, 60)
        time_label = "5 minutes left · " if seconds <= 300 else ""
        st.caption(f"{time_label}{minutes:02d}:{secs:02d} remaining")

        chat_box = st.container(height=430)
        with chat_box:
            for message in state["messages"]:
                render_chat_message(message)

        answer = st.chat_input("Your answer (maximum 2,000 characters)", max_chars=2000)
        if answer:
            result = send_chat_message(interview_id, answer)
            if result:
                st.rerun()

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Skip this question"):
                result = send_chat_message(interview_id, "[Skipped]")
                if result:
                    st.rerun()
        with c2:
            if st.button("End interview"):
                finish = api("POST", f"/api/interviews/{interview_id}/finish")
                if finish:
                    st.session_state.screen = "results"
                    st.rerun()

elif st.session_state.screen == "video":
    interview_id = st.session_state.interview_id
    state = api("GET", f"/api/interviews/{interview_id}")
    if state and state.get("video_url"):
        st.subheader("Video interview")
        st.info("Rimjhim will ask your planned questions in order. Keep your microphone available.")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("I've finished"):
                finish = api(
                    "POST",
                    f"/api/interviews/{interview_id}/finish",
                    timeout=120,
                    show_errors=False,
                )
                st.session_state.screen = "results" if finish else "finish_error"
                st.session_state.finish_error_message = (
                    None if finish else st.session_state.last_api_error
                )
                st.rerun()
        with c2:
            if st.button("Switch to text"):
                st.session_state.state = api("POST", f"/api/interviews/{interview_id}/switch")
                st.session_state.screen = "text"
                st.rerun()
        url = state["video_url"]
        st.components.v1.html(
            f'<iframe src="{html.escape(url)}" allow="camera; microphone; fullscreen" '
            'style="width:100%; height:520px; border:0; border-radius:12px;"></iframe>',
            height=530,
        )
        st.link_button("Open in new tab", url)
    elif state:
        st.warning("Video is unavailable. Continuing in text mode.")
        st.session_state.screen = "text"
        st.rerun()

elif st.session_state.screen == "finish_error":
    st.subheader("Your interview has ended")
    st.info("We couldn't prepare your report. This doesn't necessarily mean your camera was off.")
    if st.session_state.finish_error_message:
        st.error(f"Details: {st.session_state.finish_error_message}")
    if st.button("Retry report"):
        finish = api(
            "POST",
            f"/api/interviews/{st.session_state.interview_id}/finish",
            timeout=120,
            show_errors=False,
        )
        if finish:
            st.session_state.screen = "results"
            st.session_state.finish_error_message = None
            st.rerun()
        st.session_state.finish_error_message = st.session_state.last_api_error
        st.rerun()

elif st.session_state.screen == "results":
    interview_id = st.session_state.interview_id
    report = api("GET", f"/api/interviews/{interview_id}/report")
    if report:
        st.subheader("Interview results")
        if report["overall_score"] is None:
            st.info("Fewer than 2 questions were asked, so there is no overall score.")
        else:
            st.markdown(
                f'<div class="iq-score-card"><h1>{report["overall_score"]} / 100</h1>'
                f'<h3>{report["label"]}</h3></div>',
                unsafe_allow_html=True,
            )
        st.write(report["ai_generated_notice"])

        st.markdown("### Category scores")
        cols = st.columns(4)
        labels = [
            ("Role knowledge", "knowledge"),
            ("Relevance", "relevance"),
            ("Evidence and depth", "evidence"),
            ("Communication", "communication"),
        ]
        for col, (label, key) in zip(cols, labels):
            col.metric(label, f"{report['criteria'].get(key, 0):.1f}")

        st.markdown("### Question feedback")
        for index, item in enumerate(report["feedback"], start=1):
            with st.expander(f"Question {index}: {item['status'].replace('_', ' ').title()}"):
                st.markdown(f"**What worked:** {item['worked']}")
                st.markdown(f"**What was missing:** {item['missing']}")
                st.markdown(f"**Stronger approach:** {item['stronger_approach']}")
                ratings = item["ratings"]
                st.caption(
                    f"Role knowledge {ratings['knowledge']} · Relevance {ratings['relevance']} · "
                    f"Evidence {ratings['evidence']} · Communication {ratings['communication']}"
                )

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### Strengths")
            for strength in report["strengths"]:
                st.write(f"- {strength}")
        with c2:
            st.markdown("### Improvements")
            for improvement in report["improvements"]:
                st.write(f"- {improvement}")

        lines = [
            "# AI Interviewer Report",
            "",
            f"## Overall score: {report['overall_score'] if report['overall_score'] is not None else 'No score'}",
            "",
            f"{report['ai_generated_notice']}",
            "",
            "## Category scores",
        ]
        for label, key in labels:
            lines.append(f"- {label}: {report['criteria'].get(key, 0):.1f}/10")
        lines.extend(["", "## Feedback"])
        for index, item in enumerate(report["feedback"], start=1):
            lines += [
                f"### Question {index}",
                f"- Status: {item['status']}",
                f"- What worked: {item['worked']}",
                f"- What was missing: {item['missing']}",
                f"- Stronger approach: {item['stronger_approach']}",
            ]
        lines += ["", "## Strengths"] + [f"- {x}" for x in report["strengths"]]
        lines += ["", "## Improvements"] + [f"- {x}" for x in report["improvements"]]
        markdown_report = "\n".join(lines)

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "Download report",
                markdown_report,
                file_name=f"ai-interview-report-{interview_id}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with c2:
            if st.button("Delete my data", use_container_width=True):
                deleted = api("DELETE", f"/api/interviews/{interview_id}")
                if deleted:
                    st.success("Your interview data was deleted.")
                    st.session_state.screen = "details"
                    st.session_state.interview_id = None
                    st.session_state.profile = None
