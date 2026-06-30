import os
import time
import logging
import threading
import traceback
from datetime import datetime
import requests
from flask import Flask, request, jsonify
import core
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger("XcT-API")
ACCS_FILE = os.environ.get("ACCS_FILE", "accs.json")
API_KEY   = os.environ.get("API_KEY", "")  
PORT      = int(os.environ.get("PORT", "10000"))
SELF_URL  = os.environ.get("SELF_URL") or os.environ.get("RENDER_EXTERNAL_URL", "")
KEEPALIVE_INTERVAL = int(os.environ.get("KEEPALIVE_INTERVAL", "60"))
app = Flask(__name__)
def _check_key():
    if not API_KEY:
        return True
    k = request.args.get("key") or request.headers.get("X-API-Key")
    return k == API_KEY
@app.route("/", methods=["GET"])
def root():
    return jsonify({
        : "x-l9bi7e",
        : "ˣᶜᵀ xAyOuB SPAM API",
        : "online",
        : datetime.utcnow().isoformat() + "Z",
        : [
            ,
            ,
            ,
            ,
            ,
            ,
            ,
            ,
            ,
        ],
        : "@e9_u1y"
    })
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "ts": int(time.time())})
@app.route("/status", methods=["GET"])
def status():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    return jsonify({"ok": True, "data": core.get_status()})
@app.route("/debug", methods=["GET"])
def debug():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    return jsonify({"ok": True, "debug": core.get_debug()})
@app.route("/active", methods=["GET"])
def active():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    return jsonify({"ok": True, "active_uids": core.get_active_spams()})
@app.route("/start", methods=["GET", "POST"])
def start():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    uid = request.values.get("uid", "").strip()
    if not uid.isdigit():
        return jsonify({"ok": False, "error": "uid must be numeric"}), 400
    ok = core.add_spam(uid, chat_id=0, owner_id=0, owner_username="api")
    if not ok:
        return jsonify({"ok": False, "error": "already running", "uid": uid}), 409
    info = core.get_player_info(uid)
    return jsonify({"ok": True, "started": True, "uid": uid, "player": info, "note": f"Will auto-stop in {core.AUTO_STOP_MINUTES} minutes"})
@app.route("/stop", methods=["GET", "POST"])
def stop():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    uid = request.values.get("uid", "").strip()
    if not uid.isdigit():
        return jsonify({"ok": False, "error": "uid must be numeric"}), 400
    ok = core.remove_spam(uid, requester_id=0, admin_id=0)
    if not ok:
        return jsonify({"ok": False, "error": "not running or not allowed", "uid": uid}), 404
    return jsonify({"ok": True, "stopped": True, "uid": uid})
@app.route("/restart", methods=["GET", "POST"])
def restart():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    count = core.restart_all_spams()
    return jsonify({"ok": True, "restarted": True, "stopped_count": count})
@app.route("/info", methods=["GET"])
def info():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    uid = request.args.get("uid", "").strip()
    if not uid.isdigit():
        return jsonify({"ok": False, "error": "uid must be numeric"}), 400
    return jsonify({"ok": True, "player": core.get_player_info(uid)})
@app.route("/reload", methods=["GET"])
def reload_accs():
    if not _check_key():
        return jsonify({"ok": False, "error": "unauthorized"}), 401
    res = core.init_accounts(ACCS_FILE)
    return jsonify({"ok": True, "result": res})
def keep_alive_loop():
    time.sleep(15)
    while True:
        try:
            target = SELF_URL.rstrip("/") if SELF_URL else f"http://127.0.0.1:{PORT}"
            url = f"{target}/health"
            r = requests.get(url, timeout=15)
            log.info(f"[KEEPALIVE] ping {url} -> {r.status_code}")
        except Exception as ex:
            log.warning(f"[KEEPALIVE] error: {ex}")
        time.sleep(KEEPALIVE_INTERVAL)
_init_started = threading.Event()
def start_background_tasks():
    if _init_started.is_set():
        return
    _init_started.set()
    def _init():
        try:
            log.info("[INIT] starting account loader...")
            res = core.init_accounts(ACCS_FILE)
            log.info(f"[INIT] result: {res}")
        except Exception as ex:
            log.error(f"[INIT] error: {ex}")
            traceback.print_exc()
    threading.Thread(target=_init, daemon=True, name="acc-init").start()
    threading.Thread(target=keep_alive_loop, daemon=True, name="keepalive").start()
    log.info(f"[BOOT] background tasks started (keepalive every {KEEPALIVE_INTERVAL}s)")
@app.before_request
def _ensure_started():
    if not _init_started.is_set():
        start_background_tasks()
if __name__ == "__main__":
    start_background_tasks()
    log.info(f"Starting Flask on 0.0.0.0:{PORT}")
    app.run(host="0.0.0.0", port=PORT, threaded=True)