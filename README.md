# PalmSync 🤖🖐️

**PalmSync** is a real-time robotic hand control system that uses computer vision to track hand movements via webcam and translates them into servo motor angles, sent over serial communication to an Arduino.

Built at the [LABRIOT laboratory — UTFPR](https://www.utfpr.edu.br/).

---

## ✨ How It Works

```
Webcam
  │
  ▼
MediaPipe Hand Tracking  ──►  21 hand landmarks detected
  │
  ▼
Angle Calculation  ──►  6 angles computed per finger + wrist rotation
  │
  ▼  (Serial @ 9600 baud, 20Hz)
Arduino  ──►  6 Servo Motors (one per finger + wrist)
```

Each finger's servo angle (0°–180°) is computed from the normalized distance between fingertip and palm landmarks, making it **scale-invariant** (works regardless of hand distance from camera).

---

## ✨ Features

- **Real-time hand tracking** at ~20 fps via MediaPipe
- **6-DOF control**: thumb, index, middle, ring, pinky fingers + wrist rotation
- **Scale-invariant**: normalized landmarks prevent jitter when moving hand closer/farther
- **Simulation mode**: runs without Arduino connected — displays angles on screen
- **Configurable serial port**: change `SERIAL_PORT` in `maorobotica.py` to match your system

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| **Hand Tracking** | MediaPipe Hands |
| **Video Capture** | OpenCV (`cv2`) |
| **Serial Communication** | PySerial |
| **Microcontroller** | Arduino (any with PWM) |
| **Servo Control** | Arduino `Servo.h` library |

---

## ⚡ Quick Start

### Prerequisites

- Python 3.9+
- Arduino IDE (to flash the servo controller sketch)
- Webcam
- Arduino board + 6 servo motors (optional — simulation mode works without hardware)

### 1. Python Setup

```bash
git clone https://github.com/BrendaGarcez/palmsync.git
cd palmsync

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

### 2. Arduino Setup

1. Open `control_servos/control_servos.ino` in Arduino IDE
2. Upload to your Arduino board
3. Note the COM port (e.g., `COM5` on Windows, `/dev/ttyUSB0` on Linux)

### 3. Configure Serial Port

In `maorobotica.py`, update the port to match your Arduino:

```python
SERIAL_PORT = 'COM5'   # Windows example
# SERIAL_PORT = '/dev/ttyUSB0'  # Linux example
```

### 4. Run

```bash
python maorobotica.py
```

> **No Arduino?** No problem — just run the script anyway. It detects the missing connection and runs in **simulation mode**, displaying finger angles on the video feed.

Press `q` in the video window to quit.

---

## 📁 Project Structure

```
palmsync/
├── maorobotica.py          # Main script — hand tracking + servo control
├── mao2.py                 # Alternative/experimental version
├── teste_serial_servos.py  # Serial communication test utility
├── control_servos/
│   └── control_servos.ino  # Arduino sketch for servo control
├── requirements.txt
├── GUIA_TESTE_SERVO.md     # Servo testing guide
└── README.md
```

---

## 🔧 Servo Mapping

| Servo | Finger | Landmark Used |
|---|---|---|
| 0 | Thumb | Tip (4) ↔ Index base (5) |
| 1 | Index | Tip (8) ↔ Wrist (0) |
| 2 | Middle | Tip (12) ↔ Wrist (0) |
| 3 | Ring | Tip (16) ↔ Wrist (0) |
| 4 | Pinky | Tip (20) ↔ Wrist (0) |
| 5 | Wrist | Lateral tilt angle (atan2) |

---

## 🤝 Contributing

Pull requests are welcome! Feel free to improve calibration values, add gesture recognition, or port to ROS.

---

## 📄 License

See [LICENSE](LICENSE) for details.

---

*Developed at LABRIOT — Universidade Tecnológica Federal do Paraná (UTFPR)*
