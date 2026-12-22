import threading

from flask import Flask, jsonify

import config as C
import store

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "alive", "guild": C.GUILD_ID, "region": C.REGION})


@app.get("/status")
def status():
    snap = store.snapshot()
    snap["cap"] = C.DAILY_CAP
    return jsonify(snap)


def serve():
    app.run(host="0.0.0.0", port=C.PORT, threaded=True, debug=False)
