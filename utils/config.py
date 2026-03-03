import yaml
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r") as f:
            self.settings = yaml.safe_load(f)
            
    def get(self, *keys, default=None):
        val = self.settings
        for key in keys:
            if isinstance(val, dict) and key in val:
                val = val[key]
            else:
                return default
        return val

config = Config()
