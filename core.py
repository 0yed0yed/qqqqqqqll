import warnings
import urllib3
warnings.filterwarnings('ignore')
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import os
import json
import time
import socket
import random
import threading
import binascii
import traceback
import requests
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from protobuf_decoder.protobuf_decoder import Parser
from cryptography.hazmat.primitives.ciphers import Cipher as Cp, algorithms as Al, modes as Md
from cryptography.hazmat.backends import default_backend as Bk
from google.protobuf.internal.decoder import _DecodeVarint32
MAX_ACCOUNTS       = int(os.environ.get("MAX_ACCOUNTS", "350"))
AUTO_STOP_MINUTES  = int(os.environ.get("AUTO_STOP_MINUTES", "30"))
LOGIN_RETRY_BASE   = 8     
LOGIN_RETRY_MAX    = 120   
SOCK_RECV_TIMEOUT  = 30
SPAM_SLEEP         = 0.5   
SPAM_BURST         = 5     
SPAM_BURST_DELAY   = 0.1
k = b"Yg&tc%DEuh6%Zc^8"
iv_enc = b"6oyZDr22E3ychjM%"
AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
AES_IV  = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
def p(d):
    n = 16 - (len(d) % 16)
    return d + bytes([n] * n)
def u(d):
    x = d[-1]
    return d[:-x] if 1 <= x <= 16 else d
def e(d):
    c = Cp(Al.AES(k), Md.CBC(iv_enc), backend=Bk())
    enc = c.encryptor()
    return enc.update(p(d)) + enc.finalize()
def EnC_Uid(H, Tp='Uid'):
    e_, H = [], int(H)
    while H:
        e_.append((H & 0x7F) | (0x80 if H > 0x7F else 0))
        H >>= 7
    return bytes(e_).hex() if Tp == 'Uid' else None
def EnC_Vr(N):
    if N < 0:
        return b''
    H = []
    while True:
        b_ = N & 0x7F
        N >>= 7
        if N:
            b_ |= 0x80
        H.append(b_)
        if not N:
            break
    return bytes(H)
def CrEaTe_VarianT(field_number, value):
    field_header = (field_number << 3) | 0
    return EnC_Vr(field_header) + EnC_Vr(value)
def CrEaTe_LenGTh(field_number, value):
    field_header = (field_number << 3) | 2
    encoded_value = value.encode() if isinstance(value, str) else value
    return EnC_Vr(field_header) + EnC_Vr(len(encoded_value)) + encoded_value
def CrEaTe_ProTo(fields):
    packet = bytearray()
    for field, value in fields.items():
        if isinstance(value, dict):
            nested_packet = CrEaTe_ProTo(value)
            packet.extend(CrEaTe_LenGTh(field, nested_packet))
        elif isinstance(value, int):
            packet.extend(CrEaTe_VarianT(field, value))
        elif isinstance(value, (str, bytes)):
            packet.extend(CrEaTe_LenGTh(field, value))
    return packet
def DecodE_HeX(H):
    R = hex(H)
    F = str(R)[2:]
    if len(F) == 1:
        F = "0" + F
    return F
def EnC_PacKeT(HeX, K, V):
    return AES.new(K, AES.MODE_CBC, V).encrypt(pad(bytes.fromhex(HeX), 16)).hex()
