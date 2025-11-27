import logging

def get_logger():
    logger = logging.getLogger("workday_sync_logger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler("logs/sync.log")
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger

def validate_employee(emp):
    required = ["id", "name", "email"]
    for field in required:
        if field not in emp or emp[field] in (None, ""):
            return False
    return True
