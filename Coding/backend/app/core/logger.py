import logging
import sys
from typing import Optional

# ANSI Colors
RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[32m"
CYAN = "\033[36m"
YELLOW = "\033[33m"
RED = "\033[31m"
MAGENTA = "\033[35m"
BLUE = "\033[34m"

class ColoredFormatter(logging.Formatter):
    """Custom formatter to add colors to levelname"""
    
    FORMATS = {
        logging.DEBUG: f"{BOLD}{BLUE}[DEBUG]{RESET} %(name)s: %(message)s",
        logging.INFO: f"{BOLD}{GREEN}[INFO]{RESET} %(name)s: %(message)s",
        logging.WARNING: f"{BOLD}{YELLOW}[WARN]{RESET} %(name)s: %(message)s",
        logging.ERROR: f"{BOLD}{RED}[ERROR]{RESET} %(name)s: %(message)s",
        logging.CRITICAL: f"{BOLD}{RED}[CRITICAL]{RESET} %(name)s: %(message)s",
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)

def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Get a configured logger with colored output"""
    logger = logging.getLogger(name)
    
    # Check if logger already has handlers to prevent duplicate logs
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(ColoredFormatter())
        logger.addHandler(handler)
        logger.setLevel(level)
        
    return logger

# Pre-defined loggers for easy import
app_logger = get_logger("APP", logging.INFO)
agent_logger = get_logger("AGENT", logging.INFO)
api_logger = get_logger("API", logging.INFO)
