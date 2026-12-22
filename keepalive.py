import threading
import time

import requests

URL = "https://api.ipify.org"


def _loop():
    while True:
        try:
            requests.get(URL, timeout=10)
        except Exception:
            pass
        time.sleep(60)


def start():
    threading.Thread(target=_loop, daemon=True).start()
