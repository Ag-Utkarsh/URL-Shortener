"""
Unit tests for utility modules.
"""

import pytest
from app.utils.base62 import encode, decode, is_valid
from app.utils.snowflake import SnowflakeGenerator


class TestBase62:
    """Test Base62 encoding/decoding."""
    
    def test_encode_zero(self):
        """Test encoding zero."""
        assert encode(0) == "0"
    
    def test_encode_positive(self):
        """Test encoding positive numbers."""
        assert encode(1) == "1"
        assert encode(61) == "Z"
        assert encode(62) == "10"
    
    def test_encode_large_number(self):
        """Test encoding large numbers (like Snowflake IDs)."""
        result = encode(123456789012345)
        assert len(result) > 0
        assert is_valid(result)
    
    def test_decode_valid(self):
        """Test decoding valid Base62 strings."""
        assert decode("0") == 0
        assert decode("1") == 1
        assert decode("Z") == 61
        assert decode("10") == 62
    
    def test_roundtrip(self):
        """Test encode/decode roundtrip."""
        numbers = [0, 1, 10, 100, 1000, 123456789, 9999999999999]
        for num in numbers:
            assert decode(encode(num)) == num
    
    def test_encode_negative_raises(self):
        """Test that encoding negative numbers raises error."""
        with pytest.raises(ValueError):
            encode(-1)
    
    def test_decode_empty_raises(self):
        """Test that decoding empty string raises error."""
        with pytest.raises(ValueError):
            decode("")
    
    def test_decode_invalid_char_raises(self):
        """Test that decoding invalid characters raises error."""
        with pytest.raises(ValueError):
            decode("abc$xyz")
    
    def test_is_valid(self):
        """Test Base62 validation."""
        assert is_valid("abc123") is True
        assert is_valid("ABC") is True
        assert is_valid("") is False
        assert is_valid("abc$") is False


class TestSnowflake:
    """Test Snowflake ID generation."""
    
    def test_generate_unique(self):
        """Test that generated IDs are unique."""
        generator = SnowflakeGenerator(machine_id=1)
        ids = [generator.generate() for _ in range(1000)]
        assert len(ids) == len(set(ids))  # All unique
    
    def test_generate_increasing(self):
        """Test that IDs are roughly increasing."""
        generator = SnowflakeGenerator(machine_id=1)
        ids = [generator.generate() for _ in range(100)]
        assert ids == sorted(ids)
    
    def test_parse_id(self):
        """Test parsing a Snowflake ID."""
        generator = SnowflakeGenerator(machine_id=42)
        snowflake_id = generator.generate()
        parsed = generator.parse(snowflake_id)
        
        assert parsed["machine_id"] == 42
        assert "timestamp" in parsed
        assert "sequence" in parsed
        assert "datetime" in parsed
    
    def test_invalid_machine_id(self):
        """Test that invalid machine ID raises error."""
        with pytest.raises(ValueError):
            SnowflakeGenerator(machine_id=1024)  # Max is 1023
        
        with pytest.raises(ValueError):
            SnowflakeGenerator(machine_id=-1)
