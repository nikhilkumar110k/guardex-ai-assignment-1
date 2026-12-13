
from collections import deque
import statistics


class ConveyorMonitor:
    def __init__(
        self,
        stop_threshold=5,
        slow_threshold=40,
        confirmation_frames=5,
        history_size=5
    ):
        self.stop_threshold = stop_threshold
        self.slow_threshold = slow_threshold
        self.confirmation_frames = confirmation_frames

        self.speed_history = deque(maxlen=history_size)

        self.candidate_state = None
        self.candidate_count = 0
        self.state = "UNKNOWN"

    def update(self, belt_speed_px_s, has_data=True):

        if not has_data:
            self.speed_history.clear()
            self.candidate_state = None
            self.candidate_count = 0
            self.state = "UNKNOWN"

            return self.state

        self.speed_history.append(belt_speed_px_s)

        smoothed_speed = statistics.median(
            self.speed_history
        )

        if smoothed_speed <= self.stop_threshold:
            new_state = "STOPPED"

        elif smoothed_speed <= self.slow_threshold:
            new_state = "SLOW"

        else:
            new_state = "MOVING"

        if new_state == self.candidate_state:
            self.candidate_count += 1
        else:
            self.candidate_state = new_state
            self.candidate_count = 1

        if self.candidate_count >= self.confirmation_frames:
            self.state = new_state

        return self.state
