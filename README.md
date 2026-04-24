🚀 Phantom Multicam System
📌 Overview

This project is a multi-camera monitoring system that integrates Phantom Multicam IP cameras with a custom backend and web-based frontend.

It allows streaming multiple camera feeds (Front, Back, Left, Right) in a single dashboard and is designed to be extended with AI processing (like Kinara).

🎯 Key Features
🎥 Multi-camera live streaming (4 directions)
🌐 Single HTML dashboard interface
🔗 IP-based camera connectivity
⚡ Real-time video streaming
🧠 Ready for AI integration (Kinara / CV models)
🛠️ Simple backend + frontend architecture
🏗️ Architecture
IP Cameras (Phantom Multicam)
        ↓
Backend Server (Python)
        ↓
Frontend Dashboard (HTML)
        ↓
(Optional) Kinara AI Processing
📂 Project Structure
phantom-multicam/
│
├── main.py              # Main backend server
├── helpers.py           # Utility functions
├── templates/           # HTML frontend
├── static/              # CSS / JS files
├── requirements.txt     # Dependencies
└── README.md
⚙️ Installation & Setup
1️⃣ Clone Repository
git clone https://github.com/chiragyrgowda-blip/phantom-multicam.git
cd phantom-multicam
2️⃣ Install Dependencies
pip install -r requirements.txt
3️⃣ Configure Camera Streams

Edit your camera IPs inside the backend:

CAMERA_FRONT = "http://<ip>:<port>"
CAMERA_BACK  = "http://<ip>:<port>"
CAMERA_LEFT  = "http://<ip>:<port>"
CAMERA_RIGHT = "http://<ip>:<port>"
4️⃣ Run the Server
python main.py
5️⃣ Open Dashboard

Go to:

http://127.0.0.1:5000
🔌 Kinara Integration (Optional)
Connect Kinara device to same network
Send camera frames from backend to Kinara
Process AI tasks (object detection / tracking)
Display processed output in frontend
📡 Supported Input
Phantom Multicam
RTSP / HTTP IP Cameras
Local camera streams (if configured)
🧠 Future Improvements
🤖 AI detection (people / objects)
📱 Mobile app integration
☁️ Cloud streaming support
🔔 Alert system (motion / emergency)
🎮 Gesture-based control
👨‍💻 Author

Chirag Y R Gowda

⭐ Contribution

Pull requests are welcome!
Make sure to create PRs to the dev branch.
USE PROJECT  KINARA: an motion capture system 
https://github.com/HrithvikM23/Kinara.git

📜 License

This project is open-source and free to use.
