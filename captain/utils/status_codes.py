import yaml
import os

status_codes_path = os.path.join(os.path.dirname(__file__), "STATUS_CODES.yml")
with open(status_codes_path, "r", encoding="utf-8") as f:
    STATUS_CODES = yaml.safe_load(f)
