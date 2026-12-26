import streamlit as st
from frontend.brand import RIMJHIM_AVATAR_SVG


STYLES = """
<style>
.iq-landing {
  --navy: #102a56;
  --blue: #2563eb;
  --blue-dark: #1d4ed8;
  --blue-light: #eff6ff;
  --paper: #ffffff;
  --soft: #f7faff;
  --ink: #172b4d;
  --muted: #64748b;
  --line: #e2e8f0;
  --green: #16a34a;
  width: 100vw;
  min-height: 100vh;
  margin-left: calc(50% - 50vw);
  overflow-x: clip;
  background: var(--paper);
  color: var(--ink);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  line-height: 1.6;
  scroll-behavior: smooth;
}
.iq-landing * { box-sizing: border-box; }
.iq-landing a { color: inherit; text-decoration: none; }
.iq-landing a:focus-visible, .iq-landing summary:focus-visible {
  outline: 3px solid #93c5fd;
  outline-offset: 3px;
}
.iq-wrap { width: min(1120px, calc(100% - 48px)); margin: 0 auto; }
.iq-section { padding: 88px 0; }
.iq-section-soft { background: var(--soft); }
.iq-eyebrow {
  color: var(--blue);
  font-size: 12px;
  font-weight: 750;
  letter-spacing: .12em;
  text-transform: uppercase;
}
.iq-heading { max-width: 700px; margin: 0 auto 42px; text-align: center; }
.iq-heading h2 {
  margin: 10px 0 12px;
  color: var(--navy);
  font-size: clamp(30px, 4vw, 42px);
  line-height: 1.15;
  letter-spacing: -.035em;
}
.iq-heading p { max-width: 620px; margin: 0 auto; color: var(--muted); font-size: 16px; }
.iq-header {
  position: sticky;
  z-index: 20;
  top: 0;
  border-bottom: 1px solid var(--line);
  background: rgba(255,255,255,.96);
  backdrop-filter: blur(12px);
}
.iq-nav {
  min-height: 72px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}
.iq-brand { display: inline-flex; align-items: center; gap: 10px; color: var(--navy); font-size: 18px; font-weight: 760; }
.iq-mark {
  display: grid;
  width: 34px;
  height: 34px;
  place-items: center;
  border-radius: 10px;
  background: var(--blue-light);
  color: var(--blue);
}
.iq-links { display: flex; align-items: center; gap: 21px; color: #475569; font-size: 13px; font-weight: 600; }
.iq-links a:hover, .iq-footer-links a:hover { color: var(--blue); }
.iq-button {
  display: inline-flex;
  min-height: 46px;
  align-items: center;
  justify-content: center;
  gap: 9px;
  padding: 0 19px;
  border: 1px solid var(--blue);
  border-radius: 8px;
  background: var(--blue);
  color: #fff !important;
  font-size: 14px;
  font-weight: 700;
  transition: background .18s ease, transform .18s ease, box-shadow .18s ease;
}
.iq-button:hover { transform: translateY(-1px); background: var(--blue-dark); box-shadow: 0 8px 18px rgba(37,99,235,.18); }
.iq-button-secondary { background: #fff; color: var(--blue) !important; }
.iq-button-secondary:hover { background: var(--blue-light); }
.iq-hero {
  position: relative;
  padding: 82px 0 74px;
  background: radial-gradient(ellipse at 86% 40%, #eff6ff 0, #fff 50%);
}
.iq-hero-grid { display: grid; grid-template-columns: 1.03fr .97fr; align-items: center; gap: 54px; }
.iq-hero-copy h1 {
  max-width: 610px;
  margin: 18px 0;
  color: var(--navy);
  font-size: clamp(42px, 5.3vw, 62px);
  line-height: 1.04;
  letter-spacing: -.052em;
}
.iq-hero-copy h1 span { color: var(--blue); }
.iq-hero-copy > p { max-width: 565px; margin: 0; color: #52647e; font-size: 17px; line-height: 1.75; }
.iq-actions { display: flex; flex-wrap: wrap; gap: 12px; margin: 26px 0 21px; }
.iq-trust { display: flex; flex-wrap: wrap; gap: 9px 18px; color: var(--muted); font-size: 12px; }
.iq-trust span { display: inline-flex; align-items: center; gap: 6px; }
.iq-check { color: var(--green); font-weight: 800; }
.iq-preview {
  position: relative;
  padding: 18px;
  border: 1px solid #dbe5f3;
  border-radius: 16px;
  background: rgba(255,255,255,.96);
  box-shadow: 0 26px 70px rgba(16,42,86,.12);
}
.iq-preview-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 2px 2px 14px; }
.iq-preview-top strong { color: var(--navy); font-size: 14px; }
.iq-preview-label { color: var(--muted); font-size: 9px; font-weight: 750; letter-spacing: .08em; }
.iq-live {
  padding: 5px 8px;
  border: 1px solid #dbeafe;
  border-radius: 5px;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 9px;
  font-weight: 750;
  letter-spacing: .04em;
}
.iq-call {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.iq-avatar {
  min-height: 184px;
  display: grid;
  place-items: center;
  overflow: hidden;
  border-radius: 10px;
  background: linear-gradient(145deg, #dbeafe, #eff6ff 60%, #dce8f8);
}
.iq-avatar svg { width: 122px; height: 142px; }
.iq-chat-preview { padding: 13px; border: 1px solid var(--line); border-radius: 10px; background: #fff; }
.iq-chat-preview .iq-mini-label { color: var(--blue); font-size: 9px; font-weight: 750; letter-spacing: .08em; }
.iq-chat-preview p { margin: 8px 0 12px; color: var(--ink); font-size: 12px; line-height: 1.5; }
.iq-response { padding: 9px; border-radius: 7px; background: #f1f5f9; color: #52647e; font-size: 10px; line-height: 1.5; }
.iq-progress-row { display: flex; align-items: center; justify-content: space-between; margin: 14px 0 7px; color: var(--muted); font-size: 10px; }
.iq-progress { height: 5px; overflow: hidden; border-radius: 6px; background: #e8eef7; }
.iq-progress span { display: block; width: 25%; height: 100%; border-radius: inherit; background: var(--blue); }
.iq-report-mini { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 7px; margin-top: 12px; }
.iq-report-mini div { padding: 9px 8px; border: 1px solid var(--line); border-radius: 7px; }
.iq-report-mini strong { display: block; color: var(--navy); font-size: 10px; }
.iq-report-mini span { color: var(--muted); font-size: 9px; }
.iq-disclaimer { margin: 10px 0 0; color: #7b8ba3; font-size: 9px; text-align: right; }
.iq-values { padding: 24px 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); background: #fff; }
.iq-values-title { margin: 0 0 16px; color: var(--navy); font-size: 13px; font-weight: 700; text-align: center; }
.iq-value-row { display: grid; grid-template-columns: repeat(4, 1fr); }
.iq-value { display: flex; align-items: center; justify-content: center; gap: 10px; padding: 8px 14px; color: #435570; font-size: 12px; font-weight: 650; }
.iq-value + .iq-value { border-left: 1px solid var(--line); }
.iq-icon { width: 20px; height: 20px; flex: 0 0 auto; color: var(--blue); }
.iq-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; position: relative; }
.iq-step { position: relative; padding: 22px 18px; border: 1px solid var(--line); border-radius: 11px; background: #fff; }
.iq-step-number { display: flex; width: 34px; height: 34px; align-items: center; justify-content: center; margin-bottom: 17px; border-radius: 8px; background: var(--blue-light); color: var(--blue); font-size: 12px; font-weight: 800; }
.iq-step h3, .iq-benefit h3 { margin: 0 0 8px; color: var(--navy); font-size: 16px; line-height: 1.35; }
.iq-step p, .iq-benefit p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.7; }
.iq-mode-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.iq-mode {
  padding: 27px;
  border: 1px solid #dce7f6;
  border-radius: 13px;
  background: linear-gradient(140deg, #f3f8ff, #fff 72%);
}
.iq-mode-tag { color: var(--blue); font-size: 10px; font-weight: 800; letter-spacing: .12em; }
.iq-mode h3 { max-width: 400px; margin: 9px 0; color: var(--navy); font-size: 25px; line-height: 1.2; letter-spacing: -.025em; }
.iq-mode > p { min-height: 52px; margin: 0; color: var(--muted); font-size: 13px; }
.iq-mode ul { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 12px; margin: 18px 0; padding: 0; list-style: none; color: #435570; font-size: 12px; }
.iq-mode li::before { content: "✓"; margin-right: 7px; color: var(--green); font-weight: 800; }
.iq-mode-visual { min-height: 130px; display: flex; align-items: center; justify-content: center; gap: 12px; padding: 14px; border: 1px solid #e1eaf5; border-radius: 9px; background: rgba(255,255,255,.8); }
.iq-mode-avatar { display: grid; width: 74px; height: 74px; place-items: center; border-radius: 50%; background: #dbeafe; color: var(--blue); }
.iq-mode-avatar svg { width: 36px; height: 36px; }
.iq-mode-message { max-width: 260px; padding: 11px 13px; border-radius: 8px; background: #f1f5f9; color: #435570; font-size: 11px; line-height: 1.55; }
.iq-chat-visual { width: 100%; max-width: 390px; padding: 10px; }
.iq-bubble { width: fit-content; max-width: 85%; margin: 5px 0; padding: 8px 11px; border-radius: 8px; font-size: 10px; }
.iq-bubble-ai { background: #eff6ff; color: var(--navy); }
.iq-bubble-user { margin-left: auto; background: var(--blue); color: #fff; }
.iq-mode-footnote { margin: 11px 0 0 !important; color: #718198 !important; font-size: 10px !important; }
.iq-score-layout { display: grid; grid-template-columns: .78fr 1.22fr; gap: 20px; align-items: start; }
.iq-score-main, .iq-answer-list, .iq-improve {
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 8px 24px rgba(16,42,86,.04);
}
.iq-score-main { padding: 23px; }
.iq-preview-tag { display: inline-flex; padding: 4px 8px; border-radius: 5px; background: #eff6ff; color: #1d4ed8; font-size: 9px; font-weight: 800; letter-spacing: .07em; text-transform: uppercase; }
.iq-score-number { margin: 17px 0 2px; color: var(--navy); font-size: 48px; font-weight: 800; letter-spacing: -.05em; line-height: 1; }
.iq-score-number span { color: #7890ae; font-size: 18px; font-weight: 600; letter-spacing: 0; }
.iq-score-main h3 { margin: 22px 0 12px; color: var(--navy); font-size: 14px; }
.iq-scorebar { margin: 12px 0; }
.iq-scorebar-top { display: flex; justify-content: space-between; margin-bottom: 5px; color: #51637d; font-size: 10px; }
.iq-scorebar .iq-progress span { background: #3b82f6; }
.iq-answer-list { padding: 20px; }
.iq-answer-list h3 { margin: 0 0 12px; color: var(--navy); font-size: 15px; }
.iq-answer { padding: 12px 0; border-top: 1px solid #edf1f6; }
.iq-answer strong { display: block; color: #334865; font-size: 11px; }
.iq-answer p { margin: 5px 0 0; color: var(--muted); font-size: 11px; line-height: 1.6; }
.iq-report-note { grid-column: 1 / -1; margin: -4px 0 0; color: #718198; font-size: 11px; text-align: center; }
.iq-benefits { display: grid; grid-template-columns: repeat(3, 1fr); gap: 17px; }
.iq-benefit { padding: 23px; border: 1px solid var(--line); border-radius: 11px; background: #fff; box-shadow: 0 8px 22px rgba(16,42,86,.04); }
.iq-benefit-icon { display: grid; width: 38px; height: 38px; place-items: center; margin-bottom: 15px; border-radius: 9px; background: var(--blue-light); color: var(--blue); }
.iq-benefit-icon svg { width: 20px; height: 20px; }
.iq-faq { max-width: 780px; margin: 0 auto; border-top: 1px solid var(--line); }
.iq-faq details { border-bottom: 1px solid var(--line); }
.iq-faq summary { position: relative; padding: 18px 34px 18px 0; color: var(--navy); font-size: 14px; font-weight: 700; cursor: pointer; list-style: none; }
.iq-faq summary::-webkit-details-marker { display: none; }
.iq-faq summary::after { content: "+"; position: absolute; top: 13px; right: 2px; color: var(--blue); font-size: 22px; font-weight: 400; }
.iq-faq details[open] summary::after { content: "−"; }
.iq-faq details p { margin: -4px 34px 18px 0; color: var(--muted); font-size: 13px; line-height: 1.75; }
.iq-cta {
  padding: 70px 0;
  background: radial-gradient(ellipse at 82% 0%, rgba(37,99,235,.32), transparent 40%), var(--navy);
  color: #fff;
  text-align: center;
}
.iq-cta h2 { max-width: 680px; margin: 0 auto 14px; font-size: clamp(30px, 4vw, 44px); line-height: 1.12; letter-spacing: -.035em; }
.iq-cta p { max-width: 610px; margin: 0 auto 24px; color: #d2def0; font-size: 15px; }
.iq-cta .iq-button { border-color: #fff; background: #fff; color: var(--blue) !important; }
.iq-cta-small { display: block; margin-top: 13px; color: #c1d1e8; font-size: 12px; }
.iq-footer { padding: 30px 0 20px; background: #fff; }
.iq-footer-top { display: flex; align-items: center; justify-content: space-between; gap: 22px; padding-bottom: 22px; }
.iq-footer-brand p { margin: 7px 0 0; color: var(--muted); font-size: 12px; }
.iq-footer-links { display: flex; flex-wrap: wrap; gap: 20px; color: #52647e; font-size: 12px; font-weight: 600; }
.iq-footer-bottom { padding-top: 15px; border-top: 1px solid var(--line); color: #8492a6; font-size: 11px; text-align: center; }
@media (max-width: 850px) {
  .iq-links { gap: 14px; }
  .iq-hero-grid { grid-template-columns: 1fr; gap: 34px; }
  .iq-hero-copy { max-width: 700px; }
  .iq-preview { max-width: 650px; }
  .iq-steps { grid-template-columns: 1fr 1fr; }
  .iq-benefits { grid-template-columns: 1fr; }
}
@media (max-width: 620px) {
  .iq-wrap { width: min(100% - 32px, 520px); }
  .iq-section { padding: 62px 0; }
  .iq-nav { min-height: 64px; flex-wrap: wrap; padding: 12px 0; }
  .iq-links { order: 3; width: 100%; justify-content: space-between; gap: 8px; overflow-x: auto; padding: 3px 0; font-size: 11px; }
  .iq-nav > .iq-button { min-height: 40px; padding: 0 11px; font-size: 12px; }
  .iq-hero { padding: 54px 0 50px; }
  .iq-hero-copy h1 { font-size: 43px; }
  .iq-hero-copy > p { font-size: 15px; }
  .iq-actions { display: grid; }
  .iq-actions .iq-button { width: 100%; }
  .iq-call { grid-template-columns: 1fr; }
  .iq-avatar { min-height: 155px; }
  .iq-value-row { grid-template-columns: 1fr 1fr; gap: 2px 0; }
  .iq-value { justify-content: flex-start; padding: 9px 6px; font-size: 11px; }
  .iq-value + .iq-value { border-left: 0; }
  .iq-steps, .iq-mode-grid, .iq-score-layout { grid-template-columns: 1fr; }
  .iq-mode { padding: 21px; }
  .iq-mode h3 { font-size: 22px; }
  .iq-mode > p { min-height: 0; }
  .iq-report-note { grid-column: auto; }
  .iq-footer-top { align-items: flex-start; flex-direction: column; }
  .iq-footer-links { gap: 13px; }
}
@media (prefers-reduced-motion: reduce) {
  .iq-landing { scroll-behavior: auto; }
  .iq-landing *, .iq-landing *::before, .iq-landing *::after { transition-duration: .01ms !important; }
}
</style>
"""

