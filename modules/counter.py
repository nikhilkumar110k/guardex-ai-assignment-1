
class ObjectCounter:
    def __init__(
        self,
        line_position=0.55,
        direction="left_to_right",
        orientation="vertical"
    ):
        self.line_position = line_position
        self.direction = direction
        self.orientation = orientation

        self.total_count = 0
        self.counted_ids = set()

    def update(self, tracks, frame_width, frame_height):
        newly_counted = []

        if self.orientation == "vertical":
            line_x = int(frame_width * self.line_position)

        else:
            line_y = int(frame_height * self.line_position)

        for track_id, track in tracks.items():

            if track.disappeared > 0:
                continue

            if track_id in self.counted_ids:
                continue

            if len(track.history) < 2:
                continue

            previous = track.history[-2]
            current = track.history[-1]

            if self.orientation == "vertical":
                previous_pos = previous[0]
                current_pos = current[0]
                line = line_x

            else:
                previous_pos = previous[1]
                current_pos = current[1]
                line = line_y

            if self.direction in ("left_to_right", "top_to_bottom"):
                crossed = (
                    previous_pos < line
                    and current_pos >= line
                )

            else:
                crossed = (
                    previous_pos > line
                    and current_pos <= line
                )

            if crossed:
                self.total_count += 1
                self.counted_ids.add(track_id)
                newly_counted.append(track_id)

        return {
            "total_count": self.total_count,
            "newly_counted": newly_counted,
            "line_x": line_x if self.orientation == "vertical" else None,
            "line_y": line_y if self.orientation == "horizontal" else None
        }
