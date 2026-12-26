# 🎙️ AI Interviewer

### An AI that reads your resume, interviews you, and shows how you scored.

**[▶ Try the live demo](https://akanksha-ai-interviewer.streamlit.app/)** (no account or resume needed)

> The app uses free hosting, so the first load may take about a minute.

[![Live demo](https://img.shields.io/badge/Live_demo-Open_app-16a34a)](https://akanksha-ai-interviewer.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.12-1d4ed8)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-2563eb)
![Streamlit](https://img.shields.io/badge/Streamlit-frontend-3b82f6)
![Groq](https://img.shields.io/badge/Groq-LLM-60a5fa)

Most interview practice uses the same generic questions for everyone. AI Interviewer asks about **your** projects, for **your** target role, by text chat or in a live video call with an AI avatar. It then gives you a score out of 100 and feedback on your answers.

## At a glance

| | |
|---|---|
| **What it is** | A full-stack AI web app, from resume upload to scored report |
| **Who it helps** | Students, new graduates and career switchers preparing for interviews |
| **Skills shown** | Python, LLM integration, chatbot design, REST APIs, databases, authentication, testing |
| **Try it quickly** | [Open the live demo](https://akanksha-ai-interviewer.streamlit.app/), which uses a sample candidate |

## What it does

1. **Reads the resume.** Upload a PDF and the AI builds a profile of skills, projects and experience.
2. **Plans the interview.** Questions are written for that resume and role.
3. **Holds a conversation.** Choose a 12-question text interview with follow-ups, or a 3-minute video call with an AI avatar.
4. **Explains the result.** Get a score, feedback and a downloadable report.

## Engineering highlights

- **A score you can explain.** The LLM only rates each answer against a rubric. Python calculates the final score, so the AI never invents the total.
- **A controlled chatbot.** The AI phrases the conversation, while the application enforces follow-up limits and the 30-minute timer.
- **Progress that survives a refresh.** Messages are stored as the interview happens.
- **Privacy by design.** Resume PDFs are processed in memory, contact details are masked, and users can delete their interviews.
- **Secure accounts.** Passwords are stored as salted PBKDF2 hashes, and each interview is restricted to its owner.
- **Development without video costs.** A fake video provider replaces Beyond Presence through one setting.

## Architecture

```mermaid
flowchart LR
    U[Browser] --> S[Streamlit UI]
    S -->|REST API| F[FastAPI backend]
    F --> D[(SQLite)]
    F -->|Profile, questions, chat, ratings| G[Groq LLMs]
    F -->|Avatar interview| B[Beyond Presence]
```

| Part | Technology | Role |
|---|---|---|
| Frontend | Streamlit | Interview, accounts and results screens |
| Backend | FastAPI, Pydantic | REST API and validation |
| Database | SQLite, SQLModel | Accounts, interviews and reports |
| AI | Groq (`gpt-oss-120b`, `gpt-oss-20b`) | Resume reading, questions, chat and ratings |
| Video | Beyond Presence | Real-time AI avatar |
| Tests | pytest | Automated tests |
| Hosting | Streamlit Community Cloud, Render | Frontend and backend deployment |

## How scoring works

| Criterion | Weight | What it measures |
|---|---|---|
| Role knowledge | 40% | Correct, suitable knowledge for the role |
| Relevance | 25% | Answers the question that was asked |
| Evidence and depth | 20% | Specific examples, decisions and results |
| Communication | 15% | Clear structure and wording |

Only the words in the transcript are scored, never a person's face, accent or appearance.

## Run locally

You need Python 3.12 and a [Groq API key](https://console.groq.com/keys). These commands are for Windows PowerShell.

Clone or download this repository, open a terminal in the project folder, then run:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your `GROQ_API_KEY` to `.env`, then start the backend:

```powershell
uvicorn backend.main:app --reload
```

In a second terminal, start the UI:

```powershell
.venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

Open http://localhost:8501. API documentation is at http://localhost:8000/docs.

Keep real keys only in `.env` and never commit that file.

### Video interviews (optional)

The default `VIDEO_PROVIDER=fake` needs no video account. For real avatar calls, set these in `.env`:

```dotenv
VIDEO_PROVIDER=bey
BEY_API_KEY=your_key
```

`BEY_GROQ_API_ID` is optional. If it is empty, the avatar uses Beyond Presence's default model. Longer calls need a paid Beyond Presence plan and higher `VIDEO_*` values.

## Tests

```powershell
pytest -q
```

## What I would build next

- Voice answers in text mode
- Progress tracking across several interviews
- Difficulty levels and coding questions
- Email verification and password reset

## Privacy and limitations

- Resume PDFs are processed in memory and the files are not saved.
- Groq and Beyond Presence process interview data. Deleting an interview here does not delete their copies.
- Interviews become eligible for automatic deletion after 7 days.
- Email verification and password reset are not available yet.
- The live demo runs on free hosting, so saved accounts and interviews may be erased when the backend restarts.
- Live demo interviews use the owner's provider quotas and may sometimes be unavailable.
- Scores are AI-generated practice feedback, not hiring decisions.
