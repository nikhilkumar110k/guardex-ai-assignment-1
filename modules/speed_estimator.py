
import statistics
from collections import defaultdict, deque


class SpeedEstimator:
    def __init__(
        self,
        pixels_per_meter=None,
        min_speed_px_s=5,
        history_size=10,
        max_speed_px_s=500
    ):
        self.pixels_per_meter = pixels_per_meter
        self.min_speed_px_s = min_speed_px_s
        self.max_speed_px_s = max_speed_px_s

        self.speed_history = defaultdict(
            lambda: deque(maxlen=history_size)
        )

    def estimate(self, tracks):
        object_speeds = {}

        for track_id, track in tracks.items():

            if track.disappeared > 0:
                continue

            speed = track.speed_px_s

            if not (
                self.min_speed_px_s
                <= speed
                <= self.max_speed_px_s
            ):
                continue

            self.speed_history[track_id].append(speed)

            smoothed_speed = statistics.median(
                self.speed_history[track_id]
            )

            object_speeds[track_id] = smoothed_speed

        active_ids = set(tracks.keys())

        for track_id in list(self.speed_history.keys()):
            if track_id not in active_ids:
                del self.speed_history[track_id]

        belt_speed_px_s = (
            statistics.median(object_speeds.values())
            if object_speeds else 0.0
        )

        belt_speed_m_s = None

        if self.pixels_per_meter is not None:
            belt_speed_m_s = (
                belt_speed_px_s / self.pixels_per_meter
            )

        return {
            "object_speeds_px_s": object_speeds,
            "belt_speed_px_s": belt_speed_px_s,
            "belt_speed_m_s": belt_speed_m_s
        }
