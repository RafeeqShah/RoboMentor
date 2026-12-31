"""Offline-first Parts Inventory Matcher, Project Recommender & Firmware Generator."""

PROJECT_CATALOG = [
    {
        "id": "esp32_stepper_axis",
        "title": "ESP32 Single/Multi-Axis Linear Slider or CNC Stage",
        "keywords": ["esp32", "stepper", "nema", "a4988", "drv8825"],
        "level": "Beginner-Intermediate",
        "summary": "Drive NEMA stepper motors smoothly with acceleration control for camera sliders, automated feeders, or mini-CNC axes.",
        "mcu": "ESP32 (3.3V)",
        "voltage": "12V Motor Supply + 5V/USB Logic",
        "driver": "A4988 / DRV8825 Stepper Driver",
        "bom": ["ESP32 DevKit", "A4988 Stepper Driver(s)", "NEMA 17 Stepper Motor(s)", "12V 2A Power Supply", "100uF Decoupling Capacitor (VMOT-GND)"],
        "safety": [
            "Connect **VDD** on A4988 to **3.3V** (NOT 5V) so logic matches ESP32.",
            "Always add a **100uF capacitor** across VMOT and GND to protect the driver from voltage spikes.",
            "Never disconnect the stepper motor while powered — it can destroy the A4988 immediately.",
        ],
        "firmware_type": "arduino_stepper",
        "learn_topics": ["Step/Dir Pulses & Microstepping", "Current Limit (Vref) Tuning", "Acceleration Profiles"],
    },
    {
        "id": "esp32_rover",
        "title": "ESP32 Obstacle-Avoiding 2WD Rover",
        "keywords": ["esp32", "hc-sr04", "ultrasonic", "l298n", "tb6612", "motor", "rover", "dc"],
        "level": "Beginner",
        "summary": "A classic autonomous robot car that scans ahead with ultrasonic sensing and steers around obstacles.",
        "mcu": "ESP32 (3.3V)",
        "voltage": "7.4V Li-ion (2S 18650)",
        "driver": "TB6612FNG / L298N Motor Driver",
        "bom": ["ESP32 DevKit", "TB6612FNG or L298N Driver", "2x TT Gear Motors", "HC-SR04 Ultrasonic Sensor", "2S 18650 Battery Pack"],
        "safety": [
            "HC-SR04 **Echo** outputs **5V**, while ESP32 GPIOs are **3.3V only**. Add a 1kΩ / 2kΩ voltage divider!",
            "Power motors from the external battery pack, never the ESP32 5V pin. Share a **common GND**.",
        ],
        "firmware_type": "arduino_rover",
        "learn_topics": ["PWM Speed Control", "Ultrasonic Distance Timing", "State-Machine Obstacle Avoidance"],
    },
    {
        "id": "arduino_arm",
        "title": "2-DOF / 3-DOF Planar Servo Robotic Arm",
        "keywords": ["arduino", "uno", "nano", "servo", "mg996r", "sg90", "arm", "pca9685"],
        "level": "Beginner-Intermediate",
        "summary": "Pick-and-place desktop arm controlled by joint angles using smooth forward kinematics.",
        "mcu": "Arduino Uno (5V)",
        "voltage": "6V External Regulated Supply",
        "driver": "External 6V Rail / PCA9685 Servo Board",
        "bom": ["Arduino Uno R3", "2–3x MG996R or SG90 Servos", "6V 3A External Supply", "Jumper Wires & Brackets"],
        "safety": [
            "Power high-torque servos from a **dedicated 5–6V supply**, not Arduino's onboard 5V pin.",
            "Always tie the external supply **GND** to Arduino **GND**.",
        ],
        "firmware_type": "arduino_arm",
        "learn_topics": ["Servo PWM Timing", "Forward Kinematics (X/Y/Z)", "Joint Limits & Safe Home Pose"],
    },
]


def match_projects(user_text: str):
    """Score catalog projects against dictated/typed parts text (works 100% offline)."""
    text = (user_text or "").lower()
    scored = []
    for proj in PROJECT_CATALOG:
        hits = [kw for kw in proj["keywords"] if kw in text]
        scored.append((len(hits), hits, proj))
    scored.sort(key=lambda x: x[0], reverse=True)
    matches = [s for s in scored if s[0] > 0]
    return matches if matches else [(0, [], p) for p in PROJECT_CATALOG]


def generate_firmware(project: dict) -> str:
    ft = project.get("firmware_type", "")
    if ft == "arduino_stepper":
        return """// RoboMentor Studio v9 — Starter Firmware: ESP32 + A4988 Stepper
// Wiring: STEP -> GPIO 18 | DIR -> GPIO 19 | ENABLE -> GPIO 21 | VDD -> 3.3V
const int STEP_PIN = 18;
const int DIR_PIN  = 19;
const int EN_PIN   = 21;

void setup() {
  Serial.begin(115200);
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(EN_PIN, OUTPUT);
  digitalWrite(EN_PIN, LOW); // LOW enables A4988 outputs
  Serial.println("ESP32 Stepper Ready. Moving 200 steps (1 rev full-step)...");
}

void moveSteps(int steps, bool forward, int pulseDelayUs) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(pulseDelayUs);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(pulseDelayUs);
  }
}

void loop() {
  moveSteps(200, true, 1200);
  delay(800);
  moveSteps(200, false, 1200);
  delay(800);
}
"""
    if ft == "arduino_rover":
        return """// RoboMentor Studio v9 — Starter Firmware: ESP32 2WD Obstacle Rover
// Safety: Use a 1k/2k voltage divider on HC-SR04 ECHO -> GPIO 34!
const int TRIG_PIN = 5;
const int ECHO_PIN = 34; // Input-only safe pin (use 3.3V divider)
const int ENA = 25, IN1 = 26, IN2 = 27;

long readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long dur = pulseIn(ECHO_PIN, HIGH, 30000);
  return dur == 0 ? 999 : dur * 0.034 / 2;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
}

void loop() {
  long d = readDistanceCm();
  Serial.printf("Distance: %ld cm\n", d);
  if (d > 25) {
    digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW); analogWrite(ENA, 180);
  } else {
    digitalWrite(IN1, LOW); digitalWrite(IN2, LOW); analogWrite(ENA, 0);
  }
  delay(120);
}
"""
    return """// RoboMentor Studio v9 — Starter Firmware: Arduino Servo Arm
#include <Servo.h>
Servo shoulder, elbow;

void setup() {
  shoulder.attach(9);
  elbow.attach(10);
  shoulder.write(90); // Safe home pose
  elbow.write(90);
}

void loop() {
  shoulder.write(60); elbow.write(110); delay(1200);
  shoulder.write(110); elbow.write(70); delay(1200);
}
"""


def build_report_markdown(project: dict, firmware_code: str) -> str:
    bom_lines = "\n".join([f"- {item}" for item in project["bom"]])
    safety_lines = "\n".join([f"- {item}" for item in project["safety"]])
    return f"""# RoboMentor Studio v9 — Build Report

## Project: {project['title']}
- **Level:** {project['level']}
- **Controller:** {project['mcu']}
- **Power Rail:** {project['voltage']}
- **Driver Stage:** {project['driver']}

## Bill of Materials (BOM)
{bom_lines}

## Pre-Power Safety Checklist
{safety_lines}

## Starter Firmware
```cpp
{firmware_code.strip()}
```
"""
