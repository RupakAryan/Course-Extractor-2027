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
# For a single-owner Elite deployment, ELITE_OWNER_ID is an explicit
# fallback when AUTH_USERS is not configured. An explicitly supplied but
# invalid AUTH_USERS value is rejected rather than silently bypassed.
_auth_users_raw = os.environ.get("AUTH_USERS", "").strip()
if not _auth_users_raw:
    _auth_users_raw = required_env("ELITE_OWNER_ID")
_parts = [part.strip() for part in _auth_users_raw.split(",")]
if not _parts or any(not part.isdecimal() or int(part) <= 0 for part in _parts):
    raise ValueError("AUTH_USERS (or ELITE_OWNER_ID) must contain positive numeric Telegram IDs")
auth_users = sorted(set(int(part) for part in _parts))
