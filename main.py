#!/usr/bin/env python3
# ============================================================
#   MULTI-PHONE IP CAMERA BACKEND — MAIN
#
#   HOW TO RUN:
#     pip install opencv-python flask flask-cors
#     python main.py
#
#   Then open dashboard.html in your browser
#   (same machine or any device on same LAN)
#
#   Phone setup:
#     1. Install "IP Webcam" app on each phone (Android)
#     2. Open app → Start Server
#     3. Note the IP shown (e.g. 192.168.43.101:8080)
#     4. Update config.py with the correct IPs
# ============================================================

import time
import signal
import logging
import threading
from config import CAMERAS, HOST, PORT
from stream_reader import StreamReader
from server import set_readers, run_server

# ── Logging setup ────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("MAIN")


# ── Main ─────────────────────────────────────────────────

def main():
    logger.info("=" * 55)
    logger.info("  MULTI-PHONE CAMERA BACKEND  starting up... 🚀")
    logger.info("=" * 55)

    # 1. Create one reader per enabled camera
    readers: dict[str, StreamReader] = {}
    for cam_id, cfg in CAMERAS.items():
        if not cfg.get("enabled", True):
            logger.info(f"  [{cam_id}] DISABLED — skipping")
            continue
        reader = StreamReader(cam_id, cfg["url"], cfg["label"])
        readers[cam_id] = reader

    # 2. Pass readers to Flask server
    set_readers(readers)

    # 3. Start all reader threads
    for cam_id, reader in readers.items():
        reader.start()
        logger.info(f"  [{cam_id}] Reader thread started → {reader.url}")

    # 4. Start Flask in background thread
    flask_thread = threading.Thread(target=run_server, daemon=True)
    flask_thread.start()
    logger.info(f"\n  📡 Backend live at: http://{HOST}:{PORT}")
    logger.info(f"  🎥 Streams:")
    for cam_id in readers:
        logger.info(f"     /stream/{cam_id}")
    logger.info(f"  📊 Status: http://localhost:{PORT}/status")
    logger.info(f"  💡 Open dashboard.html in browser to view all cams\n")

    # 5. Health monitor loop
    def monitor():
        while True:
            time.sleep(10)
            logger.info("── Health Check ──────────────────────────")
            for cam_id, reader in readers.items():
                s = reader.status()
                alive = "✅ ALIVE" if s["alive"] else "❌ DEAD"
                logger.info(f"  [{cam_id}] {alive} | FPS: {s['fps']} | Frames: {s['total_frames']} | {s['error'] or ''}")

    monitor_thread = threading.Thread(target=monitor, daemon=True)
    monitor_thread.start()

    # 6. Handle Ctrl+C gracefully
    def shutdown(sig, frame):
        logger.info("\n  Shutting down gracefully...")
        for reader in readers.values():
            reader.stop()
        raise SystemExit(0)

    signal.signal(signal.SIGINT, shutdown)

    # Keep main thread alive
    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
