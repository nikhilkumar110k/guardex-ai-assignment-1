
import cv2


class ObjectDetector:

    def __init__(
        self,
        min_area=500,
        max_area=150000,
        min_width=15,
        min_height=15
    ):
        self.min_area = min_area
        self.max_area = max_area
        self.min_width = min_width
        self.min_height = min_height

    def detect(self, mask):

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        detections = []

        for contour in contours:

            area = cv2.contourArea(contour)

            if not self.min_area <= area <= self.max_area:
                continue

            x, y, w, h = cv2.boundingRect(contour)

            if w < self.min_width or h < self.min_height:
                continue

            moments = cv2.moments(contour)

            if moments["m00"] == 0:
                continue

            cx = int(moments["m10"] / moments["m00"])
            cy = int(moments["m01"] / moments["m00"])

            detection = {
                "bbox": (x, y, w, h),
                "centroid": (cx, cy),
                "area": area
            }

            detections.append(detection)

        return detections
