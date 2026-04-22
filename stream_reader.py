# ============================================================
#   STREAM READER — one thread per camera
#   Connects → reads frames → puts into queue → reconnects
# ============================================================

import cv2
import time
import threading
import queue
import logging
from config import RECONNECT_DELAY, QUEUE_MAXSIZE, STREAM_TIMEOUT

logger = logging.getLogger(__name__)


class StreamReader(threading.Thread):
    """
    Independent pipeline for one camera.
    Runs as a daemon thread.
    """

    def __init__(self, cam_id: str, url: str, label: str):
        super().__init__(daemon=True)
        self.cam_id   = cam_id
        self.url      = url
        self.label    = label

        # Latest-frame queue — drop old frames when full
        self.frame_queue: queue.Queue = queue.Queue(maxsize=QUEUE_MAXSIZE)

        # Status state
        self.connected    = False
        self.fps          = 0.0
        self.last_frame_t = 0.0
        self.frame_count  = 0
        self.total_frames = 0
        self.error_msg    = ""
        self._stop_event  = threading.Event()

        # For FPS calc
        self._fps_start = time.time()
        self._fps_count = 0

    # ── Public API ──────────────────────────────────────────

    def stop(self):
        self._stop_event.set()

    def is_alive_stream(self) -> bool:
        if not self.connected:
            return False
        return (time.time() - self.last_frame_t) < STREAM_TIMEOUT

    def get_latest_frame(self):
        """Drain queue and return only the most recent frame."""
        frame = None
        while not self.frame_queue.empty():
            try:
                frame = self.frame_queue.get_nowait()
            except queue.Empty:
                break
        return frame

    def status(self) -> dict:
        return {
            "cam_id":       self.cam_id,
            "label":        self.label,
            "url":          self.url,
            "connected":    self.connected,
            "alive":        self.is_alive_stream(),
            "fps":          round(self.fps, 1),
            "total_frames": self.total_frames,
            "last_frame":   round(time.time() - self.last_frame_t, 1) if self.last_frame_t else None,
            "error":        self.error_msg,
        }

    # ── Internal loop ────────────────────────────────────────

    def run(self):
        logger.info(f"[{self.cam_id}] Reader started → {self.url}")
        while not self._stop_event.is_set():
            self._connect_and_read()
            if not self._stop_event.is_set():
                logger.warning(f"[{self.cam_id}] Reconnecting in {RECONNECT_DELAY}s...")
                self.connected = False
                time.sleep(RECONNECT_DELAY)

    def _connect_and_read(self):
        cap = cv2.VideoCapture(self.url)
        if not cap.isOpened():
            self.error_msg = "Cannot open stream"
            logger.error(f"[{self.cam_id}] {self.error_msg}")
            return

        logger.info(f"[{self.cam_id}] ✅ Connected")
        self.connected  = True
        self.error_msg  = ""
        self._fps_start = time.time()
        self._fps_count = 0

        try:
            while not self._stop_event.is_set():
                ret, frame = cap.read()
                if not ret or frame is None:
                    self.error_msg = "Frame read failed"
                    logger.warning(f"[{self.cam_id}] {self.error_msg}")
                    break

                self.last_frame_t = time.time()
                self.total_frames += 1
                self._fps_count   += 1

                # Update FPS every second
                elapsed = time.time() - self._fps_start
                if elapsed >= 1.0:
                    self.fps        = self._fps_count / elapsed
                    self._fps_count = 0
                    self._fps_start = time.time()

                # Put frame into queue (drop oldest if full)
                if self.frame_queue.full():
                    try:
                        self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass
                self.frame_queue.put_nowait(frame)

        except Exception as e:
            self.error_msg = str(e)
            logger.error(f"[{self.cam_id}] Exception: {e}")
        finally:
            cap.release()
            self.connected = False
            logger.info(f"[{self.cam_id}] Stream closed")
