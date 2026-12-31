"""RoboMentor v11: Learn by watching a robot, then Build your own."""
import base64
import json
import logging
import os
import random
import requests
import streamlit as st
import streamlit.components.v1 as components
from styles import ANIMATED_LOGO_SVG, STUDIO_CSS
from matcher import match_projects, generate_firmware, build_report_markdown
from lessons import LESSONS, EXTRA, scene_html, cards_html

st.set_page_config(page_title="RoboMentor", page_icon="🤖", layout="wide", initial_sidebar_state="auto")
st.markdown(STUDIO_CSS, unsafe_allow_html=True)
try:  # Streamlit Cloud secrets -> environment variables
    for name in ("GEMINI_API_KEY", "GROQ_API_KEY"):
        if name in st.secrets:
            os.environ[name] = st.secrets[name]
except FileNotFoundError:
    pass

show_html = getattr(st, "iframe", None) or components.html

state = st.session_state
state.setdefault("view", "home")


def ask_ai(prompt, image=None):
    """Try Gemini, then Groq. Raises if neither works."""
    system = ("You are Bolt, a patient robotics mentor. Use simple words and short paragraphs. "
              "Use lists only for steps and parts. Never invent part names or links. "
              f"Student level: {state.get('level', 'Beginner')}. Reply in {state.get('lang', 'English')}.\n\n")
    errors = []
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        try:
            parts = [{"text": system + prompt}]
            if image:
                parts.append({"inline_data": {"mime_type": image.type, "data": base64.b64encode(image.getvalue()).decode()}})
            body = {"contents": [{"parts": parts}],
                    "generationConfig": {"thinkingConfig": {"thinkingLevel": "minimal"}}}
            url = ("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent")
            r = requests.post(url, headers={"x-goog-api-key": key}, timeout=60, json=body)
            if r.status_code == 400:  # model may not accept the speed setting
                body.pop("generationConfig")
                r = requests.post(url, headers={"x-goog-api-key": key}, timeout=60, json=body)
            r.raise_for_status()
            return "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
        except Exception as e:
            errors.append(f"Gemini: {e}")
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if key and not image:
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {key}"}, timeout=60,
                              json={"model": "openai/gpt-oss-120b",
                                    "messages": [{"role": "user", "content": system + prompt}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            errors.append(f"Groq: {e}")
    logging.warning("AI failed: %s", "; ".join(errors) or "no API key")
    raise RuntimeError("AI is busy or no key is set. Please try again.")


def go(view):
    state["view"] = view


def transition(view):
    move = {"home": "scale(.96)", "learn": "translateX(-60px) scale(.9)", "build": "translateX(60px) scale(.9)"}[view]
    st.markdown(f"<style>@keyframes in_{view}{{from{{opacity:0;transform:{move}}}to{{opacity:1;transform:none}}}}"
                f".block-container{{animation:in_{view} .6s cubic-bezier(.2,.8,.2,1)}}</style>", unsafe_allow_html=True)


def home():
    st.markdown(f"<div style='text-align:center'>{ANIMATED_LOGO_SVG}<h1>RoboMentor</h1>"
                "<p>See how a robot works. Then build your own.</p></div>", unsafe_allow_html=True)
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.subheader("🎓 1. Learn")
        st.write("Play with 3D robots, flip flashcards and ask Bolt.")
        st.button("Start learning", on_click=go, args=("learn",), type="primary", use_container_width=True)
    with right, st.container(border=True):
        st.subheader("🛠️ 2. Build")
        st.write("Say what you have or want to make. Get a plan and code.")
        st.button("Start building", on_click=go, args=("build",), use_container_width=True)


def learn():
    st.button("← Home", on_click=go, args=("home",))
    st.header("🎓 Learn")
    name = st.radio("Lesson", list(LESSONS), horizontal=True)
    lesson = LESSONS[name]
    st.write(lesson["intro"])
    show_html(scene_html(lesson["scene"]), height=460)
    st.subheader("Flashcards")
    show_html(cards_html(lesson["cards"]), height=270)
    st.subheader("Quiz")
    questions, project = EXTRA[name]
    for n, (q, options) in enumerate(questions):
        shown = options[:]
        random.Random(q).shuffle(shown)
        pick = st.radio(q, shown, index=None, key=f"quiz_{name}_{n}")
        if pick:
            st.success("Correct") if pick == options[0] else st.error("Not yet. Try the simulation again.")
    question = st.text_input("Still confused? Ask Bolt")
    if st.button("Ask") and question.strip():
        try:
            with st.spinner("Bolt is thinking..."):
                history = state.get("chat", [])[-3:]
                answer = ask_ai(f"Earlier: {history}\nLesson: {name}. Question: {question}")
                state.setdefault("chat", []).append((question, answer))
        except Exception as e:
            st.error(str(e))
    for q, answer in reversed(state.get("chat", [])):
        st.markdown(f"**You:** {q}\n\n{answer}")
    st.button("Build this →", on_click=use_project, args=(project,), type="primary")


def use_project(project):
    clear_plan()
    state["idea"] = project
    state["view"] = "build"


def clear_plan():
    for k in ("plan", "questions", "fix", "step"):
        state.pop(k, None)


SAMPLE = """### Sample: obstacle avoiding car (not verified, check your datasheets)
| Part | Part pin | Board pin |
|---|---|---|
| HC-SR04 | Trig | D9 |
| HC-SR04 | Echo | D10 |
| L298N | IN1 | D4 |
| L298N | IN2 | D5 |
| L298N | IN3 | D6 |
| L298N | IN4 | D7 |

Power the motors from a separate battery and join its ground to the Arduino ground. Test the sensor first, then one motor at a time."""


def wiring_check(plan):
    """Draw the wiring table and flag a board pin used twice."""
    rows = []
    for line in plan.splitlines():
        cells = [c.strip(" *`") for c in line.strip().strip("|").split("|")]
        if line.strip().startswith("|") and len(cells) == 3 and cells[0] != "Part" and set(cells[0]) - set("-: "):
            rows.append(cells)
    if not rows:
        return
    used = {}
    for part, pin, board in rows:
        if board.upper() not in ("GND", "5V", "3V3", "3.3V", "VIN"):
            used.setdefault(board.upper(), []).append(f"{part} {pin}")
    for board, who in used.items():
        if len(who) > 1:
            st.error(f"Check pin {board}: used by {', '.join(who)} (fine only for shared buses such as I2C).")
    text = plan.lower()
    if "esp32" in text and "hc-sr04" in text:
        st.warning("HC-SR04 Echo is 5 V. Use a voltage divider before an ESP32 pin.")
    if "l298n" in text and "9v" in text:
        st.warning("A small 9 V block battery usually cannot run motors well.")
    q = lambda t: json.dumps(t)
    st.graphviz_chart("digraph{rankdir=LR;node[shape=box];" + "".join(
        f"{q(p)}->{q('Board ' + b)}[label={q(n)}];" for p, n, b in rows) + "}")


def make_plan(idea):
    try:
        with st.spinner("Designing your robot..."):
            state["plan"] = ask_ai(
                f"A student wants: {idea}\nExtra answers: {state.get('answers', '')}\n"
                "Give: what it does; parts checklist (owned and missing); a wiring table with exactly the columns "
                "| Part | Part pin | Board pin |; voltage and current warnings; numbered build steps testing each "
                "part alone with test code; then the full code. Say the result is not verified.")
    except Exception as e:
        _, hits, project = match_projects(idea)[0]
        if hits:
            state["plan"] = build_report_markdown(project, generate_firmware(project))
            st.warning("AI is unavailable. Showing a built-in plan instead.")
        else:
            st.error(str(e))


def build():
    st.button("← Home", on_click=go, args=("home",))
    st.header("🛠️ Build")
    st.progress(1.0 if state.get("plan") else 0.5 if state.get("questions") else 0.1, "Idea → Questions → Plan")
    idea = st.text_area("What do you want to make, and what parts do you have?", key="idea", on_change=clear_plan,
                        placeholder="A robot that avoids walls. I have an Arduino Uno and two DC motors.")
    a, b, c = st.columns(3)
    if a.button("Next: ask me questions", type="primary") and idea.strip():
        try:
            state["questions"] = ask_ai(f"A student wants: {idea}\nAsk 3 short questions you need answered. Only the questions.")
        except Exception as e:
            st.error(str(e))
    if b.button("Skip to plan") and idea.strip():
        make_plan(idea)
    if c.button("Show sample (no key)"):
        state["plan"] = SAMPLE
    if state.get("questions") and not state.get("plan"):
        st.markdown(state["questions"])
        st.text_area("Your answers", key="answers")
        if st.button("Make my plan") and idea.strip():
            make_plan(idea)
    if state.get("plan"):
        wiring_check(state["plan"])
        if st.toggle("One step at a time"):
            steps = [p for p in state["plan"].split("\n\n") if p.strip()]
            i = min(state.get("step", 0), len(steps) - 1)
            st.progress((i + 1) / len(steps), f"Part {i + 1} of {len(steps)}")
            st.markdown(steps[i])
            back, nxt = st.columns(2)
            back.button("Back", disabled=i == 0, on_click=state.update, kwargs={"step": i - 1})
            nxt.button("Next", disabled=i == len(steps) - 1, on_click=state.update, kwargs={"step": i + 1})
        else:
            st.markdown(state["plan"])
        photo = st.file_uploader("Photo of your wiring (the AI check is only a guess)", type=["jpg", "png"])
        if photo and st.button("Check photo"):
            try:
                st.markdown(ask_ai(f"Compare this wiring photo with the plan. Say what you cannot see.\n{state['plan']}", photo))
            except Exception:
                st.error("Photo check needs a working Gemini key.")
        st.link_button("Report a wrong answer", "https://github.com/RafeeqShah")
        st.download_button("Download plan", state["plan"], "robomentor_plan.md")
        problem = st.text_area("Stuck? Paste the error or describe what goes wrong")
        if st.button("Help me fix it") and problem.strip():
            try:
                with st.spinner("Checking..."):
                    state["fix"] = ask_ai(f"The plan:\n{state['plan']}\nProblem: {problem}\nGive the likely cause, one test, the fix.")
            except Exception as e:
                st.error(str(e))
        st.markdown(state.get("fix", ""))


def load_progress():
    file = state.get("upload")
    if file:
        try:
            data = json.load(file)
            for k in ("idea", "plan", "chat"):
                if k in data:
                    state[k] = data[k]
        except (ValueError, TypeError):
            st.toast("That file could not be read.")


# keep values when their widgets are not on screen
for k in ("idea", "level", "lang", "answers"):
    if k in state:
        state[k] = state[k]
with st.sidebar:
    st.selectbox("Level", ["Beginner", "Intermediate"], key="level")
    st.selectbox("AI language", ["English", "Urdu", "Roman Urdu"], key="lang")
    st.download_button("Save progress", json.dumps({k: state.get(k) for k in ("idea", "plan", "chat") if state.get(k)}),
                       "robomentor_progress.json")
    st.file_uploader("Resume progress", type="json", key="upload", on_change=load_progress)
    st.caption("Refreshing the page clears unsaved work.")


transition(state["view"])
{"home": home, "learn": learn, "build": build}[state["view"]]()
