#!/usr/bin/env python3
"""
Traffic Flow Analysis System
Main script for analyzing traffic flow using computer vision

Started this project to learn computer vision and ended up building
a full traffic analysis system. The tracking was tricky - had to build
my own when the external libraries didn't work.
"""

import cv2
import numpy as np
import os
import sys
import time
from datetime import datetime
import logging
from tqdm import tqdm

# Add utils directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from video_downloader import VideoDownloader
from vehicle_detector import VehicleDetector
from vehicle_tracker import VehicleTracker
from lane_analyzer import LaneAnalyzer
from data_logger import DataLogger
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('traffic_analysis.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TrafficFlowAnalyzer:
    def __init__(self):
        """Initialize the traffic flow analyzer"""
        self.video_path = None
        self.cap = None
        self.output_video = None
        
        # Initialize components
        self.video_downloader = VideoDownloader()
        self.vehicle_detector = None
        self.vehicle_tracker = None
        self.lane_analyzer = None
        self.data_logger = None
        
        # Statistics
        self.frame_count = 0
        self.total_vehicles = 0
        self.start_time = None
        
        logger.info("Traffic Flow Analyzer initialized")
    
    def download_video(self, url: str) -> str:
        """
        Download video from YouTube URL
        
        Args:
            url: YouTube video URL
            
        Returns:
            Path to downloaded video file
        """
        try:
            logger.info(f"Downloading video from: {url}")
            video_path = self.video_downloader.download_video(url)
            self.video_path = video_path
            logger.info(f"Video downloaded successfully: {video_path}")
            return video_path
            
        except Exception as e:
            logger.error(f"Failed to download video: {str(e)}")
            raise
    
    def initialize_components(self, frame_height: int, frame_width: int):
        """
        Initialize all analysis components
        
        Args:
            frame_height: Video frame height
            frame_width: Video frame width
        """
        try:
            # Initialize vehicle detector
            self.vehicle_detector = VehicleDetector(
                confidence_threshold=config.CONFIDENCE_THRESHOLD
            )
            
            # Initialize vehicle tracker
            self.vehicle_tracker = VehicleTracker(
                max_age=config.MAX_AGE,
                min_hits=config.MIN_HITS
            )
            
            # Initialize lane analyzer
            self.lane_analyzer = LaneAnalyzer(frame_height, frame_width)
            
            # Initialize data logger
            self.data_logger = DataLogger(config.CSV_OUTPUT_PATH)
            
            logger.info("All components initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize components: {str(e)}")
            raise
    
    def setup_video_output(self, frame_width: int, frame_height: int, fps: float):
        """
        Setup video output writer
        
        Args:
            frame_width: Frame width
            frame_height: Frame height
            fps: Frames per second
        """
        try:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.output_video = cv2.VideoWriter(
                config.OUTPUT_VIDEO_PATH,
                fourcc,
                fps,
                (frame_width, frame_height)
            )
            logger.info(f"Video output setup: {config.OUTPUT_VIDEO_PATH}")
            
        except Exception as e:
            logger.error(f"Failed to setup video output: {str(e)}")
            raise
    
    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Process a single frame
        
        Args:
            frame: Input frame
            
        Returns:
            Processed frame with annotations
        """
        try:
            # Detect vehicles
            detections = self.vehicle_detector.detect_vehicles(frame)
            
            # Update vehicle tracks
            tracked_vehicles = self.vehicle_tracker.update_tracks(detections)
            
            # Update lane counts
            lane_counts = self.lane_analyzer.update_lane_counts(tracked_vehicles)
            
            # Log data
            self.data_logger.log_vehicle_data(
                self.frame_count, tracked_vehicles, lane_counts
            )
            
            # Draw annotations
            frame = self.vehicle_tracker.draw_tracks(frame, tracked_vehicles)
            frame = self.lane_analyzer.draw_lanes(frame)
            
            # Draw statistics
            frame = self.draw_statistics(frame, lane_counts, tracked_vehicles)
            
            return frame
            
        except Exception as e:
            logger.error(f"Error processing frame {self.frame_count}: {str(e)}")
            return frame
    
    def draw_statistics(self, frame: np.ndarray, lane_counts: dict, 
                       tracked_vehicles: list) -> np.ndarray:
        """
        Draw statistics on frame
        
        Args:
            frame: Input frame
            lane_counts: Lane count dictionary
            tracked_vehicles: List of tracked vehicles
            
        Returns:
            Frame with statistics drawn
        """
        frame_copy = frame.copy()
        
        # Draw frame count and processing time
        elapsed_time = time.time() - self.start_time if self.start_time else 0
        
        cv2.putText(frame_copy, f"Frame: {self.frame_count}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame_copy, f"Time: {elapsed_time:.1f}s", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame_copy, f"Vehicles: {len(tracked_vehicles)}", 
                   (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw lane counts
        y_offset = 130
        for lane_num, count in lane_counts.items():
            color = self.lane_analyzer.lanes[lane_num]['color']
            cv2.putText(frame_copy, f"Lane {lane_num}: {count}", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            y_offset += 25
        
        return frame_copy
    
    def run_analysis(self, video_path: str = None):
        """
        Run the complete traffic flow analysis
        
        Args:
            video_path: Optional path to video file (if not downloading)
        """
        try:
            # Download video if not provided
            if not video_path:
                self.download_video(config.VIDEO_URL)
            else:
                self.video_path = video_path
            
            # Open video
            self.cap = cv2.VideoCapture(self.video_path)
            if not self.cap.isOpened():
                raise ValueError(f"Could not open video: {self.video_path}")
            
            # Get video properties
            frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            logger.info(f"Video properties: {frame_width}x{frame_height}, {fps} FPS, {total_frames} frames")
            
            # Initialize components
            self.initialize_components(frame_height, frame_width)
            
            # Setup video output
            self.setup_video_output(frame_width, frame_height, fps)
            
            # Start processing
            self.start_time = time.time()
            logger.info("Starting video processing...")
            
            # Process frames
            with tqdm(total=total_frames, desc="Processing frames") as pbar:
                while True:
                    ret, frame = self.cap.read()
                    if not ret:
                        break
                    
                    # Process every nth frame for performance
                    if self.frame_count % config.FRAME_SKIP == 0:
                        # Process frame
                        processed_frame = self.process_frame(frame)
                        
                        # Write to output video
                        self.output_video.write(processed_frame)
                        
                        # Display frame (optional)
                        cv2.imshow('Traffic Analysis', processed_frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                    else:
                        # Skip frame but still write to output
                        self.output_video.write(frame)
                    
                    self.frame_count += 1
                    pbar.update(1)
                    
                    # Flush data buffer periodically
                    if self.frame_count % 100 == 0:
                        self.data_logger.flush_buffer()
            
            # Final data flush
            self.data_logger.flush_buffer()
            
            # Generate summary
            self.generate_summary()
            
            logger.info("Video processing completed successfully")
            
        except Exception as e:
            logger.error(f"Error during analysis: {str(e)}")
            raise
        
        finally:
            self.cleanup()
    
    def generate_summary(self):
        """Generate and display analysis summary"""
        try:
            # Export summary report
            self.data_logger.export_summary_report()
            
            # Get summary statistics
            summary = self.data_logger.get_summary_statistics()
            
            if summary:
                logger.info("=== TRAFFIC ANALYSIS SUMMARY ===")
                logger.info(f"Total Vehicles: {summary.get('total_vehicles', 0)}")
                logger.info(f"Total Frames: {summary.get('total_frames', 0)}")
                
                logger.info("\nVehicles per Lane:")
                for lane_num, count in summary.get('lane_counts', {}).items():
                    logger.info(f"  Lane {lane_num}: {count} vehicles")
                
                logger.info(f"\nVehicle Types:")
                for vehicle_type, count in summary.get('vehicle_types', {}).items():
                    logger.info(f"  {vehicle_type}: {count} vehicles")
                
                logger.info(f"\nTime Range: {summary.get('time_range', {}).get('start', 'N/A')} to {summary.get('time_range', {}).get('end', 'N/A')}")
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.cap:
                self.cap.release()
            
            if self.output_video:
                self.output_video.release()
            
            cv2.destroyAllWindows()
            
            logger.info("Cleanup completed")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")

def main():
    """Main function"""
    try:
        analyzer = TrafficFlowAnalyzer()
        analyzer.run_analysis()
        
        logger.info("Traffic flow analysis completed successfully!")
        logger.info(f"Output video: {config.OUTPUT_VIDEO_PATH}")
        logger.info(f"CSV data: {config.CSV_OUTPUT_PATH}")
        
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
