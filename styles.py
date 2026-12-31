"""Animated CSS, theme tokens, and animated SVG logo for RoboMentor v11."""

ANIMATED_LOGO_SVG = """
<div class="rm-logo-wrap">
  <svg class="rm-logo-svg" width="54" height="54" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="rmGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#4C8DFF"/>
        <stop offset="50%" stop-color="#8B6CFF"/>
        <stop offset="100%" stop-color="#12B5A6"/>
      </linearGradient>
    </defs>
    <circle class="rm-orbit" cx="50" cy="50" r="44" stroke="url(#rmGrad)" stroke-width="2.5" stroke-dasharray="18 10 6 10" stroke-linecap="round"/>
    <rect x="24" y="28" width="52" height="44" rx="14" fill="#101828" stroke="url(#rmGrad)" stroke-width="3"/>
    <line x1="50" y1="28" x2="50" y2="16" stroke="#8B6CFF" stroke-width="3" stroke-linecap="round"/>
    <circle class="rm-pulse-dot" cx="50" cy="14" r="4.5" fill="#12B5A6"/>
    <rect x="32" y="40" width="36" height="16" rx="8" fill="#0B1220" stroke="rgba(76,141,255,0.45)" stroke-width="1.5"/>
    <circle class="rm-eye" cx="42" cy="48" r="4.2" fill="#4C8DFF"/>
    <circle class="rm-eye" cx="58" cy="48" r="4.2" fill="#12B5A6"/>
    <path d="M41 62 Q50 67 59 62" stroke="url(#rmGrad)" stroke-width="2.8" stroke-linecap="round" fill="none"/>
  </svg>
  <div>
    <div class="rm-brand-title">RoboMentor <span class="rm-ver-pill">v11</span></div>
    <div class="rm-brand-sub">Parts-Aware Build Studio &bull; 3D Sim Lab &bull; Firmware Generator</div>
  </div>
</div>
"""

STUDIO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --rm-bg: #0B1020;
  --rm-surface: rgba(255, 255, 255, 0.045);
  --rm-border: rgba(255, 255, 255, 0.12);
  --rm-blue: #4C8DFF;
  --rm-purple: #8B6CFF;
  --rm-teal: #12B5A6;
  --rm-text: #F2F5FA;
  --rm-muted: #98A2B3;
}

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
  background: radial-gradient(circle at 12% 10%, rgba(76,141,255,0.14), transparent 38%),
              radial-gradient(circle at 88% 15%, rgba(18,181,166,0.12), transparent 36%),
              radial-gradient(circle at 50% 90%, rgba(139,108,255,0.10), transparent 45%),
              var(--rm-bg);
  color: var(--rm-text);
}

@keyframes rmSpin {
  from { transform: rotate(0deg); transform-origin: 50px 50px; }
  to { transform: rotate(360deg); transform-origin: 50px 50px; }
}
@keyframes rmPulse {
  0%, 100% { opacity: 1; transform: scale(1); transform-origin: 50px 14px; }
  50% { opacity: 0.45; transform: scale(1.25); transform-origin: 50px 14px; }
}
@keyframes rmFloat {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-4px); }
}
@keyframes rmBorderSweep {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
@keyframes rmFadeUp {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0px); }
}

.rm-logo-wrap { display: flex; align-items: center; gap: 0.9rem; animation: rmFadeUp 0.55s ease-out; }
.rm-logo-svg { animation: rmFloat 3.6s ease-in-out infinite; flex-shrink: 0; }
.rm-orbit { animation: rmSpin 14s linear infinite; }
.rm-pulse-dot { animation: rmPulse 2s ease-in-out infinite; }
.rm-brand-title {
  font-size: 1.55rem; font-weight: 800; letter-spacing: -0.02em; color: #FFFFFF;
  display: flex; align-items: center; gap: 0.5rem;
}
.rm-ver-pill {
  font-size: 0.68rem; font-weight: 700; letter-spacing: 0.08em; padding: 0.18rem 0.55rem;
  border-radius: 999px;
  background: linear-gradient(90deg, rgba(76,141,255,0.25), rgba(18,181,166,0.25));
  border: 1px solid rgba(76,141,255,0.45); color: #B7D4FF;
}
.rm-brand-sub { font-size: 0.85rem; color: var(--rm-muted); margin-top: 0.1rem; }

