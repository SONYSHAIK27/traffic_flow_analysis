"""
Configuration file for Traffic Flow Analysis System

These settings work well for the demo video, but you might need to adjust
lane boundaries for different road layouts. The confidence threshold of 0.5
gives good results without too many false positives.
"""

# Video Configuration
VIDEO_URL = "https://www.youtube.com/watch?v=MNn9qKG2UFI"
VIDEO_FPS = 30
FRAME_SKIP = 2  # Process every nth frame for performance
# TODO: Make frame skip adaptive based on system performance

# Lane Configuration
# NOTE: These boundaries are specific to the demo video
# You'll need to adjust for different road layouts
LANES = {
    1: {
        "name": "Left Lane",
        "color": (0, 255, 0),  # Green
        "y_range": (300, 500),  # Vertical range for lane detection
        "x_range": (0, 640),    # Horizontal range
        "count": 0
    },
    2: {
        "name": "Center Lane", 
        "color": (255, 0, 0),   # Blue
        "y_range": (200, 400),
        "x_range": (0, 640),
        "count": 0
    },
    3: {
        "name": "Right Lane",
        "color": (0, 0, 255),   # Red
        "y_range": (100, 300),
        "x_range": (0, 640),
        "count": 0
    }
}

# Vehicle Detection Configuration
CONFIDENCE_THRESHOLD = 0.5  # This works well, but 0.4 might catch more vehicles
NMS_THRESHOLD = 0.4
VEHICLE_CLASSES = [2, 3, 5, 7]  # COCO classes: car, motorcycle, bus, truck

# Tracking Configuration
TRACKING_ALGORITHM = "SORT"  # Options: "SORT", "DeepSORT" (not implemented yet)
MAX_AGE = 30  # Maximum frames to keep a track without detection
MIN_HITS = 3  # Minimum detections to start tracking
# FIXME: These values might need tuning for different video qualities

# Output Configuration
OUTPUT_VIDEO_PATH = "output_traffic_analysis.mp4"
CSV_OUTPUT_PATH = "traffic_analysis_results.csv"
DEMO_VIDEO_PATH = "demo_traffic_analysis.mp4"

# Performance Configuration
BATCH_SIZE = 1
DEVICE = "cpu"  # "cpu" or "cuda" if available
# TODO: Add GPU detection and automatic device selection
