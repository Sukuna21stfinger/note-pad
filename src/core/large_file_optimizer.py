"""
Large file optimization module for handling large notes efficiently
Provides streaming and chunked processing capabilities
"""

import os
import io
import json
from typing import Iterator, Optional, Dict, Any


class LargeFileOptimizer:
    """Optimizes handling of large note files"""
    
    def __init__(self, chunk_size: int = 65536):  # 64KB chunks
        """
        Initialize large file optimizer
        
        Args:
            chunk_size: Size of chunks for streaming operations
        """
        self.chunk_size = chunk_size
        self.file_cache = {}
    
    def get_file_size_mb(self, file_path: str) -> float:
        """Get file size in megabytes"""
        if os.path.exists(file_path):
            return os.path.getsize(file_path) / (1024 * 1024)
        return 0
    
    def is_large_file(self, file_path: str, threshold_mb: int = 10) -> bool:
        """
        Check if file is considered large
        
        Args:
            file_path: Path to file
            threshold_mb: Threshold in MB (default 10MB)
            
        Returns:
            True if file is larger than threshold
        """
        return self.get_file_size_mb(file_path) > threshold_mb
    
    def read_file_streamed(self, file_path: str) -> Iterator[str]:
        """
        Read file in chunks for memory efficiency
        
        Args:
            file_path: Path to file to read
            
        Yields:
            Chunks of file content
        """
        try:
            with open(file_path, 'r', encoding='utf-8', buffering=self.chunk_size) as f:
                while True:
                    chunk = f.read(self.chunk_size)
                    if not chunk:
                        break
                    yield chunk
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def write_file_streamed(self, file_path: str, content_generator: Iterator[str]) -> bool:
        """
        Write file from generator in chunks
        
        Args:
            file_path: Path to file to write
            content_generator: Generator yielding content chunks
            
        Returns:
            True if successful
        """
        try:
            with open(file_path, 'w', encoding='utf-8', buffering=self.chunk_size) as f:
                for chunk in content_generator:
                    f.write(chunk)
            return True
        except Exception as e:
            print(f"Error writing file: {e}")
            return False
    
    def read_large_file_buffered(self, file_path: str) -> str:
        """
        Read large file with buffering
        
        Args:
            file_path: Path to file
            
        Returns:
            Complete file content
        """
        content_parts = []
        for chunk in self.read_file_streamed(file_path):
            content_parts.append(chunk)
        return ''.join(content_parts)
    
    def process_file_line_by_line(self, file_path: str) -> Iterator[str]:
        """
        Process file line by line for minimal memory usage
        
        Args:
            file_path: Path to file
            
        Yields:
            Lines from the file
        """
        try:
            with open(file_path, 'r', encoding='utf-8', buffering=self.chunk_size) as f:
                for line in f:
                    yield line
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def compress_json_data(self, data: Dict) -> Dict:
        """
        Compress JSON data representation
        
        Args:
            data: JSON data to compress
            
        Returns:
            Compressed data dictionary
        """
        import zlib
        import base64
        
        try:
            json_str = json.dumps(data)
            compressed = zlib.compress(json_str.encode(), level=9)
            encoded = base64.b64encode(compressed).decode()
            
            return {
                'compressed': True,
                'data': encoded,
                'original_size': len(json_str),
                'compressed_size': len(encoded)
            }
        except Exception as e:
            print(f"Error compressing: {e}")
            return data
    
    def decompress_json_data(self, data: Dict) -> Dict:
        """
        Decompress JSON data
        
        Args:
            data: Compressed data dictionary
            
        Returns:
            Decompressed data
        """
        import zlib
        import base64
        
        if not data.get('compressed'):
            return data
        
        try:
            decoded = base64.b64decode(data['data'])
            decompressed = zlib.decompress(decoded).decode()
            return json.loads(decompressed)
        except Exception as e:
            print(f"Error decompressing: {e}")
            return data
    
    def split_large_content(self, content: str, max_length: int = 1000000) -> list:
        """
        Split large content into manageable chunks
        
        Args:
            content: Content to split
            max_length: Maximum length per chunk
            
        Returns:
            List of content chunks
        """
        if len(content) <= max_length:
            return [content]
        
        chunks = []
        for i in range(0, len(content), max_length):
            chunks.append(content[i:i + max_length])
        
        return chunks
    
    def merge_content_chunks(self, chunks: list) -> str:
        """
        Merge content chunks back together
        
        Args:
            chunks: List of content chunks
            
        Returns:
            Merged content
        """
        return ''.join(chunks)
    
    def get_content_statistics(self, content: str) -> Dict[str, Any]:
        """
        Get statistics about content
        
        Args:
            content: Content to analyze
            
        Returns:
            Statistics dictionary
        """
        lines = content.split('\n')
        words = content.split()
        
        # Find longest line
        longest_line = max(lines, key=len) if lines else ""
        
        return {
            'total_bytes': len(content.encode('utf-8')),
            'total_chars': len(content),
            'line_count': len(lines),
            'word_count': len(words),
            'avg_line_length': len(content) / len(lines) if lines else 0,
            'longest_line_length': len(longest_line),
            'empty_lines': sum(1 for line in lines if not line.strip())
        }
    
    def optimize_json_file(self, file_path: str) -> bool:
        """
        Optimize JSON file by removing extra whitespace
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            True if successful
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Write with minimal whitespace
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, separators=(',', ':'), ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error optimizing JSON: {e}")
            return False
    
    def clear_cache(self):
        """Clear any cached data"""
        self.file_cache.clear()