HEADER = """
<header class="iq-header">
  <div class="iq-wrap iq-nav">
    <a class="iq-brand" href="#top" aria-label="InterviewIQ home">
      <span class="iq-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H6l-3 2v-6a7.5 7.5 0 1 1 17-3.5Z"/>
          <path d="m8.5 11.8 2.2 2.1 4.8-5"/>
        </svg>
      </span>
      <span>InterviewIQ</span>
    </a>
    <nav class="iq-links" aria-label="Main navigation">
      <a href="#how-it-works">How It Works</a>
      <a href="#features">Features</a>
      <a href="#results">Your Results</a>
      <a href="#faq">FAQ</a>
      <a href="?view=demo">Try Demo</a>
    </nav>
    <a class="iq-button iq-button-secondary" href="?view=login">Sign in</a>
    <a class="iq-button" href="?view=signup">Create account</a>
  </div>
</header>
"""

HERO = """
<main id="top">
<section class="iq-hero">
  <div class="iq-wrap iq-hero-grid">
    <div class="iq-hero-copy">
      <div class="iq-eyebrow">AI-powered interview preparation</div>
      <h1>Walk Into Your Next Interview <span>With Confidence.</span></h1>
      <p>Your resume tells your story. Practise explaining it with a personalised mock interview, get thoughtful feedback on your answers, and see clear ways to improve.</p>
      <div class="iq-actions">
        <a class="iq-button" href="?view=signup">Start Your Free Interview <span aria-hidden="true">→</span></a>
        <a class="iq-button iq-button-secondary" href="#how-it-works">Explore How It Works</a>
        <a class="iq-button iq-button-secondary" href="?view=demo">Try Demo</a>
      </div>
      <div class="iq-trust">
        <span><b class="iq-check">✓</b> Text or video practice</span>
        <span><b class="iq-check">✓</b> Questions informed by your resume</span>
        <span><b class="iq-check">✓</b> Feedback on each answer</span>
      </div>
    </div>
    <div class="iq-preview" aria-label="Illustrative product preview, not a live interview">
      <div class="iq-preview-top">
        <div><strong>Rimjhim · AI Interviewer</strong><div class="iq-preview-label">PRODUCT PREVIEW · NOT A LIVE SESSION</div></div>
        <span class="iq-live">TEXT PRACTICE</span>
      </div>
      <div class="iq-call">
        <div class="iq-avatar" aria-hidden="true">
          {{RIMJHIM_AVATAR}}
        </div>
        <div class="iq-chat-preview">
          <div class="iq-mini-label">RIMJHIM · SAMPLE QUESTION</div>
          <p>Can you explain a machine learning project you worked on and the challenges you faced?</p>
          <div class="iq-response">I built a model to forecast demand. The hardest part was choosing how to handle missing values without distorting the results...</div>
          <div class="iq-progress-row"><span>Illustrative progress</span><strong>Question 3 of 12</strong></div>
          <div class="iq-progress"><span></span></div>
        </div>
      </div>
      <div class="iq-report-mini">
        <div><strong>Role knowledge</strong><span>Category rating</span></div>
        <div><strong>Communication</strong><span>Category rating</span></div>
        <div><strong>Problem solving</strong><span>Answer feedback</span></div>
      </div>
      <p class="iq-disclaimer">Illustrative interface only; no real candidate data or score shown.</p>
    </div>
  </div>
</section>
"""
HERO = HERO.replace("{{RIMJHIM_AVATAR}}", RIMJHIM_AVATAR_SVG)

