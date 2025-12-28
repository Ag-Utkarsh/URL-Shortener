"""
Snowflake ID generator for unique, distributed IDs.

Structure (64 bits total):
- 1 bit: sign (always 0)
- 41 bits: timestamp (milliseconds since custom epoch)
- 10 bits: machine ID (0-1023)
- 12 bits: sequence number (0-4095)

This provides:
- ~69 years of unique IDs
- Up to 1024 machines
- Up to 4096 IDs per millisecond per machine
"""

import time
import threading
from app.config import get_settings

# Custom epoch: January 1, 2024 00:00:00 UTC
EPOCH = 1704067200000  # milliseconds

# Bit allocation
MACHINE_ID_BITS = 10
SEQUENCE_BITS = 12

# Max values
MAX_MACHINE_ID = (1 << MACHINE_ID_BITS) - 1  # 1023
MAX_SEQUENCE = (1 << SEQUENCE_BITS) - 1  # 4095

# Bit shifts
MACHINE_ID_SHIFT = SEQUENCE_BITS
TIMESTAMP_SHIFT = SEQUENCE_BITS + MACHINE_ID_BITS


class SnowflakeGenerator:
    """Thread-safe Snowflake ID generator."""
    
    def __init__(self, machine_id: int = None):
        """
        Initialize generator with machine ID.
        
        Args:
            machine_id: Unique machine identifier (0-1023)
        """
        settings = get_settings()
        machine_id = machine_id if machine_id is not None else settings.machine_id
        
        if not 0 <= machine_id <= MAX_MACHINE_ID:
            raise ValueError(f"Machine ID must be between 0 and {MAX_MACHINE_ID}")
        
        self.machine_id = machine_id
        self.sequence = 0
        self.last_timestamp = -1
        self._lock = threading.Lock()
    
    def _current_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        return int(time.time() * 1000)
    
    def _wait_for_next_millis(self, last_timestamp: int) -> int:
        """Wait until next millisecond."""
        timestamp = self._current_timestamp()
        while timestamp <= last_timestamp:
            timestamp = self._current_timestamp()
        return timestamp
    
    def generate(self) -> int:
        """
        Generate a unique Snowflake ID.
        
        Returns:
            64-bit unique ID
            
        Raises:
            Exception: If clock moves backwards
        """
        with self._lock:
            timestamp = self._current_timestamp()
            
            # Clock moved backwards - this shouldn't happen
            if timestamp < self.last_timestamp:
                raise Exception(
                    f"Clock moved backwards. Refusing to generate ID for "
                    f"{self.last_timestamp - timestamp} milliseconds"
                )
            
            if timestamp == self.last_timestamp:
                # Same millisecond - increment sequence
                self.sequence = (self.sequence + 1) & MAX_SEQUENCE
                if self.sequence == 0:
                    # Sequence overflow - wait for next millisecond
                    timestamp = self._wait_for_next_millis(self.last_timestamp)
            else:
                # New millisecond - reset sequence
                self.sequence = 0
            
            self.last_timestamp = timestamp
            
            # Generate ID
            snowflake_id = (
                ((timestamp - EPOCH) << TIMESTAMP_SHIFT) |
                (self.machine_id << MACHINE_ID_SHIFT) |
                self.sequence
            )
            
            return snowflake_id
    
    def parse(self, snowflake_id: int) -> dict:
        """
        Parse a Snowflake ID into its components.
        
        Args:
            snowflake_id: The ID to parse
            
        Returns:
            Dictionary with timestamp, machine_id, and sequence
        """
        sequence = snowflake_id & MAX_SEQUENCE
        machine_id = (snowflake_id >> MACHINE_ID_SHIFT) & MAX_MACHINE_ID
        timestamp = (snowflake_id >> TIMESTAMP_SHIFT) + EPOCH
        
        return {
            "timestamp": timestamp,
            "machine_id": machine_id,
            "sequence": sequence,
            "datetime": time.strftime(
                "%Y-%m-%d %H:%M:%S",
                time.localtime(timestamp / 1000)
            )
        }


# Global generator instance
snowflake = SnowflakeGenerator()
