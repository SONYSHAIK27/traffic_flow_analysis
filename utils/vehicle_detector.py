"""
Vehicle Detection Module
Uses YOLOv8 for vehicle detection in video frames

The YOLOv8 model works really well for this. I tried YOLOv5 first but
v8 has better accuracy and is easier to use with the ultralytics library.
"""

import cv2
import numpy as np
from ultralytics import YOLO
import logging
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)

class VehicleDetector:
    def __init__(self, confidence_threshold: float = 0.5, model_path: str = "yolov8n.pt"):
        """
        Initialize vehicle detector with YOLOv8 model
        
        Args:
            confidence_threshold: Minimum confidence for detection
            model_path: Path to YOLO model file
        """
        self.confidence_threshold = confidence_threshold
        self.model_path = model_path
        
        # Load YOLO model
        try:
            self.model = YOLO(model_path)
            logger.info(f"Vehicle detector initialized with model: {model_path}")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {str(e)}")
            raise
        
        # Vehicle classes from COCO dataset
        # These are the classes we care about for traffic analysis
        self.vehicle_classes = [2, 3, 5, 7]  # car, motorcycle, bus, truck
        
        # TODO: Maybe add support for other vehicle types like vans, trucks
        # Current classes cover most traffic scenarios
    
    def detect_vehicles(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect vehicles in a single frame
        
        Args:
            frame: Input video frame
            
        Returns:
            List of vehicle detections with bounding boxes and confidence
        """
        try:
            # Run YOLO inference
            results = self.model(frame, verbose=False)
            
            vehicle_detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get detection details
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # Only process vehicle classes
                        if class_id in self.vehicle_classes and confidence >= self.confidence_threshold:
                            vehicle_detections.append({
                                'bbox': [int(x1), int(y1), int(x2), int(y2)],
                                'confidence': float(confidence),
                                'class_id': class_id,
                                'class_name': self._get_class_name(class_id)
                            })
            
            return vehicle_detections
            
        except Exception as e:
            logger.error(f"Error during vehicle detection: {str(e)}")
            return []
    
    def _get_class_name(self, class_id: int) -> str:
        """Get human-readable class name"""
        class_names = {
            2: 'car',
            3: 'motorcycle', 
            5: 'bus',
            7: 'truck'
        }
        return class_names.get(class_id, 'unknown')
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw vehicle detections on frame
        
        Args:
            frame: Input frame
            detections: List of vehicle detections
            
        Returns:
            Frame with detection overlays
        """
        annotated_frame = frame.copy()
        
        for detection in detections:
            bbox = detection['bbox']
            confidence = detection['confidence']
            class_name = detection['class_name']
            
            # Draw bounding box
            cv2.rectangle(annotated_frame, 
                         (bbox[0], bbox[1]), (bbox[2], bbox[3]), 
                         (0, 255, 0), 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(annotated_frame, label, 
                       (bbox[0], bbox[1] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Draw center point for tracking
            center_x = (bbox[0] + bbox[2]) // 2
            center_y = (bbox[1] + bbox[3]) // 2
            cv2.circle(annotated_frame, (center_x, center_y), 3, (0, 255, 255), -1)
        
        return annotated_frame
