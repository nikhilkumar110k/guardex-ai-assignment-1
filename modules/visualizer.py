
import cv2


class Visualizer:

    @staticmethod
    def draw_tracks(frame, tracks):

        output = frame.copy()

        for track_id, track in tracks.items():

            if track.disappeared > 0:
                continue

            x, y, w, h = track.bbox
            cx, cy = track.centroid

            cv2.rectangle(
                output,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            cv2.circle(
                output,
                (cx, cy),
                5,
                (0, 0, 255),
                -1
            )

            label = (
                f"ID {track_id} | "
                f"{track.speed_px_s:.1f} px/s"
            )

            cv2.putText(
                output,
                label,
                (x, max(20, y - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

            for i in range(1, len(track.history)):

                previous = track.history[i - 1]
                current = track.history[i]

                cv2.line(
                    output,
                    previous,
                    current,
                    (255, 0, 255),
                    2
                )

        return output