def EnC_AEs(HeX):
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return cipher.encrypt(pad(bytes.fromhex(HeX), AES.block_size)).hex()
def GeneRaTePk(Pk, N, K, V):
    PkEnc = EnC_PacKeT(Pk, K, V)
    _ = DecodE_HeX(int(len(PkEnc) // 2))
    if len(_) == 2:
        HeadEr = N + "000000"
    elif len(_) == 3:
        HeadEr = N + "00000"
    elif len(_) == 4:
        HeadEr = N + "0000"
    elif len(_) == 5:
        HeadEr = N + "000"
    else:
        HeadEr = N + "000000"
    return bytes.fromhex(HeadEr + _ + PkEnc)
def build_payload(at, oid):
    dT = bytes.fromhex(
    )
    ts = str(datetime.now())[:-7].encode()
    dT = dT.replace(b"2025-07-30 14:11:20", ts)
    dT = dT.replace(b"1.123.1", b"1.126.1")
    dT = dT.replace(b"c621f2d621430dac1a782a0dab64e6c80a974a6bc728cf2e6b1224d186c9b7af", at.encode())
    dT = dT.replace(b"9e71fabf43d88c06b79f548104c7fcb7", oid.encode())
    dT = dT.replace(b"196.187.128.34", b"105.190.238.21")
    dT = dT.replace(b"WI-FI", b"DE")
    return e(dT)
def parse_results(parsed_results):
    result_dict = {}
    for result in parsed_results:
        field_data = {}
        field_data['wire_type'] = result.wire_type
        if result.wire_type == "varint":
            field_data['data'] = result.data
        if result.wire_type == "string":
            field_data['data'] = result.data
        if result.wire_type == "bytes":
            field_data['data'] = result.data
        elif result.wire_type == 'length_delimited':
            field_data["data"] = parse_results(result.data.results)
        result_dict[result.field] = field_data
    return result_dict
def get_available_room(input_text):
    try:
        parsed_results = Parser().parse(input_text)
        return json.dumps(parse_results(parsed_results))
    except Exception:
        return None
def openroom(K, V):
    fields = {
        1: 2,
        2: {
            1: 1, 2: 15, 3: 5, 4: "xAyOuB", 5: "1", 6: 12,
            7: 1, 8: 1, 9: 1, 11: 1, 12: 2,
            14: 36981056,
            15: {1: "IDC3", 2: 126, 3: "ME"},
            16: "\u0001\u0003\u0004\u0007\t\n\u000b\u0012\u000f\u000e\u0016\u0019\u001a \u001d",
            18: 2368584, 27: 1, 34: "\u0000\u0001", 40: "en", 48: 1,
            49: {1: 21},
            50: {1: 36981056, 2: 2368584, 5: 2}
        }
    }
    return GeneRaTePk(str(CrEaTe_ProTo(fields).hex()), '0E15', K, V)
def spmroom(K, V, uid):
    fields = {
        1: 22,
        2: {1: int(uid)}
    }
    return GeneRaTePk(str(CrEaTe_ProTo(fields).hex()), '0E15', K, V)
def Ua():
    TmP = "GarenaMSDK/4.0.13 ({}; {}; {};)"
    return TmP.format(
        random.choice(["iPhone 13 Pro", "iPhone 14", "iPhone XR", "Galaxy S22", "Note 20", "OnePlus 9", "Mi 11"]),
        random.choice(["iOS 17", "iOS 18", "Android 13", "Android 14"]),
        random.choice(["en-SG", "en-US", "fr-FR", "id-ID", "th-TH", "vi-VN"])
    )
def gAccess(u_, p_):
    try:
        r = requests.post(
            ,
            headers={
                : "100067.connect.garena.com",
                : Ua(),
                : "application/x-www-form-urlencoded",
                : "gzip, deflate, br",
                : "close",
            },
            data={
                : str(u_), "password": str(p_),
                : "token", "client_type": "2",
                : "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
                : "100067",
            },
            verify=False, timeout=15,
        )
        if r.status_code == 200:
            j = r.json()
            return j.get('access_token'), j.get('open_id')
    except Exception:
        pass
    return None, None
def majorLogin(pyl):
    import http.client, ssl, gzip
    from io import BytesIO
    ctx = ssl._create_unverified_context()
    conn = None
    try:
        conn = http.client.HTTPSConnection("loginbp.ggpolarbear.com", context=ctx, timeout=15)
        conn.request("POST", "/MajorLogin", body=pyl, headers={
            : '2018.4.11f1',
            : 'OB54',
            : 'application/x-www-form-urlencoded',
            : 'v1 1',
            : str(len(pyl)),
            : 'Dalvik/2.1.0 (Linux; U; Android 9; G011A Build/PI)',
            : 'loginbp.ggpolarbear.com',
            : 'Keep-Alive',
            : 'gzip',
        })
        resp = conn.getresponse()
        raw = resp.read()
        if resp.getheader('Content-Encoding') == 'gzip':
            raw = gzip.GzipFile(fileobj=BytesIO(raw)).read()
        return raw if resp.status in (200, 201) else None
    except Exception:
        return None
    finally:
        if conn:
            try:
                conn.close()
            except Exception:
                pass
def getPorts(tok, pyl):
    try:
        r = requests.post(
            ,
            headers={
                : '100-continue',
                : f'Bearer {tok}',
                : '2018.4.11f1',
                : 'v1 1',
                : 'OB54',
                : 'application/x-www-form-urlencoded',
                : 'Dalvik/2.1.0 (Linux; U; Android 9; G011A Build/PI)',
                : 'clientbp.ggpolarbear.com',
                : 'Keep-Alive',
                : 'gzip',
            },
            data=pyl, verify=False, timeout=15,
        )
        d_ = json.loads(get_available_room(r.content.hex()))
        a1, a2 = d_['32']['data'], d_['14']['data']
        return a1[:len(a1) - 6], a1[len(a1) - 5:], a2[:len(a2) - 6], a2[len(a2) - 5:]
    except Exception:
        return None, None, None, None
def getKiv(raw):
    from google.protobuf.timestamp_pb2 import Timestamp
    try:
        from xKEys import MyMessage
    except Exception:
        class MyMessage:
            def ParseFromString(self, data):
                self.field21 = 0
                self.field22 = b''
                self.field23 = b''
    m = MyMessage()
    m.ParseFromString(raw)
    ts = Timestamp()
    ts.FromNanoseconds(m.field21)
    return ts.seconds * 1_000_000_000 + ts.nanos, m.field22, m.field23
def buildAuth(jwtTok, K, V, ts):
    import jwt as pyjwt
    dec = pyjwt.decode(jwtTok, options={"verify_signature": False})
    enc = hex(dec['account_id'])[2:]
    tsH = DecodE_HeX(ts)
    jH = jwtTok.encode().hex()
    hLen = hex(len(EnC_PacKeT(jH, K, V)) // 2)[2:]
    padMap = {9: '0000000', 8: '00000000', 10: '000000', 7: '000000000'}
    pad_ = padMap.get(len(enc), '00000000')
    return f'0115{pad_}{enc}{tsH}00000{hLen}' + EnC_PacKeT(jH, K, V)
def login(u_, p_):
    global _dbg
    with _dbg_lock:
        _dbg['login_attempts'] += 1
    at, oid = gAccess(u_, p_)
    if not at:
        with _dbg_lock:
            _dbg['gAccess_fail'] += 1
            _dbg['last_error'] = f'gAccess failed for {u_}'
        return None
    pyl = build_payload(at, oid)
    raw = majorLogin(pyl)
    if not raw:
        with _dbg_lock:
            _dbg['majorLogin_fail'] += 1
            _dbg['last_error'] = f'majorLogin failed for {u_}'
        return None
    try:
        d_ = json.loads(get_available_room(raw.hex()))
        jwtTok = d_['8']['data']
    except Exception as ex:
        with _dbg_lock:
            _dbg['majorLogin_fail'] += 1
            _dbg['last_error'] = f'JWT parse failed for {u_}: {ex}'
        return None
    try:
        ts, K, V = getKiv(raw)
    except Exception as ex:
        with _dbg_lock:
            _dbg['majorLogin_fail'] += 1
            _dbg['last_error'] = f'getKiv failed for {u_}: {ex}'
        return None
    ip, port, ip2, port2 = getPorts(jwtTok, pyl)
    if not ip:
        with _dbg_lock:
            _dbg['getPorts_fail'] += 1
            _dbg['last_error'] = f'getPorts failed for {u_}'
        return None
    try:
        auth = buildAuth(jwtTok, K, V, ts)
    except Exception as ex:
        with _dbg_lock:
            _dbg['last_error'] = f'buildAuth failed for {u_}: {ex}'
        return None
    with _dbg_lock:
        _dbg['login_success'] += 1
        _dbg['last_ok_user'] = str(u_)
    return auth, K, V, ip, port, ip2, port2, jwtTok
_tasks               = {}       
_target_owners       = {}       
_target_owners_lock  = threading.Lock()
_active_count        = 0
_active_lock         = threading.Lock()
_clis                = []
_clis_lock           = threading.Lock()
_max_active          = MAX_ACCOUNTS
_jwt_store           = []
_jwt_lock            = threading.Lock()
_init_called         = 0
_init_lock           = threading.Lock()
_total_accounts      = 0
_dbg_lock = threading.Lock()
_dbg = {
    : 0,
     : 0,
      : 0,
    : 0,
     : 0,
       : 0,
      : 0,
        : '',
      : '',
}
def can_add_connection():
    with _active_lock:
        return _active_count < _max_active
def acquire_connection():
    global _active_count
    with _active_lock:
        if _active_count < _max_active:
            _active_count += 1
            return True
        return False
def release_connection():
    global _active_count
    with _active_lock:
        if _active_count > 0:
            _active_count -= 1
class Cli:
    def __init__(self, u_, p_):
        self.u = str(u_)
        self.p = str(p_)
        self.key = self.iv = None
        self.sock1 = self.sock2 = None
        self.alive = False
        self.jwt = None
        self._fail_streak = 0
        self.thread = threading.Thread(target=self._run, daemon=True, name=f"cli-{self.u}")
        self.thread.start()
        with _dbg_lock:
            _dbg['clis_spawned'] += 1
    def _backoff(self):
        delay = min(LOGIN_RETRY_MAX, LOGIN_RETRY_BASE * (2 ** min(self._fail_streak, 5)))
        delay += random.uniform(0, 4)
        time.sleep(delay)
    def _run(self):
        while True:
            acquired = False
            try:
                while not acquire_connection():
                    time.sleep(5)
                acquired = True
                res = login(self.u, self.p)
                if not res:
                    self._fail_streak += 1
                    release_connection()
                    acquired = False
                    self._backoff()
                    continue
                auth, K, V, ip, port, ip2, port2, jwtTok = res
                self.key, self.iv = K, V
                self.jwt = jwtTok
                with _jwt_lock:
                    if jwtTok not in _jwt_store:
                        _jwt_store.append(jwtTok)
                try:
                    self.sock1 = socket.create_connection((ip, int(port)), timeout=30)
                    self.sock1.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    self.sock1.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                    self.sock1.send(bytes.fromhex(auth))
                    time.sleep(0.3)
                    try:
                        self.sock1.recv(1024)
                    except Exception:
                        pass
                    self.sock2 = socket.create_connection((ip2, int(port2)), timeout=30)
                    self.sock2.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    self.sock2.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                    self.sock2.send(bytes.fromhex(auth))
                    time.sleep(0.2)
                except Exception as ex:
                    with _dbg_lock:
                        _dbg['socket_fail'] += 1
                        _dbg['last_error'] = f'socket connect failed for {self.u}: {ex}'
                    self._fail_streak += 1
                    self._close_sockets()
                    if acquired:
                        release_connection()
                        acquired = False
                    self._backoff()
                    continue
                self._fail_streak = 0
                self.alive = True
                with _clis_lock:
                    if self not in _clis:
                        _clis.append(self)
                self.sock1.settimeout(SOCK_RECV_TIMEOUT)
                while self.alive:
                    try:
                        data = self.sock1.recv(4096)
                        if not data:
                            break
                    except socket.timeout:
                        continue
                    except Exception:
                        break
            except Exception as ex:
                with _dbg_lock:
                    _dbg['last_error'] = f'cli {self.u} crash: {ex}'
            finally:
                self.alive = False
                with _clis_lock:
                    if self in _clis:
                        _clis.remove(self)
                self._close_sockets()
                if acquired:
                    release_connection()
            time.sleep(5)
    def _close_sockets(self):
        for s in (self.sock1, self.sock2):
            try:
                if s:
                    s.close()
            except Exception:
                pass
        self.sock1 = self.sock2 = None
def _spamLoop(uid, stop):
    auto_stop_deadline = time.time() + AUTO_STOP_MINUTES * 60
    while not stop.is_set():
        if time.time() >= auto_stop_deadline:
            stop.set()
            break
        with _clis_lock:
            snap = [(c, c.sock2, c.key, c.iv) for c in _clis if c.alive and c.sock2 and c.key]
        if not snap:
            stop.wait(1.0)
            continue
        for cli, s2, K, V in snap:
            if stop.is_set():
                break
            if not cli.alive or s2 is None:
                continue
            try:
                roomPkt = openroom(K, V)
                spmPkt  = spmroom(K, V, uid)
                s2.send(roomPkt)
                for _ in range(SPAM_BURST):
                    if stop.is_set():
                        break
                    s2.send(spmPkt)
                    time.sleep(SPAM_BURST_DELAY)
            except (BrokenPipeError, ConnectionResetError, OSError):
                try:
                    cli.alive = False
                    if cli.sock2:
                        cli.sock2.close()
                    if cli.sock1:
                        cli.sock1.close()
                except Exception:
                    pass
            except Exception:
                pass
        stop.wait(SPAM_SLEEP)
    with _target_owners_lock:
        _target_owners.pop(str(uid), None)
    _tasks.pop(str(uid), None)
def init_accounts(accs_file="accs.json"):
    global _init_called, _total_accounts
    with _init_lock:
        _init_called += 1
        try:
            with open(accs_file) as f:
                accs = json.load(f)
        except Exception as ex:
            with _dbg_lock:
                _dbg['last_error'] = f'init_accounts read failed: {ex}'
            return {"status": "error", "error": str(ex)}
        if isinstance(accs, dict):
            items = list(accs.items())
        elif isinstance(accs, list):
            items = []
            for it in accs:
                if isinstance(it, dict):
                    uid = it.get("uid") or it.get("u")
                    pwd = it.get("password") or it.get("p")
                    if uid and pwd:
                        items.append((str(uid), str(pwd)))
        else:
            return {"status": "error", "error": "accs.json must be dict or list"}
        with _clis_lock:
            existing_uids = {c.u for c in _clis}
        max_to_use = min(len(items), _max_active)
        _total_accounts = len(items)
        spawned = 0
        for u_, p_ in items[:max_to_use]:
            if str(u_) in existing_uids:
                continue
            try:
                Cli(u_, p_)
                spawned += 1
                time.sleep(0.25)
            except Exception as ex:
                with _dbg_lock:
                    _dbg['last_error'] = f'Cli spawn failed for {u_}: {ex}'
        return {
            : "success",
            : spawned,
            : len(existing_uids),
            : len(items),
            : _max_active,
        }
def add_spam(uid, chat_id, owner_id, owner_username):
    uid = str(uid)
    if uid in _tasks:
        return False
    with _target_owners_lock:
        _target_owners[uid] = (chat_id, owner_id, owner_username)
    stop = threading.Event()
    t = threading.Thread(target=_spamLoop, args=(uid, stop), daemon=True, name=f"spam-{uid}")
    t.start()
    _tasks[uid] = (t, stop, time.time())
    return True
def remove_spam(uid, requester_id, admin_id=None):
    uid = str(uid)
    if uid not in _tasks:
        return False
    with _target_owners_lock:
        chat_id, owner_id, _ = _target_owners.get(uid, (None, None, None))
    if admin_id != 0 and str(requester_id) != str(owner_id) and str(requester_id) != str(admin_id):
        return False
    entry = _tasks.pop(uid, None)
    if entry:
        _, stop_evt, _ts = entry
        stop_evt.set()
    with _target_owners_lock:
        _target_owners.pop(uid, None)
    return True
def restart_all_spams():
    uids = list(_tasks.keys())
    count = 0
    for uid in uids:
        entry = _tasks.pop(uid, None)
        if entry:
            _, stop_evt, _ts = entry
            stop_evt.set()
            count += 1
        with _target_owners_lock:
            _target_owners.pop(uid, None)
    return count
def get_active_spams():
    return list(_tasks.keys())
def stop_all_for_chat(chat_id):
    target_chat = str(chat_id)
    to_stop = []
    with _target_owners_lock:
        for uid, tup in list(_target_owners.items()):
            try:
                tcid, _own, _uname = tup
                if str(tcid) == target_chat:
                    to_stop.append(uid)
            except Exception:
                continue
    stopped = 0
    for uid in to_stop:
        entry = _tasks.pop(uid, None)
        if entry:
            _, stop_evt, _ts = entry
            stop_evt.set()
            stopped += 1
        with _target_owners_lock:
            _target_owners.pop(uid, None)
    return stopped
def get_status():
    with _clis_lock:
        alive = sum(1 for c in _clis if c.alive)
    return {
        : len(_tasks),
        : alive,
        : _max_active,
        : _total_accounts,
    }
def get_debug():
    with _clis_lock:
        connected = len(_clis)
    with _jwt_lock:
        jwts = len(_jwt_store)
    with _dbg_lock:
        snap = dict(_dbg)
    snap.update({
        : _active_count,
        : _max_active,
        : connected,
        : jwts,
        : len(_tasks),
        : _init_called,
    })
    return snap
def _get_one_jwt():
    with _jwt_lock:
        if _jwt_store:
            return random.choice(_jwt_store)
    with _clis_lock:
        for c in _clis:
            if c.alive and c.jwt:
                return c.jwt
    return None
def get_player_info(uid):
    default = {"name": "Unknown", "uid": str(uid), "region": "ME", "likes": "N/A", "level": "N/A"}
    Token = _get_one_jwt()
    if not Token:
        return default
    try:
        data = bytes.fromhex(EnC_AEs(f"08{EnC_Uid(uid, 'Uid')}1007"))
        url = "https://clientbp.common.ggbluefox.com/GetPlayerPersonalShow"
        headers = {
            : '2018.4.11f1',
            : 'OB54',
            : 'application/x-www-form-urlencoded',
            : 'v1 1',
            : f'Bearer {Token}',
            : 'Dalvik/2.1.0 (Linux; U; Android 7.1.2; ASUS_Z01QD Build/QKQ1.190825.002)',
            : 'clientbp.ggblueshark.com',
            : 'Keep-Alive',
            : 'gzip',
        }
        r = requests.post(url, headers=headers, data=data, verify=False, timeout=12)
        if r.status_code not in (200, 201):
            return default
        packet = binascii.hexlify(r.content).decode('utf-8')
        bd = json.loads(get_available_room(packet))
        info = default.copy()
        try: info["name"]   = bd["1"]["data"]["3"]["data"]
        except Exception: pass
        try: info["uid"]    = str(bd["1"]["data"]["1"]["data"])
        except Exception: pass
        try: info["likes"]  = str(bd["1"]["data"]["21"]["data"])
        except Exception: pass
        try: info["region"] = bd["1"]["data"]["5"]["data"]
        except Exception: pass
        try: info["level"]  = str(bd["1"]["data"]["6"]["data"])
        except Exception: pass
        return info
    except Exception as ex:
        with _dbg_lock:
            _dbg['last_error'] = f'get_player_info err: {ex}'
        return default