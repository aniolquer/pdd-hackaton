"""
Configuration Module for Rental Application Verification System.

This module handles the loading and validation of environment variables required
for the application. It uses `python-dotenv` to load variables from a .env file
and validates them immediately upon import to ensure fail-fast behavior.

It exports:
    - get_config(): Returns a typed dictionary of configuration values.
    - validate_config(): Checks for existence and validity of env vars.

Usage:
    from src.config import get_config

    config = get_config()
    print(f"Connecting to {config['smtp_host']}")
"""

import os
from typing import TypedDict, List
from dotenv import load_dotenv

# Load environment variables from .env file immediately on module import.
# If .env is missing, this fails silently, but validate_config() will catch missing vars.
load_dotenv()


class RentalConfig(TypedDict):
    """Typed definition of the application configuration dictionary."""
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    from_email: str
    toolhouse_api_key: str
    rtrvr_api_key: str


# List of environment variables that must be present and non-empty.
REQUIRED_VARS: List[str] = [
    "SMTP_HOST",
    "SMTP_PORT",
    "SMTP_USER",
    "SMTP_PASSWORD",
    "FROM_EMAIL",
    "TOOLHOUSE_API_KEY",
    "RTRVR_API_KEY",
]


def validate_config() -> None:
    """
    Validates that all required environment variables are set and valid.

    Checks:
    1. All keys in REQUIRED_VARS exist and are not empty/whitespace.
    2. SMTP_PORT is a valid integer between 1 and 65535.

    Raises:
        ValueError: If any required variables are missing or invalid.
    """
    missing_vars = []
    
    # Check for presence and non-empty values
    for var in REQUIRED_VARS:
        value = os.getenv(var)
        if value is None or not value.strip():
            missing_vars.append(var)

    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}. "
            "Please ensure these are set in your .env file or system environment."
        )

    # Validate SMTP_PORT specifically
    port_str = os.getenv("SMTP_PORT", "")
    try:
        port = int(port_str)
        if not (1 <= port <= 65535):
            raise ValueError("Port out of range")
    except ValueError:
        raise ValueError(
            f"Invalid configuration: SMTP_PORT must be a valid integer between 1 and 65535. "
            f"Got: '{port_str}'"
        )


def get_config() -> RentalConfig:
    """
    Retrieves the validated configuration as a typed dictionary.

    This function assumes validate_config() has already passed.

    Returns:
        RentalConfig: Dictionary containing all configuration values with correct types.
    """
    # We use os.environ[] here because validate_config ensures they exist.
    return {
        "smtp_host": os.environ["SMTP_HOST"],
        "smtp_port": int(os.environ["SMTP_PORT"]),
        "smtp_user": os.environ["SMTP_USER"],
        "smtp_password": os.environ["SMTP_PASSWORD"],
        "from_email": os.environ["FROM_EMAIL"],
        "toolhouse_api_key": os.environ["TOOLHOUSE_API_KEY"],
        "rtrvr_api_key": os.environ["RTRVR_API_KEY"],
    }


# Fail fast: Validate configuration immediately when this module is imported.
# This prevents the application from starting up with a broken configuration.
validate_config()