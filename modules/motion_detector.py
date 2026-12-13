
import cv2
import numpy as np


class MotionDetector:

    def __init__(
        self,
        history=1000,
        var_threshold=16,
        detect_shadows=False,
        blur_kernel=5,
        learning_rate=0.001
    ):

        self.subtractor = cv2.createBackgroundSubtractorMOG2(
            history=history,
            varThreshold=var_threshold,
            detectShadows=detect_shadows
        )

        self.blur_kernel = blur_kernel
        self.learning_rate = learning_rate

        self.kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE,
            (7, 7)
        )

    def detect(self, frame):

        blurred = cv2.GaussianBlur(
            frame,
            (self.blur_kernel, self.blur_kernel),
            0
        )

        mask = self.subtractor.apply(
            blurred,
            learningRate=self.learning_rate
        )

        _, mask = cv2.threshold(
            mask,
            200,
            255,
            cv2.THRESH_BINARY
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_CLOSE,
            self.kernel,
            iterations=2
        )

        small_kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE,
            (3, 3)
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            small_kernel,
            iterations=1
        )

        return mask
