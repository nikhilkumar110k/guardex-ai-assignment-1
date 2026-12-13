
import cv2
import numpy as np


class FramePreprocessor:

    def __init__(self, resize_width=None, blur_kernel=5):
        self.resize_width = resize_width
        self.blur_kernel = blur_kernel

    def resize(self, frame):

        if self.resize_width is None:
            return frame

        height, width = frame.shape[:2]

        scale = self.resize_width / width
        new_height = int(height * scale)

        return cv2.resize(
            frame,
            (self.resize_width, new_height),
            interpolation=cv2.INTER_AREA
        )

    def to_grayscale(self, frame):

        return cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

    def remove_noise(self, frame):

        return cv2.GaussianBlur(
            frame,
            (self.blur_kernel, self.blur_kernel),
            0
        )

    def process(self, frame):

        frame = self.resize(frame)

        grayscale = self.to_grayscale(frame)

        denoised = self.remove_noise(grayscale)

        return frame, grayscale, denoised
