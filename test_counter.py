
from types import SimpleNamespace

from modules.counter import ObjectCounter


counter = ObjectCounter(
    line_position=0.5,
    direction="top_to_bottom"
)

# Frame height = 200, so counting line = 100

track = SimpleNamespace(
    disappeared=0,
    history=[(50, 80), (50, 110)]
)

tracks = {
    1: track
}

result = counter.update(tracks, 200)

assert result["total_count"] == 1
assert result["newly_counted"] == [1]

print("Test 1 passed: Object crossed the line.")

# Same object remains below the line
track.history.append((50, 130))

result = counter.update(tracks, 200)

assert result["total_count"] == 1

print("Test 2 passed: Object was not counted twice.")

# A new object crosses the line
track2 = SimpleNamespace(
    disappeared=0,
    history=[(100, 70), (100, 120)]
)

tracks[2] = track2

result = counter.update(tracks, 200)

assert result["total_count"] == 2

print("Test 3 passed: Second object was counted.")

print("\nAll counting tests passed!")