VALUE_STRIP = """
<section class="iq-values" aria-label="Interview practice benefits">
  <div class="iq-wrap">
    <p class="iq-values-title">More than a list of interview questions.</p>
    <div class="iq-value-row">
      <div class="iq-value"><svg class="iq-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 4h10l4 4v12H5z"/><path d="M14 4v5h5M8 13h8M8 17h6"/></svg>Resume-aware questions</div>
      <div class="iq-value"><svg class="iq-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 5h16v12H9l-5 4z"/><path d="M8 9h8M8 13h5"/></svg>One question at a time</div>
      <div class="iq-value"><svg class="iq-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 19V5m0 14h17"/><path d="m7 15 4-4 3 2 6-7"/></svg>Answer-by-answer feedback</div>
      <div class="iq-value"><svg class="iq-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3 4 7v5c0 5 3.5 8 8 9 4.5-1 8-4 8-9V7z"/><path d="m9 12 2 2 4-4"/></svg>Practice-first, not hiring</div>
    </div>
  </div>
</section>
"""

HOW_IT_WORKS = """
<section class="iq-section" id="how-it-works">
  <div class="iq-wrap">
    <div class="iq-heading">
      <div class="iq-eyebrow">A clear, focused process</div>
      <h2>From resume to interview feedback.</h2>
      <p>Understand what the AI sees, practise in your preferred format, and leave with specific feedback to work on.</p>
    </div>
    <div class="iq-steps">
      <article class="iq-step"><div class="iq-step-number">01</div><h3>Tell Us About Yourself</h3><p>Enter your name and the role you are preparing for. An optional job description can help focus the questions.</p></article>
      <article class="iq-step"><div class="iq-step-number">02</div><h3>Upload Your Resume</h3><p>Upload a text-based PDF. The AI extracts a profile of your experience, projects, education and skills.</p></article>
      <article class="iq-step"><div class="iq-step-number">03</div><h3>Meet Your AI Interviewer</h3><p>Choose text or video. Current defaults allow up to 30 minutes for text or a 3-minute video session.</p></article>
      <article class="iq-step"><div class="iq-step-number">04</div><h3>Get Your Scorecard</h3><p>Review your overall and category scores, question-by-question feedback, strengths and areas to improve.</p></article>
    </div>
  </div>
</section>
"""

