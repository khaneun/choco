import yaml
import os
import logging

class ConfigLoader:
    _config = None

    @classmethod
    def load_config(cls, config_path="config/config.yaml"):
        """Loads the configuration from a YAML file."""
        if cls._config is not None:
            return cls._config

        try:
            # Adjust path if running from src or tests
            if not os.path.exists(config_path):
                # Try finding it relative to the project root
                root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                config_path = os.path.join(root_dir, "config", "config.yaml")

            with open(config_path, 'r') as file:
                cls._config = yaml.safe_load(file)
                logging.info(f"Configuration loaded from {config_path}")
                return cls._config
        except Exception as e:
            logging.error(f"Failed to load configuration: {e}")
            raise

    @classmethod
    def get(cls, key, default=None):
        """Retrieves a value from the configuration using dot notation."""
        if cls._config is None:
            cls.load_config()

        keys = key.split('.')
        value = cls._config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
