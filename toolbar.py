import cv2
import numpy as np

TOOLS = [
    ("PEN",      "Pen"),
    ("ERASER",   "Ersr"),
    ("LINE",     "Line"),
    ("RECT",     "Rect"),
    ("CIRCLE",   "Circ"),
    ("TRIANGLE", "Tri"),
    ("FILL",     "Fill"),
]

COLORS = [
    ("White",   (255, 255, 255)),
    ("Black",   (0,   0,   0)),
    ("Red",     (0,   0,   230)),
    ("Green",   (0,   200, 0)),
    ("Blue",    (230, 60,  0)),
    ("Yellow",  (0,   230, 230)),
    ("Cyan",    (230, 230, 0)),
    ("Magenta", (220, 0,   220)),
    ("Orange",  (0,   140, 255)),
    ("Pink",    (180, 100, 255)),
]

SIZES = [
    (3,  "S"),
    (8,  "M"),
    (16, "L"),
    (28, "XL"),
]

ACTIONS = ["CLEAR", "UNDO", "SAVE"]

_TOOLS_MAP   = dict(TOOLS)
_COLORS_MAP  = dict(COLORS)
_SIZES_MAP   = dict(SIZES)


class Toolbar:
    HOVER_SECS = 1.0

    def __init__(self, width, height=80):
        self.width = width
        self.height = height

        self.current_tool  = "PEN"
        self.current_color = (255, 255, 255)
        self.current_size  = 3

        self._rects: dict = {}
        self._build_layout()

        self._hover_key = None
        self._hover_t   = None

    # ── layout ───────────────────────────────────────────────────────────────

    def _build_layout(self):
        m = 5
        item_h = self.height - 2 * m
        x = m

        for key, _ in TOOLS:
            self._rects[("TOOL", key)] = (x, m, x + 50, m + item_h)
            x += 56

        x += 8

        for name, _ in COLORS:
            self._rects[("COLOR", name)] = (x, m, x + 28, m + item_h)
            x += 34

        x += 8

        for size, _ in SIZES:
            self._rects[("SIZE", size)] = (x, m, x + 36, m + item_h)
            x += 42

        x += 8

        for action in ACTIONS:
            self._rects[("ACTION", action)] = (x, m, x + 52, m + item_h)
            x += 58

    # ── drawing ──────────────────────────────────────────────────────────────

    def draw(self, frame):
        # Semi-transparent dark background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), (20, 20, 28), -1)
        cv2.addWeighted(overlay, 0.88, frame, 0.12, 0, frame)

        for (kind, val), (x1, y1, x2, y2) in self._rects.items():
            selected = (
                (kind == "TOOL"  and val == self.current_tool) or
                (kind == "COLOR" and _COLORS_MAP.get(val) == self.current_color) or
                (kind == "SIZE"  and val == self.current_size)
            )

            if kind == "COLOR":
                bgr = _COLORS_MAP[val]
                cv2.rectangle(frame, (x1, y1), (x2, y2), bgr, -1)
                border = (255, 255, 255) if selected else (90, 90, 90)
                bw = 3 if selected else 1
                cv2.rectangle(frame, (x1 - bw + 1, y1 - bw + 1),
                              (x2 + bw - 1, y2 + bw - 1), border, bw)
            else:
                if kind == "ACTION":
                    bg = (55, 28, 28)
                    text_col = (200, 140, 140)
                elif selected:
                    bg = (30, 130, 50)
                    text_col = (255, 255, 255)
                else:
                    bg = (45, 45, 58)
                    text_col = (190, 190, 190)

                cv2.rectangle(frame, (x1, y1), (x2, y2), bg, -1)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (90, 90, 110), 1)

                if kind == "TOOL":
                    label = _TOOLS_MAP[val]
                    cv2.putText(frame, label, (x1 + 3, y2 - 8),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.40, text_col, 1)
                elif kind == "SIZE":
                    label = _SIZES_MAP.get(val, str(val))
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    dot_r = max(2, min(val // 2, (y2 - y1) // 2 - 4))
                    cv2.circle(frame, (cx, cy - 5), dot_r, text_col, -1)
                    cv2.putText(frame, label, (cx - 5, y2 - 3),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.33, text_col, 1)
                elif kind == "ACTION":
                    cv2.putText(frame, val[:4], (x1 + 3, y2 - 8),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.40, text_col, 1)

        # Active color swatch in top-right corner
        sw_x = self.width - 44
        cv2.rectangle(frame, (sw_x, 6), (sw_x + 38, self.height - 6),
                      self.current_color, -1)
        cv2.rectangle(frame, (sw_x, 6), (sw_x + 38, self.height - 6),
                      (200, 200, 200), 1)

        cv2.line(frame, (0, self.height), (self.width, self.height), (70, 70, 90), 1)

    # ── interaction ──────────────────────────────────────────────────────────

    def hit_test(self, point):
        x, y = point
        for key, (x1, y1, x2, y2) in self._rects.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                return key
        return None

    def update_hover(self, point, t):
        """Returns the triggered (kind, val) key when hover threshold is met."""
        in_bar = 0 <= point[1] <= self.height
        key = self.hit_test(point) if in_bar else None

        if key != self._hover_key:
            self._hover_key = key
            self._hover_t   = t if key else None
            return None

        if key and self._hover_t and (t - self._hover_t) >= self.HOVER_SECS:
            self._hover_t = t   # reset so it doesn't fire every frame
            return key
        return None

    def draw_hover_ring(self, frame, point, t):
        if self._hover_key and self._hover_t:
            elapsed = min((t - self._hover_t) / self.HOVER_SECS, 1.0)
            cv2.ellipse(frame, point, (20, 20), -90, 0,
                        int(360 * elapsed), (0, 220, 100), 3)

    def apply(self, key):
        """Apply a toolbar selection. Returns action string for CLEAR/UNDO/SAVE."""
        kind, val = key
        if kind == "TOOL":
            self.current_tool = val
        elif kind == "COLOR":
            self.current_color = _COLORS_MAP[val]
        elif kind == "SIZE":
            self.current_size = val
        elif kind == "ACTION":
            return val
        return None

    def reset_hover(self):
        self._hover_key = None
        self._hover_t   = None
