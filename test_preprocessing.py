
import cv2
from pathlib import Path

from modules.preprocessing import FramePreprocessor

BASE_DIR = Path(__file__).resolve().parent

IMAGE_PATH = BASE_DIR / "test_conveyor.jpg"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

# Load image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Cannot load image: {IMAGE_PATH}")

# Initialize preprocessing
processor = FramePreprocessor(resize_width=800)

# Process image
resized, grayscale, denoised = processor.process(image)

# Save outputs
cv2.imwrite(str(OUTPUT_DIR / "resized.jpg"), resized)
cv2.imwrite(str(OUTPUT_DIR / "grayscale.jpg"), grayscale)
cv2.imwrite(str(OUTPUT_DIR / "denoised.jpg"), denoised)

print("Preprocessing completed successfully!")

print("Original:", image.shape)
print("Resized:", resized.shape)
print("Grayscale:", grayscale.shape)
print("Denoised:", denoised.shape)
