"""
Base62 encoding/decoding for URL-safe short codes.
Uses characters: 0-9, a-z, A-Z (62 characters total)
"""

# Base62 character set
CHARSET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(CHARSET)


def encode(num: int) -> str:
    """
    Encode a number to Base62 string.
    
    Args:
        num: Positive integer to encode
        
    Returns:
        Base62 encoded string (6-8 characters for Snowflake IDs)
        
    Raises:
        ValueError: If num is negative
    """
    if num < 0:
        raise ValueError("Cannot encode negative numbers")
    
    if num == 0:
        return CHARSET[0]
    
    result = []
    while num > 0:
        num, remainder = divmod(num, BASE)
        result.append(CHARSET[remainder])
    
    return ''.join(reversed(result))


def decode(encoded: str) -> int:
    """
    Decode a Base62 string to number.
    
    Args:
        encoded: Base62 encoded string
        
    Returns:
        Decoded integer
        
    Raises:
        ValueError: If string contains invalid characters
    """
    if not encoded:
        raise ValueError("Cannot decode empty string")
    
    result = 0
    for char in encoded:
        if char not in CHARSET:
            raise ValueError(f"Invalid character: {char}")
        result = result * BASE + CHARSET.index(char)
    
    return result


def is_valid(encoded: str) -> bool:
    """
    Check if a string is valid Base62.
    
    Args:
        encoded: String to validate
        
    Returns:
        True if valid Base62, False otherwise
    """
    if not encoded:
        return False
    return all(char in CHARSET for char in encoded)
