import structlog  # NEW

from app.core.config import settings  # NEW
from app.core.logging import setup_logging  # NEW


def main() -> None:
    setup_logging()  # NEW
    structlog.get_logger().info("fineprint_booted", log_level=settings.log_level)  # NEW


if __name__ == "__main__":
    main()