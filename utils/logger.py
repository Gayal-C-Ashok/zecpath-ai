from loguru import logger
import sys
import os

def is_file_writable(filepath):
    try:
        folder = os.path.dirname(filepath)
        if folder:
            os.makedirs(folder, exist_ok=True)
        fd = os.open(filepath, os.O_WRONLY | os.O_CREAT)
        try:
            os.write(fd, b"\n")
        finally:
            os.close(fd)
        return True
    except Exception:
        return False

log_file = "logs/ai_activity.log"
if is_file_writable(log_file):
    logger.add(
        log_file,
        rotation="10 MB",
        retention="10 days",
        level="INFO",
        backtrace=True,
        diagnose=True,
    )
else:
    print(f"Warning: logs/ai_activity.log is not writable. Logging to file is disabled.", file=sys.stderr)

logger.info("Logger initialized")