MODES = """
<section class="iq-section iq-section-soft" id="features">
  <div class="iq-wrap">
    <div class="iq-heading">
      <div class="iq-eyebrow">Choose your format</div>
      <h2>Practise your way.</h2>
      <p>Both modes use your interview plan. Video availability depends on the Beyond Presence configuration and plan.</p>
    </div>
    <div class="iq-mode-grid">
      <article class="iq-mode">
        <div class="iq-mode-tag">VIDEO INTERVIEW</div>
        <h3>Face-to-face practice. Without the pressure.</h3>
        <p>When real video is configured, meet an AI interviewer through a Beyond Presence avatar.</p>
        <ul><li>AI avatar interviewer</li><li>Spoken interaction</li><li>Role-based questions</li><li>Short video format by default</li></ul>
        <div class="iq-mode-visual">
          <div class="iq-mode-avatar" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0M19 8v4a7 7 0 0 1-14 0V8"/></svg></div>
          <div class="iq-mode-message">Video practice preview<br><span style="color:#64748b">A real avatar call requires a working provider setup.</span></div>
        </div>
        <p class="iq-mode-footnote">The default configuration is 3 questions and up to 3 minutes. Text fallback is available if video cannot start.</p>
      </article>
      <article class="iq-mode">
        <div class="iq-mode-tag">TEXT INTERVIEW</div>
        <h3>Think clearly. Answer confidently.</h3>
        <p>Have a structured chat with the interviewer and take time to compose your answers.</p>
        <ul><li>Conversational chat</li><li>One question at a time</li><li>Resume-aware questions</li><li>Detailed answer evaluation</li></ul>
        <div class="iq-mode-visual">
          <div class="iq-chat-visual">
            <div class="iq-bubble iq-bubble-ai">Tell me about a project where you solved a difficult problem.</div>
            <div class="iq-bubble iq-bubble-user">I’ll describe the goal, the trade-off I considered, and the result.</div>
          </div>
        </div>
        <p class="iq-mode-footnote">Current defaults are 12 questions, up to 5 follow-ups, and a 30-minute maximum.</p>
      </article>
    </div>
  </div>
</section>
"""

