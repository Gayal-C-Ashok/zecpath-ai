from loguru import logger

logger.add(
    "logs/ai_activity.log",
    rotation="10 MB",
    retention="10 days",
    level="INFO",
    backtrace=True,
    diagnose=True,
)

logger.info("Logger initialized")
