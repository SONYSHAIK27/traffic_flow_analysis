"""
Vehicle Tracking Module
Uses a simple custom tracking algorithm to track vehicles across frames

Note: Originally tried to use sort-python but it had compatibility issues
with Python 3.13.7, so I built this custom tracker instead.
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class SimpleTracker:
    """Simple custom tracker for vehicles - built this when external libs failed"""
    
    def __init__(self, max_age: int = 30, min_hits: int = 3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.tracks = {}  # track_id -> track_info
        self.next_id = 1
        
        # TODO: Maybe add Kalman filter later for better prediction
        # Current IoU-based approach works but could be improved
        
    def update(self, detections: List[List]) -> np.ndarray:
        """
        Update tracks with new detections
        
        Args:
            detections: List of [x1, y1, x2, y2, confidence] arrays
            
        Returns:
            Array of [x1, y1, x2, y2, track_id] for active tracks
        """
        if not detections:
            # No detections, update existing tracks
            active_tracks = []
            for track_id, track in self.tracks.items():
                track['age'] += 1
                if track['age'] < self.max_age:
                    active_tracks.append([*track['bbox'], track_id])
                else:
                    del self.tracks[track_id]  # Track expired
            return np.array(active_tracks) if active_tracks else np.empty((0, 5))
        
        # Convert detections to numpy array
        detections = np.array(detections)
        
        # If no existing tracks, create new ones
        if not self.tracks:
            for det in detections:
                self.tracks[self.next_id] = {
                    'bbox': det[:4],
                    'age': 0,
                    'hits': 1
                }
                self.next_id += 1
        else:
            # Match detections to existing tracks
            matched_dets = set()
            matched_tracks = set()
            
            for det in detections:
                best_iou = 0
                best_track_id = None
                
                for track_id, track in self.tracks.items():
                    if track_id in matched_tracks:
                        continue
                    
                    iou = self._calculate_iou(det[:4], track['bbox'])
                    # FIXME: 0.3 threshold might be too low for some videos
                    # Need to make this configurable
                    if iou > best_iou and iou > 0.3:  # IoU threshold
                        best_iou = iou
                        best_track_id = track_id
                
                if best_track_id is not None:
                    # Update existing track
                    self.tracks[best_track_id]['bbox'] = det[:4]
                    self.tracks[best_track_id]['age'] = 0
                    self.tracks[best_track_id]['hits'] += 1
                    matched_dets.add(tuple(det))
                    matched_tracks.add(best_track_id)
                else:
                    # Create new track
                    self.tracks[self.next_id] = {
                        'bbox': det[:4],
                        'age': 0,
                        'hits': 1
                    }
                    self.next_id += 1
            
            # Update unmatched tracks
            for track_id, track in self.tracks.items():
                if track_id not in matched_tracks:
                    track['age'] += 1
        
        # Return active tracks
        active_tracks = []
        for track_id, track in self.tracks.items():
            if track['age'] < self.max_age and track['hits'] >= self.min_hits:
                active_tracks.append([*track['bbox'], track_id])
        
        return np.array(active_tracks) if active_tracks else np.empty((0, 5))
    
    def _calculate_iou(self, bbox1: List[float], bbox2: List[float]) -> float:
        """Calculate Intersection over Union between two bounding boxes"""
        x1 = max(bbox1[0], bbox2[0])
        y1 = max(bbox1[1], bbox2[1])
        x2 = min(bbox1[2], bbox2[2])
        y2 = min(bbox1[3], bbox2[3])
        
        if x2 < x1 or y2 < y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        area2 = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0

class VehicleTracker:
    def __init__(self, max_age: int = 30, min_hits: int = 3):
        """
        Initialize vehicle tracker with custom tracking algorithm
        
        Args:
            max_age: Maximum frames to keep a track without detection
            min_hits: Minimum detections to start tracking
        """
        self.tracker = SimpleTracker(max_age=max_age, min_hits=min_hits)
        self.tracked_vehicles = {}  # Track ID -> vehicle info
        
        logger.info("Vehicle tracker initialized with custom tracking algorithm")
    
    def update_tracks(self, detections: List[Dict]) -> List[Dict]:
        """
        Update vehicle tracks with new detections
        
        Args:
            detections: List of vehicle detections
            
        Returns:
            List of tracked vehicles with updated information
        """
        try:
            if not detections:
                # No detections, update tracker with empty array
                tracked_objects = self.tracker.update([])
                return []
            
            # Convert detections to format expected by tracker
            detection_array = []
            for detection in detections:
                bbox = detection['bbox']
                # Tracker expects [x1, y1, x2, y2, confidence]
                detection_array.append([
                    bbox[0], bbox[1], bbox[2], bbox[3], 
                    detection['confidence']
                ])
            
            # Update tracker
            tracked_objects = self.tracker.update(detection_array)
            
            # Process tracked objects
            tracked_vehicles = []
            for track in tracked_objects:
                x1, y1, x2, y2, track_id = track
                track_id = int(track_id)
                
                # Find corresponding detection
                detection = self._find_matching_detection(
                    [x1, y1, x2, y2], detections
                )
                
                if detection:
                    tracked_vehicle = {
                        'track_id': track_id,
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': detection['confidence'],
                        'class_id': detection['class_id'],
                        'class_name': detection['class_name'],
                        'center': self._calculate_center(x1, y1, x2, y2)
                    }
                    
                    tracked_vehicles.append(tracked_vehicle)
                    
                    # Update tracked vehicles dictionary
                    self.tracked_vehicles[track_id] = tracked_vehicle
            
            return tracked_vehicles
            
        except Exception as e:
            logger.error(f"Error in track update: {str(e)}")
            return []
    
    def _find_matching_detection(self, bbox: List[float], detections: List[Dict]) -> Dict:
        """Find detection that matches the tracked bbox"""
        for detection in detections:
            det_bbox = detection['bbox']
            # Simple IoU-based matching
            if self._calculate_iou(bbox, det_bbox) > 0.5:
                return detection
        return None
    
    def _calculate_iou(self, bbox1: List[float], bbox2: List[float]) -> float:
        """Calculate Intersection over Union between two bounding boxes"""
        x1 = max(bbox1[0], bbox2[0])
        y1 = max(bbox1[1], bbox2[1])
        x2 = min(bbox1[2], bbox2[2])
        y2 = min(bbox1[3], bbox2[3])
        
        if x2 < x1 or y2 < y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        area2 = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _calculate_center(self, x1: float, y1: float, x2: float, y2: float) -> Tuple[int, int]:
        """Calculate center point of bounding box"""
        center_x = int((x1 + x2) / 2)
        center_y = int((y1 + y2) / 2)
        return (center_x, center_y)
    
    def draw_tracks(self, frame: np.ndarray, tracked_vehicles: List[Dict]) -> np.ndarray:
        """
        Draw tracked vehicles on frame
        
        Args:
            frame: Input frame
            tracked_vehicles: List of tracked vehicles
            
        Returns:
            Frame with drawn tracks
        """
        frame_copy = frame.copy()
        
        for vehicle in tracked_vehicles:
            bbox = vehicle['bbox']
            track_id = vehicle['track_id']
            class_name = vehicle['class_name']
            
            # Draw bounding box with track ID
            cv2.rectangle(frame_copy, 
                         (bbox[0], bbox[1]), 
                         (bbox[2], bbox[3]), 
                         (255, 0, 0), 2)
            
            # Draw track ID and class
            label = f"ID:{track_id} {class_name}"
            cv2.putText(frame_copy, label, 
                       (bbox[0], bbox[1] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            
            # Draw center point
            center = vehicle['center']
            cv2.circle(frame_copy, center, 3, (0, 255, 255), -1)
        
        return frame_copy
    
    def get_tracked_vehicle(self, track_id: int) -> Dict:
        """Get tracked vehicle by ID"""
        return self.tracked_vehicles.get(track_id)
    
    def clear_tracks(self):
        """Clear all tracked vehicles"""
        self.tracked_vehicles.clear()
        self.tracker = SimpleTracker()  # Reset tracker