RESULTS = """
<section class="iq-section" id="results">
  <div class="iq-wrap">
    <div class="iq-heading">
      <div class="iq-eyebrow">Clear, criterion-based feedback</div>
      <h2>Don't just finish an interview. Learn from it.</h2>
      <p>See what worked, what was missing, and a stronger way to approach each answer.</p>
    </div>
    <div class="iq-score-layout">
      <article class="iq-score-main">
        <span class="iq-preview-tag">Illustrative preview</span>
        <div class="iq-score-number">78<span> / 100</span></div>
        <div style="color:#64748b;font-size:11px">Example score only · not a real candidate assessment</div>
        <h3>Category scores</h3>
        <div class="iq-scorebar"><div class="iq-scorebar-top"><span>Role knowledge</span><strong>8.0 / 10</strong></div><div class="iq-progress"><span style="width:80%"></span></div></div>
        <div class="iq-scorebar"><div class="iq-scorebar-top"><span>Relevance</span><strong>8.0 / 10</strong></div><div class="iq-progress"><span style="width:80%"></span></div></div>
        <div class="iq-scorebar"><div class="iq-scorebar-top"><span>Evidence and depth</span><strong>7.0 / 10</strong></div><div class="iq-progress"><span style="width:70%"></span></div></div>
        <div class="iq-scorebar"><div class="iq-scorebar-top"><span>Communication</span><strong>8.0 / 10</strong></div><div class="iq-progress"><span style="width:80%"></span></div></div>
      </article>
      <article class="iq-answer-list">
        <h3>Answer-by-answer feedback</h3>
        <div class="iq-answer"><strong>01 · Explain supervised and unsupervised learning.</strong><p>Good conceptual understanding. Strengthen your answer with practical examples.</p></div>
        <div class="iq-answer"><strong>02 · How would you handle missing values?</strong><p>Good approach. Explain how your choice depends on why the data is missing.</p></div>
        <div class="iq-answer"><strong>03 · Describe a machine learning project you built.</strong><p>Add measurable outcomes and explain how you evaluated the model.</p></div>
        <div class="iq-answer"><strong>Strengths and improvements</strong><p>The actual report also summarizes three strengths and three areas for improvement.</p></div>
      </article>
      <p class="iq-report-note">This illustrative preview shows the types of feedback in the current report. Scores are AI-generated practice feedback, not hiring decisions.</p>
    </div>
  </div>
</section>
"""

