"""Read Telegram credentials exclusively from environment variables."""
import os


def required_env(key):
    value = os.environ.get(key, "").strip()
    if not value:
        raise ValueError(f"Required environment variable missing: {key}")
    return value


api_id = int(required_env("API_ID"))
api_hash = required_env("API_HASH")
bot_token = required_env("BOT_TOKEN")
auth_users = [int(x.strip()) for x in required_env("AUTH_USERS").split(",") if x.strip().isdigit()]
if not auth_users:
    raise ValueError("AUTH_USERS must contain a numeric Telegram ID")
