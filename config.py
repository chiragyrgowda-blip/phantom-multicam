# ============================================================
#   MULTI-PHONE CAMERA BACKEND — CONFIG
#   Boss, edit these IPs to match your actual phone IPs
#   (Check in IP Webcam app on each phone)
# ============================================================

CAMERAS = {
    "front": {
        "url": "http://192.168.43.101:8080/video",
        "label": "FRONT CAM",
        "enabled": True,
        "color": "#00e5ff",
    },
    "back": {
        "url": "http://192.168.43.102:8080/video",
        "label": "BACK CAM",
        "enabled": True,
        "color": "#00ff88",
    },
    "left": {
        "url": "http://192.168.43.103:8080/video",
        "label": "LEFT CAM",
        "enabled": True,
        "color": "#ff6f00",
    },
    "right": {
        "url": "http://192.168.43.104:8080/video",
        "label": "RIGHT CAM",
        "enabled": True,
        "color": "#ff1744",
    },
}

# Flask server settings
HOST = "0.0.0.0"
PORT = 5050

# Stream settings
FRAME_WIDTH  = 640
FRAME_HEIGHT = 480
RECONNECT_DELAY = 3       # seconds before reconnect attempt
QUEUE_MAXSIZE   = 5       # max frames per camera queue (latest-frame model)
MJPEG_QUALITY   = 70      # JPEG quality for relay (0-100)
STREAM_TIMEOUT  = 10      # seconds before marking stream dead
