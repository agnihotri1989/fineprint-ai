import logging  # NEW
import structlog

from app.core.config import settings  # NEW

def setup_logging() -> None:
    level = getattr(logging, settings.log_level.upper(), logging.INFO)  # NEW
    structlog.configure(  # NEW
        wrapper_class=structlog.make_filtering_bound_logger(level),  # NEW
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),  # NEW
            structlog.processors.add_log_level,  # NEW
            structlog.processors.JSONRenderer(),  # NEW
        ],
    )