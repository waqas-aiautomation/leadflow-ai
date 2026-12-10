
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)

# Existing configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")
N8N_SEND_EMAIL_WEBHOOK_URL = os.getenv("N8N_SEND_EMAIL_WEBHOOK_URL")
# Admin authentication
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")
ADMIN_TOKEN_SECRET = os.getenv("ADMIN_TOKEN_SECRET")

ADMIN_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ADMIN_TOKEN_EXPIRE_MINUTES", "60")
)

# Application settings
APP_NAME = "LeadFlow AI"
APP_VERSION = "1.0.0"

DEBUG = os.getenv("DEBUG", "False").lower() == "true"
