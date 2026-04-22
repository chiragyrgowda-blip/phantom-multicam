# ============================================================
#   FLASK SERVER
#   Routes:
#     GET /                       → dashboard HTML redirect
#     GET /stream/<cam_id>        → live MJPEG relay
#     GET /snapshot/<cam_id>      → latest JPEG snapshot
#     GET /status                 → JSON all cameras
#     GET /status/<cam_id>        → JSON one camera
#     POST /config/url/<cam_id>   → update camera URL live
# ============================================================

import cv2
import time
import json
import logging
from flask import Flask, Response, jsonify, request, redirect
from flask_cors import CORS
from config import HOST, PORT, MJPEG_QUALITY

logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Allow frontend on different port to connect

# Registry is set by main.py after readers are started
_readers: dict = {}


def set_readers(readers: dict):
    global _readers
    _readers = readers


# ── Helper ────────────────────────────────────────────────

def _encode_frame(frame):
    """Encode OpenCV frame to JPEG bytes."""
    _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, MJPEG_QUALITY])
    return buffer.tobytes()


def _mjpeg_generator(cam_id: str):
    """Generator that yields MJPEG boundary frames."""
    reader = _readers.get(cam_id)
    if reader is None:
        return

    boundary = b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
    while True:
        frame = reader.get_latest_frame()
        if frame is None:
            time.sleep(0.05)
            continue
        try:
            jpg = _encode_frame(frame)
            yield boundary + jpg + b"\r\n"
        except Exception as e:
            logger.error(f"MJPEG encode error [{cam_id}]: {e}")
            time.sleep(0.1)


# ── Routes ────────────────────────────────────────────────

@app.route("/")
def index():
    return redirect("/status")


@app.route("/stream/<cam_id>")
def stream(cam_id):
    if cam_id not in _readers:
        return Response("Camera not found", status=404)
    return Response(
        _mjpeg_generator(cam_id),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/snapshot/<cam_id>")
def snapshot(cam_id):
    reader = _readers.get(cam_id)
    if reader is None:
        return Response("Camera not found", status=404)
    frame = reader.get_latest_frame()
    if frame is None:
        return Response("No frame available", status=503)
    jpg = _encode_frame(frame)
    return Response(jpg, mimetype="image/jpeg")


@app.route("/status")
def status_all():
    data = {cam_id: r.status() for cam_id, r in _readers.items()}
    return jsonify(data)


@app.route("/status/<cam_id>")
def status_one(cam_id):
    reader = _readers.get(cam_id)
    if reader is None:
        return jsonify({"error": "Camera not found"}), 404
    return jsonify(reader.status())


@app.route("/config/url/<cam_id>", methods=["POST"])
def update_url(cam_id):
    """
    Update a camera URL at runtime.
    Body: { "url": "http://..." }
    """
    reader = _readers.get(cam_id)
    if reader is None:
        return jsonify({"error": "Camera not found"}), 404
    body = request.get_json(force=True)
    new_url = body.get("url", "").strip()
    if not new_url:
        return jsonify({"error": "url required"}), 400
    reader.url = new_url
    reader.stop()  # Will reconnect in run() loop
    return jsonify({"ok": True, "cam_id": cam_id, "new_url": new_url})


def run_server():
    """Called by main.py to start Flask in a thread."""
    app.run(host=HOST, port=PORT, threaded=True, use_reloader=False)
