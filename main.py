"""
Virtual Artboard — draw on a live camera feed using hand gestures.

Gestures
--------
  Index finger only     → DRAW  (pen / eraser / shape / fill)
  Index + middle finger → SELECT  (hover over toolbar to pick tool/color/size)
  All five fingers open → CLEAR canvas instantly

Keyboard shortcuts
------------------
  q  quit
  c  clear canvas
  z  undo
  s  save canvas PNG
"""

import sys
import time

import cv2
import numpy as np

from hand_tracker import HandTracker
from canvas import Canvas
from toolbar import Toolbar

TOOLBAR_H = 80


def to_canvas(screen_pt, toolbar_h):
    x, y = screen_pt
    return (x, y - toolbar_h)


def clamp(point, w, h):
    x, y = point
    return (max(0, min(x, w - 1)), max(0, min(y, h - 1)))


def draw_hud(frame, gesture, toolbar, fps, W, H):
    GC = {"DRAW": (50, 240, 50), "SELECT": (50, 165, 255), "OPEN": (50, 50, 255)}
    gc = GC.get(gesture, (130, 130, 130))
    cv2.putText(frame, f"Mode: {gesture}", (12, H - 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, gc, 2)
    cv2.putText(frame,
                f"Tool: {toolbar.current_tool}  Size: {toolbar.current_size}",
                (12, H - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (150, 150, 150), 1)
    cv2.putText(frame, f"FPS: {fps}", (W - 95, H - 14),
                cv2.FONT_HERSHEY_SIMPLEX, 0.48, (110, 110, 110), 1)


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: cannot open camera.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # Read actual resolution after setting
    ret, frame = cap.read()
    if not ret:
        print("ERROR: cannot read from camera.")
        sys.exit(1)
    frame = cv2.flip(frame, 1)
    H, W = frame.shape[:2]
    CANVAS_H = H - TOOLBAR_H

    print(f"\nVirtual Artboard  [{W}x{H}]")
    print("━" * 42)
    print("  ☞  Index finger only   → DRAW")
    print("  ✌  Index + middle      → SELECT (hover toolbar)")
    print("  ✋  Open hand           → CLEAR")
    print("  q  quit  |  c  clear  |  z  undo  |  s  save")
    print("━" * 42 + "\n")

    tracker = HandTracker()
    canvas  = Canvas(W, CANVAS_H)
    toolbar = Toolbar(W, TOOLBAR_H)

    prev_canvas_pt  = None
    stroke_saved    = False
    last_gesture    = "NONE"

    fps_t     = time.time()
    fps_count = 0
    fps       = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        t = time.time()

        # FPS counter
        fps_count += 1
        if t - fps_t >= 1.0:
            fps       = fps_count
            fps_count = 0
            fps_t     = t

        # ── hand tracking ────────────────────────────────────────────────────
        tracker.process(frame)
        positions = tracker.get_positions(frame.shape)
        fingers   = tracker.get_fingers_up(positions)
        gesture   = tracker.get_gesture(fingers)
        fingertip = positions.get(8)   # index fingertip (landmark 8)

        # ── gesture logic ────────────────────────────────────────────────────

        if gesture == "DRAW" and fingertip:
            toolbar.reset_hover()

            canvas_pt = clamp(to_canvas(fingertip, TOOLBAR_H), W, CANVAS_H)
            cx, cy    = canvas_pt
            tool      = toolbar.current_tool
            color     = toolbar.current_color
            size      = toolbar.current_size

            if cy >= 0:   # inside canvas area
                if tool == "PEN":
                    if prev_canvas_pt is None:
                        if not stroke_saved:
                            canvas.save_state()
                            stroke_saved = True
                        # store start point; don't draw yet (need two points)
                    else:
                        canvas.pen_stroke(prev_canvas_pt, canvas_pt, color, size)
                    prev_canvas_pt = canvas_pt

                elif tool == "ERASER":
                    canvas.erase(canvas_pt, size)
                    prev_canvas_pt = canvas_pt

                elif tool == "FILL":
                    if last_gesture != "DRAW":
                        canvas.fill(canvas_pt, color)

                elif tool in ("LINE", "RECT", "CIRCLE", "TRIANGLE"):
                    if last_gesture != "DRAW":
                        canvas.start_shape(canvas_pt)
                    elif canvas.shape_start:
                        canvas.preview_shape(canvas_pt, tool, color, size)

            # cursor ring
            cv2.circle(frame, fingertip, max(4, size // 2 + 3), (50, 240, 50), 2)

        elif gesture == "SELECT" and fingertip:
            # Finalize any in-progress drawing when transitioning out of DRAW
            if last_gesture == "DRAW":
                _finalize_drawing(canvas, toolbar, fingertip, W, CANVAS_H)
                stroke_saved = False
            prev_canvas_pt = None

            action_key = toolbar.update_hover(fingertip, t)
            toolbar.draw_hover_ring(frame, fingertip, t)

            if action_key:
                result = toolbar.apply(action_key)
                if result == "CLEAR":
                    canvas.clear()
                    print("Canvas cleared.")
                elif result == "UNDO":
                    canvas.undo()
                    print("Undo.")
                elif result == "SAVE":
                    fname = f"artboard_{int(t)}.png"
                    canvas.save_image(fname)
                    print(f"Saved → {fname}")

            # cursor ring (orange = select mode)
            cv2.circle(frame, fingertip, 12, (50, 165, 255), 2)

        else:
            # Any other gesture or no hand detected
            if last_gesture == "DRAW":
                _finalize_drawing(canvas, toolbar, fingertip, W, CANVAS_H)
                stroke_saved = False

            if gesture == "OPEN":
                canvas.clear()
                print("Canvas cleared (open hand).")

            prev_canvas_pt = None
            toolbar.reset_hover()

        last_gesture = gesture

        # ── draw skeleton ────────────────────────────────────────────────────
        tracker.draw_skeleton(frame, positions)

        # ── composite & display ──────────────────────────────────────────────
        display = canvas.composite(frame, TOOLBAR_H)
        toolbar.draw(display)
        draw_hud(display, gesture, toolbar, fps, W, H)

        cv2.imshow("Virtual Artboard — press q to quit", display)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("c"):
            canvas.clear()
            print("Canvas cleared.")
        elif key == ord("z"):
            canvas.undo()
            print("Undo.")
        elif key == ord("s"):
            fname = f"artboard_{int(time.time())}.png"
            canvas.save_image(fname)
            print(f"Saved → {fname}")

    cap.release()
    cv2.destroyAllWindows()
    print("Bye!")


def _finalize_drawing(canvas, toolbar, fingertip, W, CANVAS_H):
    """Finalize any in-progress shape when leaving DRAW gesture."""
    if toolbar.current_tool in ("LINE", "RECT", "CIRCLE", "TRIANGLE"):
        if canvas.shape_start:
            if fingertip:
                pt = (max(0, min(fingertip[0], W - 1)),
                      max(0, min(fingertip[1] - TOOLBAR_H, CANVAS_H - 1)))
                canvas.finalize_shape(
                    pt, toolbar.current_tool,
                    toolbar.current_color, toolbar.current_size,
                )
            else:
                canvas.cancel_shape()


if __name__ == "__main__":
    main()