WHY = """
<section class="iq-section iq-section-soft">
  <div class="iq-wrap">
    <div class="iq-heading">
      <div class="iq-eyebrow">Made for useful practice</div>
      <h2>Knowing your skills isn't the same as demonstrating them.</h2>
    </div>
    <div class="iq-benefits">
      <article class="iq-benefit"><div class="iq-benefit-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 4h10l4 4v12H5z"/><path d="M14 4v5h5M8 13h8M8 17h6"/></svg></div><h3>Questions informed by your resume</h3><p>Practise with questions based on the profile extracted from your projects, experience and skills.</p></article>
      <article class="iq-benefit"><div class="iq-benefit-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 5h16v12H9l-5 4z"/><path d="M8 9h8M8 13h5"/></svg></div><h3>Feedback beyond a number</h3><p>See what worked, what was missing and a stronger approach for each answered question.</p></article>
      <article class="iq-benefit"><div class="iq-benefit-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3 4 7v5c0 5 3.5 8 8 9 4.5-1 8-4 8-9V7z"/><path d="m9 12 2 2 4-4"/></svg></div><h3>Practice, not judgement</h3><p>Your score is a practice aid. It is not a hiring decision, candidate ranking or promise of interview success.</p></article>
    </div>
  </div>
</section>
"""