.rm-status-pill {
  display: inline-flex; align-items: center; gap: 0.45rem;
  padding: 0.35rem 0.8rem; border-radius: 999px;
  background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.14);
  font-size: 0.78rem; font-weight: 600; color: #E4E7EC;
}
.rm-dot-live { width: 8px; height: 8px; border-radius: 50%; background: #12B5A6; box-shadow: 0 0 10px #12B5A6; }
.rm-dot-demo { width: 8px; height: 8px; border-radius: 50%; background: #F59E0B; box-shadow: 0 0 10px #F59E0B; }

.rm-pitch-box {
  border-radius: 18px; padding: 1.15rem 1.35rem;
  background: linear-gradient(135deg, rgba(76,141,255,0.10), rgba(139,108,255,0.08), rgba(18,181,166,0.08));
  border: 1px solid rgba(255,255,255,0.14); margin: 0.8rem 0 1.2rem 0; animation: rmFadeUp 0.65s ease-out;
}
.rm-pitch-headline { font-size: 1.12rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.28rem; }
.rm-pitch-desc { font-size: 0.9rem; color: #CBD5E1; line-height: 1.48; }

.rm-path-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin: 0.8rem 0 0.6rem 0; }
@media (max-width: 768px) { .rm-path-grid { grid-template-columns: 1fr; } }
.rm-path-card {
  position: relative; border-radius: 20px; padding: 1.35rem 1.4rem;
  background: linear-gradient(145deg, rgba(255,255,255,0.055), rgba(255,255,255,0.015));
  border: 1px solid rgba(255,255,255,0.13); overflow: hidden;
  transition: transform 0.25s ease, box-shadow 0.25s ease; animation: rmFadeUp 0.75s ease-out;
}
.rm-path-card::before {
  content: ""; position: absolute; inset: -1px; border-radius: 21px; padding: 1.2px;
  background: linear-gradient(120deg, #4C8DFF, #8B6CFF, #12B5A6, #4C8DFF);
  background-size: 300% 300%; animation: rmBorderSweep 6s ease infinite;
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor; mask-composite: exclude; opacity: 0.65; pointer-events: none;
}
.rm-path-card:hover { transform: translateY(-6px) scale(1.01); box-shadow: 0 18px 36px rgba(0, 0, 0, 0.40); }
.rm-path-badge {
  display: inline-block; font-size: 0.70rem; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; padding: 0.22rem 0.65rem; border-radius: 999px;
  background: rgba(76, 141, 255, 0.18); color: #9ec2ff; margin-bottom: 0.6rem;
}
.rm-path-badge-teal { background: rgba(18, 181, 166, 0.20); color: #7ee8dc; }
.rm-card-title { font-size: 1.22rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.35rem; }
.rm-card-text { font-size: 0.89rem; color: #CBD5E1; line-height: 1.48; margin-bottom: 0.75rem; }
.rm-chip-row { display: flex; flex-wrap: wrap; gap: 0.4rem; }
.rm-chip {
  font-size: 0.74rem; padding: 0.2rem 0.58rem; border-radius: 8px;
  background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.10); color: #D0D5DD;
}

.rm-vs-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.85rem; margin-top: 0.8rem; }
@media (max-width: 768px) { .rm-vs-grid { grid-template-columns: 1fr; } }
.rm-vs-card {
  border-radius: 14px; padding: 0.95rem 1rem;
  background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.09);
}
.rm-vs-title { font-size: 0.88rem; font-weight: 700; color: #7ee8dc; margin-bottom: 0.25rem; }
.rm-vs-text { font-size: 0.82rem; color: #CBD5E1; line-height: 1.42; }

.rm-suggest-card {
  border-radius: 16px; padding: 1rem 1.15rem; margin-bottom: 0.75rem;
  background: rgba(255,255,255,0.045); border: 1px solid rgba(76,141,255,0.28);
}

@media (prefers-reduced-motion: reduce) {
  .rm-orbit, .rm-pulse-dot, .rm-logo-svg, .rm-path-card::before, .rm-pitch-box, .rm-path-card {
    animation: none !important; transition: none !important;
  }
}
</style>
"""
