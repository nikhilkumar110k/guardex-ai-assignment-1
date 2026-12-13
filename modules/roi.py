
import cv2
import numpy as np


class ConveyorROI:
    def __init__(self, points=None):
        
        if points is None:
            points = [
                (0.00, 0.48),
                (0.40, 0.45),
                (1.00, 0.18),
                (1.00, 0.70),
                (0.50, 0.72),
                (0.00, 0.68)
            ]

        self.points = points

    def get_polygon(self, frame_shape):
        height, width = frame_shape[:2]

        polygon = [
            (int(x * width), int(y * height))
            for x, y in self.points
        ]

        return np.array(polygon, dtype=np.int32)

    def apply(self, mask):
        polygon = self.get_polygon(mask.shape)

        roi_mask = np.zeros(mask.shape[:2], dtype=np.uint8)

        cv2.fillPoly(roi_mask, [polygon], 255)

        return cv2.bitwise_and(mask, roi_mask)

    def draw_boundary(self, frame):
        output = frame.copy()
        polygon = self.get_polygon(frame.shape)

        cv2.polylines(
            output,
            [polygon],
            isClosed=True,
            color=(255, 0, 255),
            thickness=2
        )

        return output