FAQ = """
<section class="iq-section" id="faq">
  <div class="iq-wrap">
    <div class="iq-heading"><div class="iq-eyebrow">Questions, answered</div><h2>Frequently asked questions</h2></div>
    <div class="iq-faq">
      <details><summary>What is InterviewIQ?</summary><p>InterviewIQ is an AI-powered mock interview app that uses a candidate's resume and target role to prepare practice questions and feedback.</p></details>
      <details><summary>How long does an interview take?</summary><p>With the current defaults, text mode allows up to 30 minutes. Short video mode allows up to 3 minutes. Actual interviews may finish sooner.</p></details>
      <details><summary>Can I choose video or text?</summary><p>Yes. Text practice is available in the app. Video requires Beyond Presence to be configured and available; if video cannot start, the app offers text mode.</p></details>
      <details><summary>Do I need to upload my resume?</summary><p>Yes. The app accepts a text-based PDF and uses extracted information to prepare a profile and personalize questions.</p></details>
      <details><summary>What will I receive after the interview?</summary><p>The current report includes an overall score when enough questions were asked, four category ratings, feedback for each question, three strengths and three improvement areas, plus a practice-feedback notice.</p></details>
      <details><summary>Does the score determine whether I will get hired?</summary><p>No. It is AI-generated practice feedback. It is not a hiring decision, candidate ranking or guarantee of interview performance.</p></details>
      <details><summary>Is my resume stored?</summary><p>The uploaded PDF is processed in memory and is not saved as a file by the app. The extracted profile, candidate details, account email, password hash, messages and report are stored in the local SQLite database. The app removes interview records older than seven days when the backend starts. Groq and, for video, Beyond Presence also process relevant data; deleting local data may not remove copies held by those providers.</p></details>
      <details><summary>Does the report recommend missing skills or a project to build?</summary><p>Not currently. The current report provides scores, answer feedback, strengths and improvement areas; it does not generate a missing-skills list or project recommendation.</p></details>
    </div>
  </div>
</section>
"""

