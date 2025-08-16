"""
Data Logging Module
Logs vehicle tracking data to CSV file
"""

import csv
import os
from datetime import datetime
from typing import List, Dict
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class DataLogger:
    def __init__(self, csv_path: str = "traffic_analysis_results.csv"):
        """
        Initialize data logger
        
        Args:
            csv_path: Path to CSV output file
        """
        self.csv_path = csv_path
        self.data_buffer = []
        
        # Create CSV file with headers
        self._create_csv_file()
        
        logger.info(f"Data logger initialized with output file: {csv_path}")
    
    def _create_csv_file(self):
        """Create CSV file with headers"""
        headers = [
            'Vehicle_ID', 'Lane_Number', 'Frame_Count', 'Timestamp',
            'Class_Name', 'Confidence', 'Bbox_X1', 'Bbox_Y1', 'Bbox_X2', 'Bbox_Y2'
        ]
        
        with open(self.csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(headers)
    
    def log_vehicle_data(self, frame_count: int, tracked_vehicles: List[Dict], 
                        lane_counts: Dict, timestamp: str = None):
        """
        Log vehicle data for current frame
        
        Args:
            frame_count: Current frame number
            tracked_vehicles: List of tracked vehicles
            lane_counts: Dictionary of lane counts
            timestamp: Optional timestamp string
        """
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        for vehicle in tracked_vehicles:
            # Determine which lane the vehicle is in
            lane_number = 0
            for lane_num, count in lane_counts.items():
                if vehicle['track_id'] in self._get_lane_vehicles(lane_num, tracked_vehicles):
                    lane_number = lane_num
                    break
            
            # Prepare data row
            data_row = {
                'Vehicle_ID': vehicle['track_id'],
                'Lane_Number': lane_number,
                'Frame_Count': frame_count,
                'Timestamp': timestamp,
                'Class_Name': vehicle['class_name'],
                'Confidence': vehicle['confidence'],
                'Bbox_X1': vehicle['bbox'][0],
                'Bbox_Y1': vehicle['bbox'][1],
                'Bbox_X2': vehicle['bbox'][2],
                'Bbox_Y2': vehicle['bbox'][3]
            }
            
            self.data_buffer.append(data_row)
    
    def _get_lane_vehicles(self, lane_num: int, tracked_vehicles: List[Dict]) -> set:
        """Get set of vehicle IDs in a specific lane"""
        # This is a simplified approach - in practice, you'd use the lane analyzer
        # For now, we'll return all vehicle IDs
        return {vehicle['track_id'] for vehicle in tracked_vehicles}
    
    def flush_buffer(self):
        """Flush data buffer to CSV file"""
        if not self.data_buffer:
            return
        
        try:
            with open(self.csv_path, 'a', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.data_buffer[0].keys())
                
                for row in self.data_buffer:
                    writer.writerow(row)
                
                logger.info(f"Flushed {len(self.data_buffer)} data rows to CSV")
                self.data_buffer.clear()
                
        except Exception as e:
            logger.error(f"Error flushing data buffer: {str(e)}")
    
    def get_summary_statistics(self) -> Dict:
        """
        Get summary statistics from CSV data
        
        Returns:
            Dictionary with summary statistics
        """
        try:
            if not os.path.exists(self.csv_path):
                return {}
            
            df = pd.read_csv(self.csv_path)
            
            if df.empty:
                return {}
            
            # Total vehicles per lane
            lane_counts = df.groupby('Lane_Number')['Vehicle_ID'].nunique().to_dict()
            
            # Vehicle types
            vehicle_types = df['Class_Name'].value_counts().to_dict()
            
            # Time range
            time_range = {
                'start': df['Timestamp'].min(),
                'end': df['Timestamp'].max()
            }
            
            # Total frames processed
            total_frames = df['Frame_Count'].max()
            
            summary = {
                'lane_counts': lane_counts,
                'vehicle_types': vehicle_types,
                'time_range': time_range,
                'total_frames': total_frames,
                'total_vehicles': len(df['Vehicle_ID'].unique())
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary statistics: {str(e)}")
            return {}
    
    def export_summary_report(self, output_path: str = "traffic_summary_report.txt"):
        """
        Export summary report to text file
        
        Args:
            output_path: Path to output report file
        """
        try:
            summary = self.get_summary_statistics()
            
            if not summary:
                logger.warning("No data available for summary report")
                return
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("TRAFFIC FLOW ANALYSIS SUMMARY REPORT\n")
                f.write("=" * 50 + "\n\n")
                
                f.write(f"Total Vehicles Detected: {summary.get('total_vehicles', 0)}\n")
                f.write(f"Total Frames Processed: {summary.get('total_frames', 0)}\n\n")
                
                f.write("VEHICLES PER LANE:\n")
                f.write("-" * 20 + "\n")
                for lane_num, count in summary.get('lane_counts', {}).items():
                    f.write(f"Lane {lane_num}: {count} vehicles\n")
                
                f.write(f"\nVEHICLE TYPES:\n")
                f.write("-" * 20 + "\n")
                for vehicle_type, count in summary.get('vehicle_types', {}).items():
                    f.write(f"{vehicle_type}: {count} vehicles\n")
                
                f.write(f"\nTIME RANGE:\n")
                f.write("-" * 20 + "\n")
                f.write(f"Start: {summary.get('time_range', {}).get('start', 'N/A')}\n")
                f.write(f"End: {summary.get('time_range', {}).get('end', 'N/A')}\n")
            
            logger.info(f"Summary report exported to: {output_path}")
            
        except Exception as e:
            logger.error(f"Error exporting summary report: {str(e)}")
