import config as C
from ff_client import call
from pb import f_int, f_msg


def join(s, guild_id: int):
    return call(s, C.P_JOIN_GUILD, f_msg(1, [f_int(C.F_GUILD_ID, guild_id)]))


def info(s, guild_id: int):
    return call(s, C.P_GUILD_INFO, f_msg(1, [f_int(C.F_GUILD_ID, guild_id)]))
