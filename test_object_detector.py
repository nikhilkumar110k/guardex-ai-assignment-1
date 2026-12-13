
import cv2
import sys
from pathlib import Path

from modules.motion_detector import MotionDetector
from modules.object_detector import ObjectDetector
from modules.visualizer import Visualizer


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

if len(sys.argv) < 2:
    raise ValueError(
        "Usage: uv run python test_object_detector.py path/to/video.mp4"
    )

VIDEO_PATH = Path(sys.argv[1])

if not VIDEO_PATH.exists():
    raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")


cap = cv2.VideoCapture(str(VIDEO_PATH))

if not cap.isOpened():
    raise RuntimeError("Cannot open video")


fps = cap.get(cv2.CAP_PROP_FPS)

if not fps or fps <= 0:
    fps = 25.0

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


writer = cv2.VideoWriter(
    str(OUTPUT_DIR / "object_detection_output.mp4"),
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)


motion_detector = MotionDetector()

object_detector = ObjectDetector(
    min_area=500,
    max_area=150000,
    min_width=15,
    min_height=15
)

frame_count = 0


while True:

    success, frame = cap.read()

    if not success:
        break

    # Warm up MOG2
    if frame_count < 30:
        motion_detector.detect(frame)
        frame_count += 1
        continue

    # Step 1: Motion detection
    mask = motion_detector.detect(frame)

    # Step 2: Object detection
    detections = object_detector.detect(mask)

    # Step 3: Draw bounding boxes and centroids
    output = Visualizer.draw_detections(
        frame,
        detections
    )

    # Step 4: Display current detection count
    cv2.putText(
        output,
        f"Detected objects: {len(detections)}",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 0, 0),
        2
    )

    writer.write(output)

    frame_count += 1

    if frame_count % 100 == 0:
        print(
            f"Processed {frame_count} frames | "
            f"Detections: {len(detections)}"
        )


cap.release()
writer.release()

print("Object detection completed!")
print(
    f"Output: {OUTPUT_DIR / 'object_detection_output.mp4'}"
)
