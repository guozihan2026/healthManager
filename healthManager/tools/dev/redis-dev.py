"""本地开发用的最小 Redis 服务（仅用于没有安装 Redis 的机器）。

支持本项目用到的命令：PING/GET/SET/SETNX/SETEX/PSETEX/DEL/EXISTS/INCR/
EXPIRE/PEXPIRE/TTL/PTTL/KEYS/SCAN/FLUSHDB 等。

!!! 仅限本地联调，不要用于生产。生产请安装真实 Redis 5+ 并监听 127.0.0.1:6379。
"""
import socket
import threading
import time
import fnmatch

DATA = {}
LOCK = threading.Lock()


def _alive(key):
    item = DATA.get(key)
    if item is None:
        return None
    value, exp = item
    if exp is not None and exp <= time.time():
        del DATA[key]
        return None
    return value


def bulk(s):
    if isinstance(s, str):
        s = s.encode("utf-8")
    return b"$" + str(len(s)).encode() + b"\r\n" + s + b"\r\n"


def simple(s):
    return b"+" + s.encode() + b"\r\n"


def integer(n):
    return b":" + str(n).encode() + b"\r\n"


def arr(items):
    out = b"*" + str(len(items)).encode() + b"\r\n"
    for it in items:
        out += bulk(it)
    return out


def parse(buf):
    if not buf:
        return None, buf
    if buf[0:1] != b"*":
        idx = buf.find(b"\r\n")
        if idx < 0:
            return None, buf
        line = buf[:idx].decode("utf-8", "ignore").strip()
        return (line.split() if line else []), buf[idx + 2:]
    idx = buf.find(b"\r\n")
    if idx < 0:
        return None, buf
    try:
        n = int(buf[1:idx])
    except ValueError:
        return None, buf
    pos = idx + 2
    args = []
    for _ in range(n):
        if buf[pos:pos + 1] != b"$":
            return None, buf
        eol = buf.find(b"\r\n", pos)
        if eol < 0:
            return None, buf
        ln = int(buf[pos + 1:eol])
        start = eol + 2
        end = start + ln
        if len(buf) < end + 2:
            return None, buf
        args.append(buf[start:end].decode("utf-8", "ignore"))
        pos = end + 2
    return args, buf[pos:]


def handle(args):
    if not args:
        return b""
    cmd = args[0].upper()
    a = args[1:]
    with LOCK:
        if cmd == "PING":
            return simple("PONG")
        if cmd == "ECHO":
            return bulk(a[0] if a else "")
        if cmd in ("SELECT", "AUTH", "CLIENT", "QUIT", "HELLO"):
            return simple("OK")
        if cmd == "COMMAND":
            return b"*0\r\n"
        if cmd == "INFO":
            return bulk("# Server\r\nredis_version:7.0.0\r\n# Keyspace\r\n")
        if cmd == "SET":
            key, val = a[0], a[1]
            exp = None
            nx = xx = False
            i = 2
            while i < len(a):
                opt = a[i].upper()
                if opt == "EX":
                    exp = time.time() + int(a[i + 1]); i += 2
                elif opt == "PX":
                    exp = time.time() + int(a[i + 1]) / 1000.0; i += 2
                elif opt == "NX":
                    nx = True; i += 1
                elif opt == "XX":
                    xx = True; i += 1
                else:
                    i += 1
            exists = _alive(key) is not None
            if nx and exists:
                return b"$-1\r\n"
            if xx and not exists:
                return b"$-1\r\n"
            DATA[key] = (val, exp)
            return simple("OK")
        if cmd == "SETNX":
            if _alive(a[0]) is not None:
                return integer(0)
            DATA[a[0]] = (a[1], None)
            return integer(1)
        if cmd in ("SETEX", "PSETEX"):
            ttl = int(a[1])
            exp = time.time() + (ttl if cmd == "SETEX" else ttl / 1000.0)
            DATA[a[0]] = (a[2], exp)
            return simple("OK")
        if cmd == "GET":
            v = _alive(a[0])
            return bulk(v) if v is not None else b"$-1\r\n"
        if cmd == "MGET":
            out = b"*" + str(len(a)).encode() + b"\r\n"
            for k in a:
                v = _alive(k)
                out += bulk(v) if v is not None else b"$-1\r\n"
            return out
        if cmd == "DEL":
            n = 0
            for k in a:
                if _alive(k) is not None:
                    del DATA[k]; n += 1
                elif k in DATA:
                    del DATA[k]
            return integer(n)
        if cmd == "EXISTS":
            return integer(1 if _alive(a[0]) is not None else 0)
        if cmd == "INCR":
            v = _alive(a[0])
            n = int(v) + 1 if v is not None else 1
            exp = DATA.get(a[0], (None, None))[1]
            DATA[a[0]] = (str(n), exp)
            return integer(n)
        if cmd in ("EXPIRE", "PEXPIRE"):
            key = a[0]
            v = _alive(key)
            if v is None:
                return integer(0)
            ttl = int(a[1])
            DATA[key] = (v, time.time() + (ttl if cmd == "EXPIRE" else ttl / 1000.0))
            return integer(1)
        if cmd in ("TTL", "PTTL"):
            v = _alive(a[0])
            if v is None:
                return integer(-2)
            exp = DATA[a[0]][1]
            if exp is None:
                return integer(-1)
            left = exp - time.time()
            return integer(int(left) if cmd == "TTL" else int(left * 1000))
        if cmd == "KEYS":
            pat = a[0]
            keys = [k for k in list(DATA.keys()) if _alive(k) is not None and fnmatch.fnmatchcase(k, pat)]
            return arr(keys)
        if cmd == "SCAN":
            pat = "*"
            upper = [x.upper() for x in a]
            if "MATCH" in upper:
                pat = a[upper.index("MATCH") + 1]
            keys = [k for k in list(DATA.keys()) if _alive(k) is not None and fnmatch.fnmatchcase(k, pat)]
            return b"*2\r\n" + bulk("0") + arr(keys)
        if cmd == "TYPE":
            return simple("string" if _alive(a[0]) is not None else "none")
        if cmd == "DBSIZE":
            return integer(len([k for k in list(DATA.keys()) if _alive(k) is not None]))
        if cmd in ("FLUSHDB", "FLUSHALL"):
            DATA.clear()
            return simple("OK")
        return simple("OK")


def client(sock):
    buf = b""
    try:
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            buf += chunk
            while True:
                args, rest = parse(buf)
                if args is None:
                    break
                buf = rest
                try:
                    sock.sendall(handle(args))
                except OSError:
                    return
    except OSError:
        pass
    finally:
        try:
            sock.close()
        except OSError:
            pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 6379))
    srv.listen(64)
    print("redis-dev listening on 127.0.0.1:6379 (local development only)", flush=True)
    while True:
        s, _ = srv.accept()
        threading.Thread(target=client, args=(s,), daemon=True).start()


if __name__ == "__main__":
    main()
