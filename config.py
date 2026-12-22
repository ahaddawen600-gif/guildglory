import os


def _e(k: str, d: str = "") -> str:
    return os.environ.get(k, d)


# --- JWT service (the login micro-service, see README) ---
JWT_API = _e("JWT_API", "http://jwt.railway.internal:3000")

# --- game endpoints: verify after every game update ---
P_JOIN_GUILD = _e("P_JOIN_GUILD", "/JoinGuild")
P_GUILD_INFO = _e("P_GUILD_INFO", "/GetGuildInfo")
P_ROOM_CREATE = _e("P_ROOM_CREATE", "/CreateRoom")
P_ROOM_JOIN = _e("P_ROOM_JOIN", "/JoinRoom")
P_MATCH_START = _e("P_MATCH_START", "/StartMatch")

# --- protobuf field numbers: tune if the server rejects the body ---
F_GUILD_ID = int(_e("F_GUILD_ID", "1"))
F_ROOM_ID = int(_e("F_ROOM_ID", "1"))
R_ROOM_ID = int(_e("R_ROOM_ID", "1"))
R_GLORY = int(_e("R_GLORY", "2"))

# --- client fingerprint ---
RELEASE_VERSION = _e("RELEASE_VERSION", "OB48")
UNITY_VERSION = _e("UNITY_VERSION", "2018.4.11f1")
USER_AGENT = _e(
    "USER_AGENT",
    "Dalvik/2.1.0 (Linux; U; Android 11; SM-A505F Build/RP1A.200720.012)",
)

# --- behaviour ---
REGION = _e("REGION", "BD")
GUILD_ID = int(_e("GUILD_ID", "0"))
DAILY_CAP = int(_e("DAILY_CAP", "80"))
GLORY_PER_MATCH = int(_e("GLORY_PER_MATCH", "4"))
MATCH_HOLD = int(_e("MATCH_HOLD", "330"))
GAP_MIN = int(_e("GAP_MIN", "180"))
GAP_MAX = int(_e("GAP_MAX", "300"))
RESET_HOUR = int(_e("RESET_HOUR", "0"))
DB_PATH = _e("DB_PATH", "/data/bot.db")
PORT = int(_e("PORT", "8080"))
