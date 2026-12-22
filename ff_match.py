import config as C
from ff_client import GameError, call
from pb import f_bytes, f_msg


def create_room(s) -> bytes:
    d = call(s, C.P_ROOM_CREATE, b"")
    ids = d.get(C.R_ROOM_ID) or []
    if not ids:
        raise GameError("room create returned no id")
    return ids[0]


def join_room(s, room_id: bytes):
    return call(s, C.P_ROOM_JOIN, f_msg(1, [f_bytes(C.F_ROOM_ID, room_id)]))


def start(s, room_id: bytes):
    return call(s, C.P_MATCH_START, f_msg(1, [f_bytes(C.F_ROOM_ID, room_id)]))
