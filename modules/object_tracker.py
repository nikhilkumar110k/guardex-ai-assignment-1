
import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linear_sum_assignment


@dataclass
class Track:

    track_id: int
    centroid: tuple
    bbox: tuple
    timestamp: float

    history: list = field(default_factory=list)

    disappeared: int = 0
    hits: int = 1
    age: int = 1

    speed_px_s: float = 0.0

    def __post_init__(self):
        self.history.append(self.centroid)


class CentroidTracker:

    def __init__(
        self,
        max_distance=100,
        max_disappeared=15
    ):

        self.next_id = 1

        self.tracks = {}

        self.max_distance = max_distance
        self.max_disappeared = max_disappeared

    @staticmethod
    def euclidean_distance(point_a, point_b):

        return math.sqrt(
            (point_b[0] - point_a[0]) ** 2
            +
            (point_b[1] - point_a[1]) ** 2
        )

    def register(self, detection, timestamp):

        centroid = detection["centroid"]
        bbox = detection["bbox"]

        track = Track(
            track_id=self.next_id,
            centroid=centroid,
            bbox=bbox,
            timestamp=timestamp
        )

        self.tracks[self.next_id] = track

        self.next_id += 1

    def deregister(self, track_id):

        del self.tracks[track_id]

    def update(self, detections, timestamp):

        if len(detections) == 0:

            for track_id in list(self.tracks.keys()):

                track = self.tracks[track_id]

                track.disappeared += 1
                track.age += 1

                if track.disappeared > self.max_disappeared:
                    self.deregister(track_id)

            return self.tracks

        if len(self.tracks) == 0:

            for detection in detections:
                self.register(detection, timestamp)

            return self.tracks

        track_ids = list(self.tracks.keys())

        existing_centroids = [
            self.tracks[track_id].centroid
            for track_id in track_ids
        ]

        detection_centroids = [
            detection["centroid"]
            for detection in detections
        ]

        cost_matrix = np.zeros(
            (len(existing_centroids), len(detection_centroids)),
            dtype=np.float64
        )

        for i, old_centroid in enumerate(existing_centroids):

            for j, new_centroid in enumerate(detection_centroids):

                cost_matrix[i, j] = self.euclidean_distance(
                    old_centroid,
                    new_centroid
                )

        row_indices, col_indices = linear_sum_assignment(
            cost_matrix
        )

        matched_tracks = set()
        matched_detections = set()

        for row, col in zip(row_indices, col_indices):

            distance = cost_matrix[row, col]

            if distance > self.max_distance:
                continue

            track_id = track_ids[row]
            track = self.tracks[track_id]

            detection = detections[col]

            previous_timestamp = track.timestamp
            previous_centroid = track.centroid

            dt = timestamp - previous_timestamp

            if dt > 0:
                track.speed_px_s = distance / dt

            track.centroid = detection["centroid"]
            track.bbox = detection["bbox"]
            track.timestamp = timestamp

            track.disappeared = 0
            track.hits += 1
            track.age += 1

            track.history.append(track.centroid)

            track.history = track.history[-50:]

            matched_tracks.add(track_id)
            matched_detections.add(col)

        for track_id in track_ids:

            if track_id not in matched_tracks:

                track = self.tracks[track_id]

                track.disappeared += 1
                track.age += 1

                if track.disappeared > self.max_disappeared:
                    self.deregister(track_id)

        for detection_index, detection in enumerate(detections):

            if detection_index not in matched_detections:

                self.register(
                    detection,
                    timestamp
                )

        return self.tracks
