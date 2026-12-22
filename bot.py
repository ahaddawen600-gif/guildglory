import logging
import random
import threading
import time

import config as C
import ff_guild
import ff_match
import keepalive
import store
from ff_client import GameError, TokenExpired
from ff_login_http import LoginError, login

log = logging.getLogger("bot")
sessions: dict = {}
sessions_lock = threading.Lock()

RETRY = 3


def relogin(uid: str) -> bool:
    for i in range(RETRY):
        try:
            s = login(uid, store.password(uid))
            with sessions_lock:
                sessions[uid] = s
            store.event(uid, "login", "ok")
            return True
        except (LoginError, Exception) as e:
            store.event(uid, "login", str(e))
            time.sleep(3 * (i + 1))
    store.mark_failed(uid, 15, "login failed")
    return False


def prepare(uid: str) -> bool:
    if store.is_failed(uid):
        return False
    if uid not in sessions and not relogin(uid):
        return False
    try:
        ff_guild.join(sessions[uid], C.GUILD_ID)
        return True
    except TokenExpired:
        return relogin(uid) and prepare(uid)
    except GameError as e:
        msg = str(e)
        store.event(uid, "guild", msg)
        if "GUILD_FULL" in msg:
            store.mark_failed(uid, 10, "guild full")
        return False


def available():
    out = []
    for acc in store.accounts():
        uid = acc["uid"]
        if store.is_failed(uid):
            continue
        if store.glory(uid) >= C.DAILY_CAP:
            continue
        out.append(uid)
    random.shuffle(out)
    return out


def run_match(a: str, b: str) -> bool:
    if not (prepare(a) and prepare(b)):
        return False
    try:
        room = ff_match.create_room(sessions[a])
        ff_match.join_room(sessions[b], room)
        ff_match.start(sessions[a], room)
    except TokenExpired:
        relogin(a)
        return False
    except GameError as e:
        store.event(a, "match", str(e))
        return False
    store.event(a, "match", "started with " + b)
    hold = C.MATCH_HOLD + random.randint(-40, 40)
    time.sleep(max(120, hold))
    for uid in (a, b):
        store.add_glory(uid, C.GLORY_PER_MATCH)
    store.event(a, "glory", "+%d" % C.GLORY_PER_MATCH)
    return True


def round_once() -> bool:
    pool = available()
    if len(pool) < 2:
        return False
    a, b = pool[0], pool[1]
    ok = run_match(a, b)
    for uid in (a, b):
        time.sleep(random.uniform(C.GAP_MIN, C.GAP_MAX))
    return ok


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    store.init()
    keepalive.start()
    if not C.GUILD_ID:
        log.error("GUILD_ID is not set")
    log.info("bot up: guild=%s region=%s accounts=%d",
             C.GUILD_ID, C.REGION, len(store.accounts()))
    while True:
        try:
            if not round_once():
                time.sleep(45)
        except Exception:
            log.exception("round failed")
            time.sleep(30)
