# 🚨 AI Restricted Zone Security System

![Demo Animation](gif.gif)

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Object_Detection-green?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-Security_Vision-red?style=for-the-badge)

## 📖 Overview
This project is an **AI-powered Perimeter Security System** designed for factories, warehouses, and private properties. It solves the problem of monitoring forbidden areas without expensive hardware.

Users can manually define a **Restricted Zone (Polygon)** by clicking 4 points on the camera feed. The system uses **YOLOv8** to detect intruders and triggers an alarm if a person steps inside the drawn zone.

---

## ✨ Key Features
* **🖱️ Custom Zone Drawing:** Users can define any shape of restricted area using the mouse.
* **🏃‍♂️ Real-Time Intrusion Detection:** Detects if a person enters the polygon zone instantly using geometric math.
* **🔊 Audio Alarm:** Triggers a system beep when a breach is detected.
* **📹 Automatic Recording:** Automatically starts recording the incident to `security_log.mp4` for evidence.
* **🛑 Visual Alerts:** Highlights the intruder and changes zone color to RED.

---

## 🛠️ Tech Stack
* **Ultralytics YOLOv8:** For high-accuracy human detection.
* **OpenCV:** For video processing, polygon mapping (`pointPolygonTest`), and drawing UI.
* **NumPy:** For matrix operations.

---

## 🚀 Installation & Usage

### 1. Clone the Repository
```bash
git clone [https://github.com/han5858/AI-Restricted-Zone-Security.git](https://github.com/han5858/AI-Restricted-Zone-Security.git)
cd AI-Restricted-Zone-Security
