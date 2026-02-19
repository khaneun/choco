import logging
import colorama
import os
from src.utils.config_loader import ConfigLoader

def setup_logging():
    """Sets up logging to both console and a file based on configuration."""
    config = ConfigLoader.load_config()
    log_dir = config.get('paths.logs', 'data/logs')

    # Create logs directory if it doesn't exist
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, 'trade.log')

    # Initialize colorama
    colorama.init()

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ],
        force=True
    )

    logging.info(f"Logging initialized. Log file: {log_file}")
