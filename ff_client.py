import requests

import config as C
from pb import decode


class TokenExpired(Exception):
    pass


class GameError(Exception):
    pass


def headers(s):
    return {
        "Authorization": "Bearer " + s["token"],
        "Content-Type": "application/x-protobuf",
        "X-Unity-Version": C.UNITY_VERSION,
        "User-Agent": C.USER_AGENT,
        "ReleaseVersion": C.RELEASE_VERSION,
    }


def call(s, path: str, body: bytes = b"", timeout: int = 25) -> dict:
    url = s["server"].rstrip("/") + path
    r = requests.post(url, data=body, headers=headers(s), timeout=timeout)
    if r.status_code in (401, 403):
        raise TokenExpired(path)
    if r.status_code >= 400:
        raise GameError("%s -> %s" % (path, r.status_code))
    return decode(r.content)
