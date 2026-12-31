<p align="center"><img src="assets/banner.svg" alt="RoboMentor: Learn it, then build it" width="100%"></p>

# 🤖 RoboMentor

**An AI-powered robotics learning and build companion for beginners.**
*Learn it, then build it.*

## What is it?
New students often don't know where to start in robotics. RoboMentor first shows how a robot works, then helps you turn your own idea into a build plan.

## Features
**Learn**
- Five 3D lessons: sense-think-act, robot arm, PID balance, motors and gears, line follower
- Flashcards, short quizzes and an AI mentor, Bolt

**Build**
- Follow-up questions, then a plan with parts, wiring and code
- Wiring diagram and repeated-pin warning
- Wiring photo check (needs Gemini)
- Sample plan that works without an API key

**Also:** Beginner or Intermediate level; English, Urdu or Roman Urdu answers; save and resume.

## Screenshots
![Home screen](assets/home.png)

### 3D lessons
<table>
<tr><td width="50%"><img src="assets/car.png" alt="Sense, think, act"><br><b>Sense, think, act</b><br>Move the wall and see the car decide whether to drive or stop.</td><td width="50%"><img src="assets/arm.png" alt="Robot arm"><br><b>Robot arm</b><br>Turn each joint and watch where the hand goes.</td></tr>
<tr><td width="50%"><img src="assets/pid.png" alt="PID balance"><br><b>PID balance</b><br>Tune P, I and D while a ball tries to settle.</td><td width="50%"><img src="assets/gears.png" alt="Motors and gears"><br><b>Motors and gears</b><br>See the trade between speed and torque.</td></tr>
<tr><td width="50%"><img src="assets/line.png" alt="Line follower"><br><b>Line follower</b><br>Change the steering gain and watch the path.</td><td width="50%"><img src="assets/quiz.png" alt="Flashcards and quiz"><br><b>Flashcards and quiz</b><br>Check what you understood.</td></tr>
</table>

### Wiring diagram
From the built-in sample plan (obstacle avoiding car).

<img src="assets/wiring.png" alt="Wiring diagram" width="320">

## Built with
Python, Streamlit, Three.js, Gemini and Groq.

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```
Set `GEMINI_API_KEY` or `GROQ_API_KEY` as an environment variable or a Streamlit secret. Never commit your keys.

## Limitations
- AI wiring and code are **not verified**. Check datasheets before connecting power.
- Safety checks cover only a few cases.
- The simulations are teaching models, not exact physics.

## Author
**Sayyed Muhammad Rafeeq Shah**, Mechanical Engineer
HEC-NCEAC & PEC Generative and Agentic AI Training (Pak Angels, ASPIRE Pakistan)
