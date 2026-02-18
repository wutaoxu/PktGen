"""Large packet handling utilities.

Provides utilities for handling packets larger than memory limits
through chunking and streaming approaches.
"""

from typing import Generator, List, Optional


class LargePacketHandler:
    """Handle large packets through chunking and streaming.
    
    Attributes:
        CHUNK_SIZE: Default chunk size for processing (1MB).
        MEMORY_LIMIT: Memory limit for deciding streaming mode (100MB).
    """
    
    CHUNK_SIZE = 1024 * 1024  # 1MB
    MEMORY_LIMIT = 100 * 1024 * 1024  # 100MB
    
    @classmethod
    def should_use_streaming(cls, packet_size: int) -> bool:
        """Check if packet size requires streaming mode.
        
        Args:
            packet_size: Size of packet in bytes.
            
        Returns:
            True if streaming should be used.
        """
        return packet_size > cls.MEMORY_LIMIT
    
    @classmethod
    def chunk_data(cls, data: bytes, chunk_size: Optional[int] = None) -> Generator[bytes, None, None]:
        """Split data into chunks.
        
        Args:
            data: Data to chunk.
            chunk_size: Size of each chunk (default: CHUNK_SIZE).
            
        Yields:
            Chunks of data.
        """
        size = chunk_size or cls.CHUNK_SIZE
        for i in range(0, len(data), size):
            yield data[i:i + size]
    
    @classmethod
    def create_preview(cls, data: bytes, max_size: int = 1024) -> bytes:
        """Create a preview of large data.
        
        Args:
            data: Original data.
            max_size: Maximum preview size.
            
        Returns:
            Preview data (truncated if necessary).
        """
        if len(data) <= max_size:
            return data
        return data[:max_size]
    
    @classmethod
    def format_size(cls, size: int) -> str:
        """Format byte size to human readable string.
        
        Args:
            size: Size in bytes.
            
        Returns:
            Human readable string (e.g., '1.5 MB').
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
