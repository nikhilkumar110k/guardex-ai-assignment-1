
import os
import tempfile
import time

import av
import cv2
import streamlit as st
from streamlit_webrtc import VideoProcessorBase, webrtc_streamer

from modules.motion_detector import MotionDetector
from modules.object_detector import ObjectDetector
from modules.object_tracker import CentroidTracker
from modules.counter import ObjectCounter
from modules.roi import ConveyorROI
from modules.visualizer import Visualizer
from modules.speed_estimator import SpeedEstimator
from modules.conveyor_monitor import ConveyorMonitor


st.set_page_config(
    page_title="Guardex AI Conveyor Monitoring",
    page_icon="📦",
    layout="wide"
)


class ConveyorProcessor:
    def __init__(self):
        self.motion_detector = MotionDetector()
        self.object_detector = ObjectDetector()
        self.tracker = CentroidTracker()
        self.counter = ObjectCounter(
            line_position=0.55,
            direction="left_to_right",
            orientation="vertical"
        )
        self.roi = ConveyorROI()
        self.speed_estimator = SpeedEstimator()
        self.conveyor_monitor = ConveyorMonitor()

        self.frame_count = 0
        self.warmup_frames = 30

    def process(self, frame, timestamp):
        height, width = frame.shape[:2]

        self.frame_count += 1

        if self.frame_count <= self.warmup_frames:
            self.motion_detector.detect(frame)
            return frame

        mask = self.motion_detector.detect(frame)
        mask = self.roi.apply(mask)

        detections = self.object_detector.detect(mask)
        tracks = self.tracker.update(detections, timestamp)

        count_result = self.counter.update(
            tracks, width, height
        )

        speed_result = self.speed_estimator.estimate(tracks)

        has_speed_data = bool(
            speed_result["object_speeds_px_s"]
        )

        conveyor_state = self.conveyor_monitor.update(
            speed_result["belt_speed_px_s"],
            has_data=has_speed_data
        )

        output = Visualizer.draw_tracks(frame, tracks)
        output = self.roi.draw_boundary(output)

        line_x = count_result["line_x"]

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
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.putText(
            output,
            f"BELT SPEED: {speed_result['belt_speed_px_s']:.1f} px/s",
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 0),
            2
        )

        cv2.putText(
            output,
            f"CONVEYOR: {conveyor_state}",
            (20, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )

        return output


class ConveyorVideoProcessor(VideoProcessorBase):
    def __init__(self):
        self.processor = ConveyorProcessor()
        self.start_time = time.monotonic()

    def recv(self, video_frame):
        frame = video_frame.to_ndarray(format="bgr24")

        timestamp = time.monotonic() - self.start_time

        output = self.processor.process(frame, timestamp)

        return av.VideoFrame.from_ndarray(
            output,
            format="bgr24"
        )


st.title("📦 Guardex AI — Conveyor Monitoring")
st.caption("Real-time object detection, tracking, counting and speed estimation")

source = st.radio(
    "Select input source",
    ["Upload Video", "Webcam"],
    horizontal=True
)

if source == "Upload Video":

    uploaded_file = st.file_uploader(
        "Upload conveyor video",
        type=["mp4", "avi", "mov", "mkv"]
    )

    if uploaded_file:
        st.video(uploaded_file)

        if st.button("Start Processing", type="primary"):
            suffix = os.path.splitext(uploaded_file.name)[1]

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp_file:
                temp_file.write(uploaded_file.getbuffer())
                video_path = temp_file.name

            try:
                cap = cv2.VideoCapture(video_path)

                if not cap.isOpened():
                    st.error("Unable to open uploaded video.")
                else:
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    if fps <= 0:
                        fps = 25.0

                    processor = ConveyorProcessor()

                    video_placeholder = st.empty()
                    status_placeholder = st.empty()
                    progress = st.progress(0)

                    total_frames = int(
                        cap.get(cv2.CAP_PROP_FRAME_COUNT)
                    )

                    frame_count = 0

                    while True:
                        ret, frame = cap.read()

                        if not ret:
                            break

                        timestamp = frame_count / fps

                        output = processor.process(
                            frame, timestamp
                        )

                        video_placeholder.image(
                            cv2.cvtColor(
                                output,
                                cv2.COLOR_BGR2RGB
                            ),
                            channels="RGB",
                            use_container_width=True
                        )

                        status_placeholder.write(
                            f"Frames: {frame_count} | "
                            f"Objects counted: "
                            f"{processor.counter.total_count} | "
                            f"Active tracks: "
                            f"{len(processor.tracker.tracks)}"
                        )

                        frame_count += 1

                        if total_frames > 0:
                            progress.progress(
                                min(frame_count / total_frames, 1.0)
                            )

                    cap.release()

                    st.success("Video processing completed!")

                    st.metric(
                        "Total objects counted",
                        processor.counter.total_count
                    )

                    st.metric(
                        "Final belt speed (px/s)",
                        round(
                            processor.speed_estimator.estimate(
                                processor.tracker.tracks
                            )["belt_speed_px_s"],
                            2
                        )
                    )

                    st.write(
                        "Final conveyor state:",
                        processor.conveyor_monitor.state
                    )

            finally:
                if os.path.exists(video_path):
                    os.remove(video_path)

else:
    st.subheader("Live Webcam Monitoring")

    st.info(
        "Allow browser camera access when prompted. "
        "The camera should face the conveyor."
    )

    webrtc_streamer(
        key="guardex-conveyor-webcam",
        video_processor_factory=ConveyorVideoProcessor,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

st.divider()

st.caption(
    "Guardex AI | Conveyor Belt Monitoring System | Assignment 1"
)
