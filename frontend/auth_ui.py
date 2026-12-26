import streamlit as st


AUTH_STYLES = """
<style>
.st-key-auth_shell {
  max-width: 520px;
  margin: 4vh auto 8vh;
  padding: 34px 40px;
  border: 1px solid #dbe5f3;
  border-radius: 14px;
  background: #ffffff;
  color: #172b4d;
  box-shadow: 0 18px 55px rgba(16, 42, 86, .09);
}
.st-key-auth_shell h1, .st-key-auth_shell h2, .st-key-auth_shell h3,
.st-key-auth_shell p, .st-key-auth_shell label { color: #172b4d; }
.st-key-auth_shell input {
  background: #fff !important;
  color: #172b4d !important;
  border-color: #cbd5e1 !important;
}
.st-key-auth_shell input:focus { border-color: #2563eb !important; box-shadow: 0 0 0 1px #2563eb !important; }
.st-key-auth_shell [data-testid="stForm"] { border: 0; padding: 0; }
.st-key-auth_shell [data-testid="stFormSubmitButton"] button {
  min-height: 46px; border: 1px solid #2563eb; border-radius: 8px;
  background: #2563eb; color: #fff; font-weight: 700;
}
.st-key-auth_shell [data-testid="stFormSubmitButton"] button:hover { background: #1d4ed8; border-color: #1d4ed8; }
.st-key-auth_shell [data-testid="stRadio"] label { color: #172b4d !important; }
.auth-logo { display:flex; align-items:center; gap:10px; margin-bottom:22px; color:#102a56; font-size:18px; font-weight:760; }
.auth-mark { display:grid; width:34px; height:34px; place-items:center; border-radius:10px; background:#eff6ff; color:#2563eb; }
.auth-muted { color:#64748b !important; font-size:13px; line-height:1.7; }
.auth-switch { padding-top:14px; color:#64748b !important; font-size:13px; text-align:center; }
.auth-switch a { color:#2563eb; font-weight:700; text-decoration:none; }
.auth-switch a:hover { text-decoration:underline; }
@media (max-width: 600px) {
  .st-key-auth_shell { margin:2vh 10px 6vh; padding:26px 20px; }
}
</style>
"""

AUTH_LOGO = """
<div class="auth-logo">
  <span class="auth-mark" aria-hidden="true">
    <svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H6l-3 2v-6a7.5 7.5 0 1 1 17-3.5Z"/>
      <path d="m8.5 11.8 2.2 2.1 4.8-5"/>
    </svg>
  </span>
  InterviewIQ
</div>
"""


def render_auth_page(view: str, api):
    is_signup = view == "signup"
    st.markdown(AUTH_STYLES, unsafe_allow_html=True)
    with st.container(key="auth_shell"):
        st.markdown(AUTH_LOGO, unsafe_allow_html=True)
        if is_signup:
            st.header("Create your account")
            st.markdown('<p class="auth-muted">Save your interview practice and pick up where you left off.</p>', unsafe_allow_html=True)
            st.caption("Use an email address you can access. Email confirmation and password recovery are not configured yet.")
        else:
            st.header("Welcome back")
            st.markdown('<p class="auth-muted">Sign in to continue to your interview dashboard.</p>', unsafe_allow_html=True)

        with st.form("auth_form", clear_on_submit=False):
            email = st.text_input("Email address", max_chars=320)
            password = st.text_input("Password", type="password", max_chars=128)
            confirm = ""
            if is_signup:
                confirm = st.text_input("Confirm password", type="password", max_chars=128)
                st.caption("Use at least 10 characters.")
            submitted = st.form_submit_button("Create account" if is_signup else "Sign in", use_container_width=True)

        if submitted:
            if not email.strip() or not password:
                st.error("Enter your email address and password.")
            elif is_signup and password != confirm:
                st.error("The passwords do not match.")
            else:
                result = api(
                    "POST",
                    "/api/auth/signup" if is_signup else "/api/auth/login",
                    authenticated=False,
                    json={"email": email.strip(), "password": password},
                )
                if result and result.get("access_token"):
                    return result

        if is_signup:
            st.markdown(
                '<div class="auth-switch">Already registered? <a href="?view=login">Sign in</a>'
                ' &nbsp;·&nbsp; <a href="?view=demo">Try the live demo</a></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="auth-switch">New to InterviewIQ? <a href="?view=signup">Create an account</a>'
                ' &nbsp;·&nbsp; <a href="?view=demo">Try the live demo</a></div>',
                unsafe_allow_html=True,
            )
        st.markdown('<div class="auth-switch"><a href="/">Back to home</a></div>', unsafe_allow_html=True)
    return None


def render_demo_page(api):
    st.markdown(AUTH_STYLES, unsafe_allow_html=True)
    with st.container(key="auth_shell"):
        st.markdown(AUTH_LOGO, unsafe_allow_html=True)
        st.header("Try the live demo")
        st.markdown(
            '<p class="auth-muted">Explore a complete interview using sample candidate information. '
            'No account or resume upload is needed.</p>',
            unsafe_allow_html=True,
        )
        availability = api("GET", "/api/demo/availability", authenticated=False, show_errors=False)
        modes = ["Text interview"]
        if availability and availability.get("video_available"):
            modes.append("Video interview")
        if not availability or not availability.get("text_available"):
            st.error("The live demo needs a Groq API key configured on the backend.")
        if availability and not availability.get("video_available"):
            st.caption("Video demo is unavailable because the backend is not configured for real Beyond Presence calls.")
        mode_label = st.radio("Choose a demo mode", modes, horizontal=True)
        st.info("Demo starts are unlimited, but live AI calls use the app owner's provider accounts and are subject to provider quotas.")
        with st.form("demo_form"):
            consent = st.checkbox(
                "I understand my demo responses, and video transcript if used, are sent to the configured AI providers."
            )
            submitted = st.form_submit_button("Try Demo — Start interview", use_container_width=True)
        if submitted:
            if not consent:
                st.error("Accept the provider data notice to start the demo.")
                return None
            if not availability or not availability.get("text_available"):
                st.error("The live demo is not configured yet.")
                return None
            mode = "video" if mode_label == "Video interview" else "text"
            created = api("POST", "/api/demo/session", authenticated=False, json={"mode": mode})
            if not created:
                return None
            st.session_state.auth_token = created["access_token"]
            st.session_state.auth_user = {"email": "Live demo visitor", "is_demo": True}
            st.session_state.is_demo = True
            st.session_state.interview_id = created["interview_id"]
            st.session_state.profile = created["profile"]
            st.session_state.screen = "resume"

            with st.spinner("Preparing your interview. This may take a little while..."):
                started = api(
                    "POST",
                    f"/api/interviews/{created['interview_id']}/start",
                    json={"mode": mode},
                    timeout=120,
                )
            if started:
                st.session_state.state = started
                if started.get("video_fallback"):
                    st.session_state.screen = "text"
                else:
                    st.session_state.screen = mode
                return True

        st.markdown('<div class="auth-switch"><a href="/">Back to InterviewIQ</a></div>', unsafe_allow_html=True)
    return None
