
from modules.conveyor_monitor import ConveyorMonitor

monitor = ConveyorMonitor(
    stop_threshold=5,
    slow_threshold=40,
    confirmation_frames=3,
    history_size=3
)

for _ in range(3):
    state = monitor.update(100)

assert state == "MOVING"
print("Test 1 passed: Moving state.")

for _ in range(5):
    state = monitor.update(20)

assert state == "SLOW"
print("Test 2 passed: Slow state.")

for _ in range(5):
    state = monitor.update(0)

assert state == "STOPPED"
print("Test 3 passed: Stopped state.")

state = monitor.update(0, has_data=False)

assert state == "UNKNOWN"
print("Test 4 passed: Unknown state.")

print("All conveyor monitor tests passed!")
