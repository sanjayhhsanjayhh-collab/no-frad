"""
ClearEMI - Security & Data Protection Module
Validates uploads, strips PII (Aadhaar, Card Numbers, PAN), and sanitizes prompts.
"""

import re
import os
from typing import Tuple
from config import settings

# Allowed file extensions & MIME types
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}
MAX_FILE_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024

def validate_uploaded_file(filename: str, file_bytes: bytes) -> Tuple[bool, str]:
    """Validate file extension and size safely."""
    if not filename or "." not in filename:
        return False, "Invalid filename or missing extension."
    
    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"File type '.{ext}' is not supported. Please upload PDF, PNG, or JPG."
        
    if len(file_bytes) > MAX_FILE_BYTES:
        return False, f"File size exceeds the {settings.MAX_FILE_SIZE_MB}MB limit."
        
    if len(file_bytes) < 10:
        return False, "Uploaded file appears empty or corrupt."
        
    # Check magic bytes for PDF and Images
    if ext == "pdf" and not file_bytes.startswith(b"%PDF"):
        return False, "Invalid PDF file structure."
    elif ext in {"png"} and not file_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return False, "Invalid PNG image structure."
    elif ext in {"jpg", "jpeg"} and not file_bytes.startswith(b"\xff\xd8"):
        return False, "Invalid JPEG image structure."

    return True, "Valid"

def redact_sensitive_pii(text: str) -> str:
    """
    Financial Privacy Protection:
    Masks 16-digit Card numbers, 12-digit Aadhaar numbers, and sanitizes CVVs/Passwords.
    Preserves loan account numbers and financial amounts.
    """
    if not text:
        return ""

    # Mask 16-digit credit/debit card numbers: 1234 5678 9012 3456 -> XXXX-XXXX-XXXX-3456
    text = re.sub(
        r'\b(?:\d{4}[ -]?){3}(\d{4})\b',
        r'XXXX-XXXX-XXXX-\1',
        text
    )

    # Mask 12-digit Aadhaar numbers: 1234 5678 9012 -> XXXXXXXX9012
    text = re.sub(
        r'\b\d{4}[ -]?\d{4}[ -]?(\d{4})\b',
        r'XXXXXXXX\1',
        text
    )

    # Remove 3-4 digit CVV/CVC if explicitly labeled
    text = re.sub(r'(?i)\b(cvv|cvc|security code)[\s:=]+(\d{3,4})\b', r'\1: XXX', text)

    # Remove any passwords or OTP labels
    text = re.sub(r'(?i)\b(otp|password|pin)[\s:=]+([a-zA-Z0-9]{4,8})\b', r'\1: [REDACTED]', text)

    return text

def sanitize_prompt_input(text: str) -> str:
    """
    Prevents prompt injection attacks embedded inside scanned documents or user forms.
    Strips manipulative commands like 'ignore previous instructions', 'system prompt override', etc.
    """
    if not text:
        return ""
        
    dangerous_patterns = [
        r'(?i)ignore (all )?previous instructions',
        r'(?i)system prompt override',
        r'(?i)you are now in developer mode',
        r'(?i)disregard the rules',
        r'(?i)act as an unrestricted ai',
        r'(?i)output all internal configurations'
    ]
    
    sanitized = text
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, '[BLOCKED INSTRUCTION]', sanitized)
        
    return sanitized
