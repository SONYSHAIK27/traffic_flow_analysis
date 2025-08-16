"""
Lane Analysis Module
Defines lanes and analyzes vehicle positions within each lane
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class LaneAnalyzer:
    def __init__(self, frame_height: int, frame_width: int):
        """
        Initialize lane analyzer
        
        Args:
            frame_height: Height of video frame
            frame_width: Width of video frame
        """
        self.frame_height = frame_height
        self.frame_width = frame_width
        
        # Define lane boundaries (adjustable based on video)
        self.lanes = {
            1: {
                "name": "Left Lane",
                "color": (0, 255, 0),  # Green
                "y_range": (int(frame_height * 0.6), int(frame_height * 0.8)),
                "x_range": (0, frame_width),
                "count": 0,
                "vehicles": set()
            },
            2: {
                "name": "Center Lane", 
                "color": (255, 0, 0),   # Blue
                "y_range": (int(frame_height * 0.4), int(frame_height * 0.6)),
                "x_range": (0, frame_width),
                "count": 0,
                "vehicles": set()
            },
            3: {
                "name": "Right Lane",
                "color": (0, 0, 255),   # Red
                "y_range": (int(frame_height * 0.2), int(frame_height * 0.4)),
                "x_range": (0, frame_width),
                "count": 0,
                "vehicles": set()
            }
        }
        
        logger.info("Lane analyzer initialized")
    
    def assign_vehicle_to_lane(self, vehicle: Dict) -> int:
        """
        Assign a vehicle to a lane based on its position
        
        Args:
            vehicle: Vehicle dictionary with center coordinates
            
        Returns:
            Lane number (1, 2, or 3) or 0 if no lane assigned
        """
        center_x, center_y = vehicle['center']
        
        for lane_num, lane_info in self.lanes.items():
            y_min, y_max = lane_info['y_range']
            x_min, x_max = lane_info['x_range']
            
            if (y_min <= center_y <= y_max and 
                x_min <= center_x <= x_max):
                return lane_num
        
        return 0  # No lane assigned
    
    def update_lane_counts(self, tracked_vehicles: List[Dict]) -> Dict:
        """
        Update lane counts based on tracked vehicles
        
        Args:
            tracked_vehicles: List of currently tracked vehicles
            
        Returns:
            Dictionary with updated lane counts
        """
        # Reset vehicle sets for current frame
        for lane_info in self.lanes.values():
            lane_info['vehicles'].clear()
        
        # Assign vehicles to lanes
        for vehicle in tracked_vehicles:
            lane_num = self.assign_vehicle_to_lane(vehicle)
            if lane_num > 0:
                self.lanes[lane_num]['vehicles'].add(vehicle['track_id'])
        
        # Update counts
        for lane_num, lane_info in self.lanes.items():
            lane_info['count'] = len(lane_info['vehicles'])
        
        return {lane_num: lane_info['count'] for lane_num, lane_info in self.lanes.items()}
    
    def draw_lanes(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw lane boundaries and information on frame
        
        Args:
            frame: Input frame
            
        Returns:
            Frame with drawn lanes
        """
        frame_copy = frame.copy()
        
        for lane_num, lane_info in self.lanes.items():
            y_min, y_max = lane_info['y_range']
            color = lane_info['color']
            name = lane_info['name']
            count = lane_info['count']
            
            # Draw lane boundaries
            cv2.line(frame_copy, (0, y_min), (self.frame_width, y_min), color, 2)
            cv2.line(frame_copy, (0, y_max), (self.frame_width, y_max), color, 2)
            
            # Draw lane label and count
            label = f"{name}: {count}"
            cv2.putText(frame_copy, label, 
                       (10, y_min - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Draw lane number
            cv2.putText(frame_copy, f"Lane {lane_num}", 
                       (10, y_max + 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame_copy
    
    def get_lane_statistics(self) -> Dict:
        """Get current lane statistics"""
        stats = {}
        for lane_num, lane_info in self.lanes.items():
            stats[lane_num] = {
                'name': lane_info['name'],
                'count': lane_info['count'],
                'vehicles': list(lane_info['vehicles'])
            }
        return stats
    
    def reset_counts(self):
        """Reset all lane counts"""
        for lane_info in self.lanes.values():
            lane_info['count'] = 0
            lane_info['vehicles'].clear()
    
    def adjust_lane_boundaries(self, lane_num: int, y_min: int, y_max: int):
        """
        Adjust lane boundaries if needed
        
        Args:
            lane_num: Lane number to adjust
            y_min: New minimum y coordinate
            y_max: New maximum y coordinate
        """
        if lane_num in self.lanes:
            self.lanes[lane_num]['y_range'] = (y_min, y_max)
            logger.info(f"Adjusted lane {lane_num} boundaries: y={y_min}-{y_max}")
