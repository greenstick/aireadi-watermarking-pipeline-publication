"""Configuration for the application."""

import logging
import sys

import os
from logging.config import fileConfig, dictConfig
from pathlib import Path

from dotenv import dotenv_values
from datetime import datetime

# Check if `.env` file exists
env_path = Path(os.path.realpath(__file__)).parent.parent.parent / ".env"
LOCAL_ENV_FILE = env_path.exists()

# Load environment variables from .env
config = dotenv_values(env_path)


def get_env(key) -> str:
    """Return environment variable from .env or native environment."""
    if LOCAL_ENV_FILE:
        value = config.get(key)
        if value is None:
            raise ValueError(f"Environment variable {key} not set in .env file.")
        return value

    value = os.environ.get(key)
    if value is None:
        raise ValueError(f"Environment variable {key} not set.")
    return value


AIREADI_DST_ACCOUNT = get_env("AIREADI_DST_ACCOUNT")
AIREADI_DST_ACCOUNT_KEY = get_env("AIREADI_DST_ACCOUNT_KEY")
AIREADI_DST_CONNECTION_STRING = get_env("AIREADI_DST_CONNECTION_STRING")
CONTAINER_EXPIRY_DAYS = int(get_env("CONTAINER_EXPIRY_DAYS"))
DB_CONNECTION_STRING = get_env("DB_CONNECTION_STRING")
CUSTOMCONNSTR_FAIRHUB_EMAIL = get_env("CUSTOMCONNSTR_FAIRHUB_EMAIL")
SENDER_EMAIL_ADDRESS = get_env("SENDER_EMAIL_ADDRESS")
SRC_DIR = get_env("SRC_DIR")
TMP_DIR = get_env("TMP_DIR")
LOGGING_DIR = get_env("LOGGING_DIR")
WM_PROCESSES = int(get_env("WM_PROCESSES"))
WM_CHUNK_SIZE = int(get_env("WM_CHUNK_SIZE"))
WM_CONFIG = get_env("WM_CONFIG")
DEBUG = get_env("DEBUG").lower() == "true"

# Load logging parameters
_config_error = False
try:
    LOGGING_CONFIG_FILE = get_env("LOGGING_CONFIG_PATH")
    # Generate a date-formatted filename
    log_filename = datetime.now().strftime("wm.%Y-%m-%dT%H:%M:%S.log")
    fileConfig(
        LOGGING_CONFIG_FILE,
        defaults={"filename": os.path.join(LOGGING_DIR, log_filename)},
    )
except FileNotFoundError:
    _config_error = True
    dictConfig(
        {
            "level": logging.INFO,
            "formatters": {
                "form_out": {
                    "format": "AI-READI %(asctime)s %(levelname)s %(message)s",
                    "style": "%",
                    "validate": True,
                    "class": "logging.Formatter",
                }
            },
            "handlers": {
                "hand_out": {
                    "class": logging.StreamHandler,
                    "level": logging.INFO,
                    "formatter": "form_out",
                    "stream": sys.stdout,
                }
            },
            "root": {"level": logging.INFO, "handlers": ["hand_out"]},
        }
    )

logger = logging.getLogger("root")
if _config_error:
    logger.error(
        f"Failed to load logging configuration at {LOGGING_CONFIG_FILE} - using backup format"
    )
else:
    logger.debug(f"Logging configured using {LOGGING_CONFIG_FILE}")
