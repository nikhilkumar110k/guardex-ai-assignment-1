
import cv2
import sys

from pathlib import Path
from modules.counter import ObjectCounter
from modules.motion_detector import MotionDetector
from modules.object_detector import ObjectDetector
from modules.object_tracker import CentroidTracker
from modules.visualizer import Visualizer
from modules.roi import ConveyorROI
from modules.speed_estimator import SpeedEstimator

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)
roi = ConveyorROI()
speed_estimator = SpeedEstimator(
    pixels_per_meter=None,
    min_speed_px_s=5
)
counter = ObjectCounter(
    line_position=0.55,
    direction="left_to_right",
    orientation="vertical"
)

if len(sys.argv) < 2:

    raise ValueError(
        "Usage: uv run python test_object_tracking.py path/to/video.mp4"
    )


VIDEO_PATH = Path(sys.argv[1])

if not VIDEO_PATH.exists():
    raise FileNotFoundError(f"Video not found: {VIDEO_PATH}")


cap = cv2.VideoCapture(str(VIDEO_PATH))

if not cap.isOpened():
    raise RuntimeError("Could not open video")


fps = cap.get(cv2.CAP_PROP_FPS)

if not fps or fps <= 0:
    fps = 25.0


width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))


output_path = OUTPUT_DIR / "object_tracking_output.mp4"

writer = cv2.VideoWriter(
    str(output_path),
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)


# Initialize modules
motion_detector = MotionDetector()

object_detector = ObjectDetector(
    min_area=500,
    max_area=150000,
    min_width=15,
    min_height=15
)

tracker = CentroidTracker(
    max_distance=100,
    max_disappeared=15
)


frame_count = 0


while True:

    success, frame = cap.read()

    if not success:
        break

    timestamp = frame_count / fps

    # Background model warm-up
    if frame_count < 30:

        motion_detector.detect(frame)

        frame_count += 1

        continue

    # Step 1: Motion detection
    mask = motion_detector.detect(frame)

# Keep only motion inside the conveyor region
    mask = roi.apply(mask)

    detections = object_detector.detect(mask)

    # Step 3: Object tracking
    tracks = tracker.update(
        detections,
        timestamp
    )
    speed_result = speed_estimator.estimate(tracks)
    count_result = counter.update(tracks, width, height)
    belt_speed = speed_result["belt_speed_px_s"]


    # Step 4: Visualization
    output = Visualizer.draw_tracks(
        frame,
        tracks
    )
    output = Visualizer.draw_tracks(frame, tracks)

    output = roi.draw_boundary(output)

    active_tracks = sum(
        track.disappeared == 0
        for track in tracks.values()
    )

# Draw virtual counting line
    line_x = count_result["line_x"]
    cv2.putText(
    output,
    f"BELT SPEED: {belt_speed:.2f} px/s",
    (20, 110),
    cv2.FONT_HERSHEY_SIMPLEX,
    0.7,
    (255, 255, 0),
    2
)

    cv2.line(
        output,
        (line_x, 0),
        (line_x, height),
        (0, 255, 255),
        2
    )

    cv2.putText(
        output,
        f"TOTAL COUNT: {count_result['total_count']}",
        (20, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
)
    cv2.putText(
        output,
        f"Active tracks: {active_tracks}",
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
            f"Frames: {frame_count} | "
            f"Active tracks: {active_tracks} | "
            f"Total registered IDs: {tracker.next_id - 1}"
        )


cap.release()
writer.release()


print("\nTracking completed!")

print(f"Total registered IDs: {tracker.next_id - 1}")

print(f"Output: {output_path}")
