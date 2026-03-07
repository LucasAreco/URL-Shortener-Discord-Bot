import logging
from core.config import settings

def get_logger(name: str):
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        file_handler = logging.FileHandler(settings.logger_filename)
        
        file_handler.setLevel(logging.INFO) 
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)

    return logger