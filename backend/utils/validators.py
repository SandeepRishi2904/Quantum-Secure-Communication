"""
Input Validators - ENHANCED VERSION

Security-focused input validation with comprehensive checks.
"""

import re
from typing import Optional, Tuple
from pathlib import Path


class InputValidator:
    """Enhanced input validation utilities"""
    
    # Comprehensive list of dangerous extensions
    DANGEROUS_EXTENSIONS = {
        # Executables
        '.exe', '.bat', '.cmd', '.com', '.scr', '.vbs', '.js', '.jar',
        '.sh', '.app', '.dmg', '.pkg', '.deb', '.rpm',
        # Scripts
        '.py', '.rb', '.pl', '.php', '.asp', '.aspx', '.jsp',
        '.ps1', '.psm1', '.psd1', '.bash', '.zsh', '.fish',
        # Office macros
        '.docm', '.xlsm', '.pptm',
        # Other dangerous
        '.msi', '.msp', '.wsf', '.wsh', '.hta', '.reg', '.inf'
    }
    
    @staticmethod
    def validate_user_id(user_id: str) -> Tuple[bool, str]:
        """
        Validate user ID format
        
        Rules:
        - Alphanumeric and underscores only
        - 3-50 characters
        - Cannot start with underscore or number
        - Case insensitive reserved words check
        
        Returns:
            (is_valid, error_message)
        """
        if not user_id:
            return False, "User ID cannot be empty"
        
        if len(user_id) < 3:
            return False, "User ID must be at least 3 characters"
        
        if len(user_id) > 50:
            return False, "User ID cannot exceed 50 characters"
        
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', user_id):
            return False, "User ID must start with a letter and contain only letters, numbers, and underscores"
        
        # Check for reserved words
        reserved = {'admin', 'root', 'system', 'null', 'undefined', 'none'}
        if user_id.lower() in reserved:
            return False, "User ID is reserved"
        
        return True, ""
    
    @staticmethod
    def validate_filename(filename: str) -> Tuple[bool, str]:
        """
        Validate filename for security with path normalization
        
        Prevents:
        - Path traversal (.., ~, etc.)
        - Null bytes
        - Control characters
        - Dangerous extensions
        
        Returns:
            (is_valid, error_message)
        """
        if not filename:
            return False, "Filename cannot be empty"
        
        # Check for null bytes
        if '\x00' in filename:
            return False, "Filename cannot contain null bytes"
        
        # Check for control characters
        if any(ord(c) < 32 for c in filename):
            return False, "Filename cannot contain control characters"
        
        # Normalize path and check for traversal
        try:
            # Use Path to normalize
            path = Path(filename)
            normalized = path.name
            
            # Check if normalization changed the path (indicates traversal)
            if normalized != filename:
                return False, "Filename contains path traversal characters"
            
            # Additional check for .. patterns
            if '..' in filename:
                return False, "Filename cannot contain parent directory references"
            
        except Exception:
            return False, "Invalid filename format"
        
        # Check length
        if len(filename) > 255:
            return False, "Filename too long (max 255 characters)"
        
        # Check extension
        file_ext = Path(filename).suffix.lower()
        if file_ext in InputValidator.DANGEROUS_EXTENSIONS:
            return False, f"File type not allowed for security reasons: {file_ext}"
        
        # Check for double extensions (e.g., file.txt.exe)
        parts = filename.split('.')
        if len(parts) > 2:
            second_ext = f".{parts[-2].lower()}"
            last_ext = f".{parts[-1].lower()}"
            if second_ext in InputValidator.DANGEROUS_EXTENSIONS or \
               last_ext in InputValidator.DANGEROUS_EXTENSIONS:
                return False, "Suspicious file extension pattern detected"
        
        return True, ""
    
    @staticmethod
    def validate_file_size(size_bytes: int, max_size_mb: int = 100) -> Tuple[bool, str]:
        """
        Validate file size
        
        Args:
            size_bytes: File size in bytes
            max_size_mb: Maximum allowed size in MB
        
        Returns:
            (is_valid, error_message)
        """
        if not isinstance(size_bytes, int):
            return False, "Invalid file size"
        
        if size_bytes <= 0:
            return False, "File size must be greater than 0"
        
        if size_bytes > (max_size_mb * 1024 * 1024):
            return False, f"File too large (max {max_size_mb}MB)"
        
        # Warn if file is suspiciously small (might be attack)
        if size_bytes < 1:
            return False, "File is empty"
        
        return True, ""
    
    @staticmethod
    def sanitize_filename(filename: str, max_length: int = 200) -> str:
        """
        Sanitize filename by removing/replacing dangerous characters
        
        Args:
            filename: Original filename
            max_length: Maximum length for sanitized filename
        
        Returns:
            Sanitized filename
        """
        if not filename:
            return "unnamed_file"
        
        # Remove path components
        filename = Path(filename).name
        
        # Remove null bytes and control characters
        filename = ''.join(c for c in filename if ord(c) >= 32 and c != '\x7f')
        
        # Replace spaces with underscores
        filename = filename.replace(' ', '_')
        
        # Remove dangerous characters but keep dots for extension
        filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
        
        # Prevent multiple consecutive dots
        filename = re.sub(r'\\.{2,}', '.', filename)
        
        # Ensure not empty
        if not filename or filename == '.' or filename == '..':
            filename = "unnamed_file"
        
        # Limit length while preserving extension
        if len(filename) > max_length:
            stem = Path(filename).stem[:max_length-10]
            suffix = Path(filename).suffix[:10]
            filename = f"{stem}{suffix}"
        
        return filename or "unnamed_file"
    
    @staticmethod
    def validate_base64(data: str, max_decode_size_mb: int = 100) -> Tuple[bool, str]:
        """
        Validate base64 encoded data
        
        Args:
            data: Base64 string
            max_decode_size_mb: Maximum expected decoded size
        
        Returns:
            (is_valid, error_message)
        """
        import base64
        
        if not data:
            return False, "Base64 data cannot be empty"
        
        if len(data) > (max_decode_size_mb * 4 * 1024 * 1024 // 3):  # Base64 overhead
            return False, "Base64 data too large"
        
        # Check for valid characters
        if not re.match(r'^[A-Za-z0-9+/]*={0,2}$', data):
            return False, "Invalid Base64 characters"
        
        # Check padding
        padding = data.count('=')
        if padding > 2 or (len(data) % 4 != 0):
            return False, "Invalid Base64 padding"
        
        try:
            # Try to decode
            decoded = base64.b64decode(data, validate=True)
            
            # Check decoded size
            if len(decoded) > (max_decode_size_mb * 1024 * 1024):
                return False, "Decoded data exceeds maximum size"
            
            return True, ""
        except Exception as e:
            return False, f"Invalid Base64 encoding: {str(e)}"


# Convenience functions
def validate_user_id(user_id: str) -> Tuple[bool, str]:
    """Shortcut for InputValidator.validate_user_id"""
    return InputValidator.validate_user_id(user_id)


def validate_filename(filename: str) -> Tuple[bool, str]:
    """Shortcut for InputValidator.validate_filename"""
    return InputValidator.validate_filename(filename)


def sanitize_filename(filename: str) -> str:
    """Shortcut for InputValidator.sanitize_filename"""
    return InputValidator.sanitize_filename(filename)


def validate_base64(data: str) -> Tuple[bool, str]:
    """Shortcut for InputValidator.validate_base64"""
    return InputValidator.validate_base64(data)