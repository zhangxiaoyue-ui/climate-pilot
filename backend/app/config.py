import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROJECT_ROOT = BASE_DIR.parent

# Load .env file manually
_env_file = PROJECT_ROOT / ".env"
if _env_file.exists():
    with open(_env_file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = value

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

AMAP_API_KEY = os.getenv("AMAP_API_KEY", "")  # 高德地图

BACKEND_HOST = os.getenv("BACKEND_HOST", "0.0.0.0")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# Agent settings
AGENT_TIMEOUT_MS = 8000
AGENT_MAX_RETRIES = 2
ORCHESTRATOR_TIMEOUT_S = 30
ORCHESTRATOR_FAST_TIMEOUT_S = 10

# Weather cache TTL in seconds
WEATHER_CACHE_TTL = 3600  # 1 hour
WEATHER_CACHE_FALLBACK_TTL = 86400  # 24 hours

# Critic confidence threshold
CRITIC_CONFIDENCE_THRESHOLD = 60
CRITIC_MAX_REGENERATIONS = 2

# MVP data files
USERS_FILE = DATA_DIR / "users.json"
SESSIONS_FILE = DATA_DIR / "sessions.json"
FEEDBACKS_FILE = DATA_DIR / "feedbacks.json"
OBSERVABILITY_FILE = DATA_DIR / "observability.json"
WEATHER_CACHE_FILE = DATA_DIR / "weather_cache.json"


def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
