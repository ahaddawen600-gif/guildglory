import requests

import config as C


class LoginError(Exception):
    pass


def login(uid: str, password: str) -> dict:
    url = C.JWT_API.rstrip("/") + "/api/token"
    r = requests.post(url, json={"uid": uid, "password": password}, timeout=40)
    if r.status_code != 200:
        raise LoginError("jwt service %s" % r.status_code)
    d = r.json()
    token = d.get("token") or d.get("jwt")
    server = d.get("serverUrl") or d.get("server_url")
    if not token or not server:
        raise LoginError("incomplete login payload")
    return {
        "uid": uid,
        "token": token,
        "server": server,
        "region": d.get("lockRegion", C.REGION),
    }
