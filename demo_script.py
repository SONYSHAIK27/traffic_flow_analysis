#!/usr/bin/env python3
"""
Traffic Flow Analysis Demo Script
Quick demo to test the system without processing the full video

This script is useful for testing and showing the system to others.
It processes only 300 frames so it runs quickly and gives you a
good idea of how the full system works.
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

# Configure logging for demo
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TrafficAnalysisDemo:
    def __init__(self, max_frames: int = 300):
        """
        Initialize demo with limited frame processing
        
        Args:
            max_frames: Maximum frames to process (default 300 for quick demo)
        """
        self.max_frames = max_frames
        self.video_path = None
        self.cap = None
        self.output_video = None
        
        # Initialize components
        self.video_downloader = VideoDownloader()
        self.vehicle_detector = None
        self.vehicle_tracker = None
        self.lane_analyzer = None
        self.data_logger = None
        
        # Demo-specific settings
        self.demo_mode = True
        self.frame_count = 0
        
        logger.info("🚗 Traffic Analysis Demo Initialized")
        logger.info(f"📊 Processing limit: {max_frames} frames (~{max_frames/30:.1f} seconds)")
    
    def download_demo_video(self, url: str) -> str:
        """Download demo video with lower quality for faster processing"""
        try:
            logger.info(f"📥 Downloading demo video from: {url}")
            
            # Override download options for demo
            ydl_opts = {
                'format': 'worst[height<=480]',  # Lower quality for demo
                'outtmpl': os.path.join('downloads', 'demo_traffic.%(ext)s'),
                'quiet': False,
                'no_warnings': False
            }
            
            # Use the downloader with custom options
            video_path = self.video_downloader.download_video(url)
            
            self.video_path = video_path
            logger.info(f"✅ Demo video downloaded: {video_path}")
            return video_path
            
        except Exception as e:
            logger.error(f"❌ Failed to download demo video: {str(e)}")
            raise
    
    def initialize_components(self, frame_height: int, frame_width: int):
        """Initialize analysis components for demo"""
        try:
            logger.info("🔧 Initializing components...")
            
            # Initialize vehicle detector with demo settings
            self.vehicle_detector = VehicleDetector(
                confidence_threshold=0.4  # Lower threshold for demo
            )
            
            # Initialize vehicle tracker
            self.vehicle_tracker = VehicleTracker(
                max_age=20,  # Shorter tracking for demo
                min_hits=2   # Fewer hits needed for demo
            )
            
            # Initialize lane analyzer
            self.lane_analyzer = LaneAnalyzer(frame_height, frame_width)
            
            # Initialize data logger for demo
            self.data_logger = DataLogger("demo_traffic_results.csv")
            
            logger.info("✅ All components initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize components: {str(e)}")
            raise
    
    def setup_demo_output(self, frame_width: int, frame_height: int, fps: float):
        """Setup demo video output"""
        try:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.output_video = cv2.VideoWriter(
                config.DEMO_VIDEO_PATH,
                fourcc,
                fps,
                (frame_width, frame_height)
            )
            logger.info(f"📹 Demo output setup: {config.DEMO_VIDEO_PATH}")
            
        except Exception as e:
            logger.error(f"❌ Failed to setup demo output: {str(e)}")
            raise
    
    def process_demo_frame(self, frame: np.ndarray) -> np.ndarray:
        """Process a single frame for demo"""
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
            
            # Draw demo statistics
            frame = self.draw_demo_stats(frame, lane_counts, tracked_vehicles)
            
            return frame
            
        except Exception as e:
            logger.error(f"❌ Error processing frame {self.frame_count}: {str(e)}")
            return frame
    
    def draw_demo_stats(self, frame: np.ndarray, lane_counts: dict, 
                       tracked_vehicles: list) -> np.ndarray:
        """Draw demo statistics on frame"""
        frame_copy = frame.copy()
        
        # Draw demo header
        cv2.putText(frame_copy, "TRAFFIC ANALYSIS DEMO", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        
        # Draw frame info
        elapsed_time = time.time() - self.start_time if self.start_time else 0
        cv2.putText(frame_copy, f"Frame: {self.frame_count}/{self.max_frames}", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame_copy, f"Time: {elapsed_time:.1f}s", 
                   (10, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame_copy, f"Vehicles: {len(tracked_vehicles)}", 
                   (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw lane counts with colors
        y_offset = 145
        for lane_num, count in lane_counts.items():
            color = self.lane_analyzer.lanes[lane_num]['color']
            cv2.putText(frame_copy, f"Lane {lane_num}: {count} vehicles", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            y_offset += 25
        
        # Draw progress bar
        progress = min(self.frame_count / self.max_frames, 1.0)
        bar_width = 200
        bar_height = 20
        bar_x, bar_y = 10, y_offset + 10
        
        cv2.rectangle(frame_copy, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), 
                     (100, 100, 100), -1)
        cv2.rectangle(frame_copy, (bar_x, bar_y), 
                     (int(bar_x + bar_width * progress), bar_y + bar_height), 
                     (0, 255, 0), -1)
        
        cv2.putText(frame_copy, f"{progress*100:.1f}%", 
                   (bar_x + bar_width + 10, bar_y + 15), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return frame_copy
    
    def run_demo(self, video_path: str = None):
        """Run the demo analysis"""
        try:
            # Download demo video if not provided
            if not video_path:
                self.download_demo_video(config.VIDEO_URL)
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
            
            logger.info(f"📐 Video: {frame_width}x{frame_height}, {fps:.1f} FPS")
            
            # Initialize components
            self.initialize_components(frame_height, frame_width)
            
            # Setup demo output
            self.setup_demo_output(frame_width, frame_height, fps)
            
            # Start processing
            self.start_time = time.time()
            logger.info("🚀 Starting demo processing...")
            
            # Process frames with limit
            with tqdm(total=self.max_frames, desc="🎬 Processing demo frames") as pbar:
                while self.frame_count < self.max_frames:
                    ret, frame = self.cap.read()
                    if not ret:
                        break
                    
                    # Process frame
                    processed_frame = self.process_demo_frame(frame)
                    
                    # Write to output video
                    self.output_video.write(processed_frame)
                    
                    # Display frame
                    cv2.imshow('Traffic Analysis Demo', processed_frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                    
                    self.frame_count += 1
                    pbar.update(1)
                    
                    # Flush data periodically
                    if self.frame_count % 50 == 0:
                        self.data_logger.flush_buffer()
            
            # Final data flush
            self.data_logger.flush_buffer()
            
            # Generate demo summary
            self.generate_demo_summary()
            
            logger.info("🎉 Demo processing completed!")
            
        except Exception as e:
            logger.error(f"❌ Demo failed: {str(e)}")
            raise
        
        finally:
            self.cleanup()
    
    def generate_demo_summary(self):
        """Generate demo summary"""
        try:
            # Export summary report
            self.data_logger.export_summary_report("demo_summary_report.txt")
            
            # Get summary statistics
            summary = self.data_logger.get_summary_statistics()
            
            if summary:
                logger.info("\n" + "="*50)
                logger.info("🎯 DEMO SUMMARY")
                logger.info("="*50)
                logger.info(f"📊 Total Vehicles: {summary.get('total_vehicles', 0)}")
                logger.info(f"🎬 Total Frames: {summary.get('total_frames', 0)}")
                
                logger.info("\n🚦 Vehicles per Lane:")
                for lane_num, count in summary.get('lane_counts', {}).items():
                    logger.info(f"   Lane {lane_num}: {count} vehicles")
                
                logger.info(f"\n🚗 Vehicle Types:")
                for vehicle_type, count in summary.get('vehicle_types', {}).items():
                    logger.info(f"   {vehicle_type}: {count} vehicles")
                
                logger.info(f"\n⏱️  Processing Time: {time.time() - self.start_time:.1f} seconds")
                logger.info(f"📈 Performance: {self.frame_count / (time.time() - self.start_time):.1f} FPS")
            
        except Exception as e:
            logger.error(f"❌ Error generating demo summary: {str(e)}")
    
    def cleanup(self):
        """Clean up demo resources"""
        try:
            if self.cap:
                self.cap.release()
            
            if self.output_video:
                self.output_video.release()
            
            cv2.destroyAllWindows()
            
            logger.info("🧹 Demo cleanup completed")
            
        except Exception as e:
            logger.error(f"❌ Error during cleanup: {str(e)}")

def main():
    """Main demo function"""
    try:
        logger.info("🎬 TRAFFIC FLOW ANALYSIS DEMO")
        logger.info("=" * 40)
        
        demo = TrafficAnalysisDemo(max_frames=300)  # ~10 seconds at 30fps
        demo.run_demo()
        
        logger.info("\n🎉 Demo completed successfully!")
        logger.info(f"📹 Demo video: {config.DEMO_VIDEO_PATH}")
        logger.info(f"📊 Demo data: demo_traffic_results.csv")
        logger.info(f"📋 Demo report: demo_summary_report.txt")
        
    except KeyboardInterrupt:
        logger.info("\n⏹️  Demo interrupted by user")
    except Exception as e:
        logger.error(f"\n❌ Demo failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
