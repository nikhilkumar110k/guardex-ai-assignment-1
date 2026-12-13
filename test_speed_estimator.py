
from types import SimpleNamespace
from modules.speed_estimator import SpeedEstimator

estimator = SpeedEstimator(
    pixels_per_meter=None,
    min_speed_px_s=5
)

tracks = {
    1: SimpleNamespace(
        speed_px_s=100,
        disappeared=0
    ),
    2: SimpleNamespace(
        speed_px_s=120,
        disappeared=0
    ),
    3: SimpleNamespace(
        speed_px_s=80,
        disappeared=0
    ),
    4: SimpleNamespace(
        speed_px_s=2,
        disappeared=0
    )
}

result = estimator.estimate(tracks)

assert len(result["object_speeds_px_s"]) == 3
assert result["belt_speed_px_s"] == 100

print("Individual speeds:", result["object_speeds_px_s"])
print("Estimated belt speed:", result["belt_speed_px_s"], "px/s")
print("All speed estimation tests passed!")
