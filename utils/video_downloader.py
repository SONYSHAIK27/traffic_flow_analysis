"""
Video Downloader Utility
Downloads videos from YouTube URLs for processing
"""

import os
import yt_dlp
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoDownloader:
    def __init__(self, output_dir: str = "downloads"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def download_video(self, url: str, filename: Optional[str] = None) -> str:
        """
        Download video from YouTube URL
        
        Args:
            url: YouTube video URL
            filename: Optional custom filename
            
        Returns:
            Path to downloaded video file
        """
        try:
            ydl_opts = {
                'format': 'best[height<=720]',  # Limit to 720p for performance
                'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
                'quiet': False,
                'no_warnings': False
            }
            
            if filename:
                ydl_opts['outtmpl'] = os.path.join(self.output_dir, f'{filename}.%(ext)s')
            
            logger.info(f"Downloading video from: {url}")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_path = ydl.prepare_filename(info)
                
            logger.info(f"Video downloaded successfully: {video_path}")
            return video_path
            
        except Exception as e:
            logger.error(f"Error downloading video: {str(e)}")
            raise
    
    def get_video_info(self, url: str) -> dict:
        """
        Get video information without downloading
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary containing video information
        """
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info
                
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            raise
