import cv2
import numpy as np


class Canvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self._canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self._history = []
        self._max_history = 25
        self.shape_start = None
        self._temp = None

    # ── history ──────────────────────────────────────────────────────────────

    def save_state(self):
        if len(self._history) >= self._max_history:
            self._history.pop(0)
        self._history.append(self._canvas.copy())

    def undo(self):
        if self._history:
            self._canvas = self._history.pop()
            self._temp = None
            self.shape_start = None

    def clear(self):
        self.save_state()
        self._canvas = np.zeros((self.height, self.width, 3), dtype=np.uint8)

    # ── pen / eraser ─────────────────────────────────────────────────────────

    def pen_stroke(self, p1, p2, color, size):
        thickness = max(1, size)
        cv2.line(self._canvas, p1, p2, color, thickness)
        cv2.circle(self._canvas, p2, thickness // 2, color, -1)

    def erase(self, point, size):
        cv2.circle(self._canvas, point, max(10, size * 2), (0, 0, 0), -1)

    # ── fill ─────────────────────────────────────────────────────────────────

    def fill(self, point, color):
        self.save_state()
        x = max(0, min(point[0], self.width - 1))
        y = max(0, min(point[1], self.height - 1))
        mask = np.zeros((self.height + 2, self.width + 2), np.uint8)
        cv2.floodFill(
            self._canvas, mask, (x, y), color,
            loDiff=(30, 30, 30, 30), upDiff=(30, 30, 30, 30),
        )

    # ── shapes ───────────────────────────────────────────────────────────────

    def start_shape(self, point):
        self.shape_start = point
        self._temp = self._canvas.copy()

    def preview_shape(self, point, tool, color, size):
        if self.shape_start is None:
            return
        self._canvas = self._temp.copy()
        self._draw_shape(self.shape_start, point, tool, color, size)

    def finalize_shape(self, point, tool, color, size):
        if self.shape_start is None:
            return
        self._canvas = self._temp.copy()
        self.save_state()
        self._draw_shape(self.shape_start, point, tool, color, size)
        self.shape_start = None
        self._temp = None

    def cancel_shape(self):
        if self._temp is not None:
            self._canvas = self._temp.copy()
        self.shape_start = None
        self._temp = None

    def _draw_shape(self, p1, p2, tool, color, size):
        t = max(1, size)
        x1, y1 = p1
        x2, y2 = p2
        if tool == "LINE":
            cv2.line(self._canvas, p1, p2, color, t)
        elif tool == "RECT":
            cv2.rectangle(self._canvas, p1, p2, color, t)
        elif tool == "CIRCLE":
            r = int(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
            cv2.circle(self._canvas, p1, r, color, t)
        elif tool == "TRIANGLE":
            mid_x = (x1 + x2) // 2
            pts = np.array([[mid_x, y1], [x1, y2], [x2, y2]], np.int32)
            cv2.polylines(self._canvas, [pts], True, color, t)

    # ── compositing ──────────────────────────────────────────────────────────

    def composite(self, camera_frame, toolbar_height):
        result = camera_frame.copy()
        canvas_region = result[toolbar_height:, :]

        gray = cv2.cvtColor(self._canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 5, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)

        bg = cv2.bitwise_and(canvas_region, canvas_region, mask=mask_inv)
        fg = cv2.bitwise_and(self._canvas, self._canvas, mask=mask)
        result[toolbar_height:, :] = cv2.add(bg, fg)
        return result

    def save_image(self, path):
        cv2.imwrite(path, self._canvas)
        return path
