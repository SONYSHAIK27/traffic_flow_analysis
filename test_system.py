#!/usr/bin/env python3
"""
Test Script for Traffic Flow Analysis System
Tests all components without requiring video processing
"""

import sys
import os
import numpy as np
import cv2

# Add utils directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

# Import all modules at the top level
from video_downloader import VideoDownloader
from vehicle_detector import VehicleDetector
from vehicle_tracker import VehicleTracker
from lane_analyzer import LaneAnalyzer
from data_logger import DataLogger

def test_imports():
    """Test if all modules can be imported correctly"""
    print("🧪 Testing module imports...")
    
    try:
        # Test if classes can be instantiated
        downloader = VideoDownloader()
        detector = VehicleDetector()
        tracker = VehicleTracker()
        analyzer = LaneAnalyzer(480, 640)
        logger = DataLogger("test_output.csv")
        
        print("✅ All modules imported and instantiated successfully")
        return True
        
    except ImportError as e:
        print(f"❌ Failed to import modules: {e}")
        return False
    except Exception as e:
        print(f"❌ Error instantiating modules: {e}")
        return False

def test_component_initialization():
    """Test if all components can be initialized"""
    print("\n🔧 Testing component initialization...")
    
    try:
        # Test VideoDownloader
        downloader = VideoDownloader()
        print("✅ VideoDownloader initialized")
        
        # Test LaneAnalyzer with dummy dimensions
        lane_analyzer = LaneAnalyzer(480, 640)
        print("✅ LaneAnalyzer initialized")
        
        # Test DataLogger
        data_logger = DataLogger("test_output.csv")
        print("✅ DataLogger initialized")
        
        # Clean up test file
        if os.path.exists("test_output.csv"):
            os.remove("test_output.csv")
        
        return True
        
    except Exception as e:
        print(f"❌ Component initialization failed: {e}")
        return False

def test_lane_analysis():
    """Test lane analysis functionality"""
    print("\n🚦 Testing lane analysis...")
    
    try:
        # Create lane analyzer
        lane_analyzer = LaneAnalyzer(480, 640)
        
        # Test lane assignment
        test_vehicle = {
            'center': (320, 300),  # Center of frame
            'track_id': 1
        }
        
        lane_num = lane_analyzer.assign_vehicle_to_lane(test_vehicle)
        print(f"✅ Vehicle assigned to lane: {lane_num}")
        
        # Test lane statistics
        stats = lane_analyzer.get_lane_statistics()
        print(f"✅ Lane statistics generated: {len(stats)} lanes")
        
        return True
        
    except Exception as e:
        print(f"❌ Lane analysis test failed: {e}")
        return False

def test_data_logging():
    """Test data logging functionality"""
    print("\n📊 Testing data logging...")
    
    try:
        # Create data logger
        data_logger = DataLogger("test_log.csv")
        
        # Test data logging
        test_data = [{
            'track_id': 1,
            'bbox': [100, 100, 200, 200],
            'confidence': 0.8,
            'class_id': 2,
            'class_name': 'car',
            'center': (150, 150)
        }]
        
        lane_counts = {1: 1, 2: 0, 3: 0}
        
        data_logger.log_vehicle_data(1, test_data, lane_counts)
        data_logger.flush_buffer()
        
        print("✅ Data logging test passed")
        
        # Clean up test file
        if os.path.exists("test_log.csv"):
            os.remove("test_log.csv")
        
        return True
        
    except Exception as e:
        print(f"❌ Data logging test failed: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n⚙️  Testing configuration...")
    
    try:
        import config
        
        # Check if required config variables exist
        required_vars = [
            'VIDEO_URL', 'LANES', 'CONFIDENCE_THRESHOLD', 
            'TRACKING_ALGORITHM', 'OUTPUT_VIDEO_PATH'
        ]
        
        for var in required_vars:
            if hasattr(config, var):
                print(f"✅ Config variable '{var}' found")
            else:
                print(f"❌ Config variable '{var}' missing")
                return False
        
        print("✅ Configuration test passed")
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def create_test_image():
    """Create a test image for testing"""
    print("\n🖼️  Creating test image...")
    
    try:
        # Create a simple test image
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Draw some test shapes
        cv2.rectangle(img, (100, 100), (200, 200), (0, 255, 0), 2)
        cv2.rectangle(img, (300, 150), (400, 250), (255, 0, 0), 2)
        cv2.rectangle(img, (500, 200), (600, 300), (0, 0, 255), 2)
        
        # Save test image
        cv2.imwrite('test_image.jpg', img)
        print("✅ Test image created: test_image.jpg")
        
        return True
        
    except Exception as e:
        print(f"❌ Test image creation failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚗 TRAFFIC FLOW ANALYSIS SYSTEM - COMPONENT TESTS")
    print("=" * 55)
    
    tests = [
        ("Module Imports", test_imports),
        ("Component Initialization", test_component_initialization),
        ("Lane Analysis", test_lane_analysis),
        ("Data Logging", test_data_logging),
        ("Configuration", test_configuration),
        ("Test Image Creation", create_test_image)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print("\n" + "="*55)
    print(f"📊 TEST RESULTS: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready for use.")
        print("\n🚀 To run the full system:")
        print("   python main.py")
        print("\n🎬 To run the demo:")
        print("   python demo_script.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1
    
    # Clean up test files
    cleanup_files = ['test_image.jpg']
    for file in cleanup_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"🧹 Cleaned up: {file}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