FOOTER = """
<section class="iq-cta">
  <div class="iq-wrap">
    <h2>Your next interview starts with one practice session.</h2>
    <p>Upload your resume, meet your AI interviewer, and discover clear ways to improve your answers.</p>
    <a class="iq-button" href="?view=signup">Create your account <span aria-hidden="true">→</span></a>
    <span class="iq-cta-small">Already registered? <a href="?view=login" style="color:#fff;text-decoration:underline">Sign in</a> · Prefer to look around? <a href="?view=demo" style="color:#fff;text-decoration:underline">Try the live demo</a></span>
  </div>
</section>
<footer class="iq-footer">
  <div class="iq-wrap">
    <div class="iq-footer-top">
      <div class="iq-footer-brand">
        <a class="iq-brand" href="#top">
          <span class="iq-mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H6l-3 2v-6a7.5 7.5 0 1 1 17-3.5Z"/><path d="m8.5 11.8 2.2 2.1 4.8-5"/></svg></span>
          <span>InterviewIQ</span>
        </a>
        <p>Smarter interview preparation, powered by AI.</p>
      </div>
      <nav class="iq-footer-links" aria-label="Footer navigation">
        <a href="#how-it-works">How It Works</a><a href="#features">Features</a><a href="#faq">FAQ</a><a href="?view=login">Sign in</a><a href="?view=signup">Create account</a><a href="?view=demo">Try demo</a>
      </nav>
    </div>
    <div class="iq-footer-bottom">© 2026 InterviewIQ. Built to help candidates prepare better.</div>
  </div>
</footer>
</main>
"""


def render_landing_page() -> None:
    page = (
        '<div class="iq-landing">'
        + STYLES
        + HEADER
        + HERO
        + VALUE_STRIP
        + HOW_IT_WORKS
        + MODES
        + RESULTS
        + WHY
        + FAQ
        + FOOTER
        + "</div>"
    )
    st.html(page)
