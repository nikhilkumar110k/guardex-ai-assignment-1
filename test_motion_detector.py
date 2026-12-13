
import cv2
import sys
from pathlib import Path

from modules.motion_detector import MotionDetector

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

if len(sys.argv) < 2:
    raise ValueError(
        "Usage: uv run python test_motion_detector.py path/to/video.mp4"
    )

VIDEO_PATH = Path(sys.argv[1])

if not VIDEO_PATH.exists():
    raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")

cap = cv2.VideoCapture(str(VIDEO_PATH))

if not cap.isOpened():
    raise RuntimeError("Could not open the video.")

fps = cap.get(cv2.CAP_PROP_FPS)
if not fps or fps <= 0:
    fps = 25.0

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

writer = cv2.VideoWriter(
    str(OUTPUT_DIR / "mog2_output.mp4"),
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)

detector = MotionDetector()

frame_count = 0

while True:

    success, frame = cap.read()

    if not success:
        break

    # Detect foreground
    if frame_count < 30:
        frame_count += 1
        continue

# Detect foreground
    mask = detector.detect(frame)

    # Convert grayscale mask to BGR for video output
    mask_bgr = cv2.cvtColor(
        mask,
        cv2.COLOR_GRAY2BGR
    )

    # Display original and mask side by side in output video
    combined = cv2.hconcat([
        cv2.resize(frame, (width // 2, height // 2)),
        cv2.resize(mask_bgr, (width // 2, height // 2))
    ])

    # Resize back to original output dimensions
    combined = cv2.resize(combined, (width, height))

    writer.write(combined)

    frame_count += 1

    if frame_count % 100 == 0:
        print(f"Processed {frame_count} frames")

cap.release()
writer.release()

print("Motion detection completed!")
print(f"Frames processed: {frame_count}")
print(f"Output: {OUTPUT_DIR / 'mog2_output.mp4'}")
