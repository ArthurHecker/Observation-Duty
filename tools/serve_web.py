#!/usr/bin/env python3
"""Servidor estático da versão Web do jogo (prévia protegida por login).

    GAME_AUTH_FILE=<arquivo> python3 tools/serve_web.py [PORTA] [PASTA]      (padrão: 8080 e build/web)

- tipos MIME certos para .wasm/.pck
- envia .gz quando o navegador aceita (o motor cai de ~40 MB para ~10 MB)
- index.html/js/wasm com revalidação (no-cache); o .pck tem hash no nome -> cache longo
Escuta só em 127.0.0.1: quem publica o endereço é o dono da máquina.

Senha: login e senha (HTTP Basic) conferidos com o hash PBKDF2 do arquivo apontado por GAME_AUTH_FILE.
A senha NÃO fica no repositório. Sem esse arquivo o servidor não serve nada (responde 503): nunca abre
sem senha por engano. Para criar ou trocar a senha:
    GAME_AUTH_FILE=<arquivo> python3 tools/serve_web.py --set-password      (e reiniciar o serviço)
"""
import base64
import getpass
import hashlib
import hmac
import http.server
import json
import os
import secrets
import socketserver
import sys
import time
from email.utils import formatdate

AUTH_FILE = os.path.expanduser(os.environ.get("GAME_AUTH_FILE", ""))


def _set_password():
    if not AUTH_FILE:
        sys.exit("Diga onde guardar o login: GAME_AUTH_FILE=<arquivo>")
    user = input("Usuário: ").strip() or "admin"
    pw = getpass.getpass("Senha: ")
    if len(pw) < 6 or pw != getpass.getpass("Repita a senha: "):
        sys.exit("Senha curta demais ou diferente.")
    salt = secrets.token_bytes(16)
    it = 300000
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, it)
    os.makedirs(os.path.dirname(AUTH_FILE), mode=0o700, exist_ok=True)
    with open(AUTH_FILE, "w") as f:
        json.dump({"user": user, "salt": salt.hex(), "iterations": it, "hash": h.hex()}, f)
    os.chmod(AUTH_FILE, 0o600)
    print("Senha gravada em", AUTH_FILE)


if "--set-password" in sys.argv:
    _set_password()
    sys.exit(0)


def _load_auth():
    try:
        a = json.load(open(AUTH_FILE))
        return a["user"], bytes.fromhex(a["salt"]), int(a["iterations"]), bytes.fromhex(a["hash"])
    except (OSError, ValueError, KeyError):
        return None


AUTH = _load_auth()
_fails = {}  # ip -> (quantas falhas seguidas, quando foi a última)
_session = {}  # token de sessão -> expira em (evita recalcular o PBKDF2 a cada arquivo)
SESSION_SECS = 12 * 3600

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
ROOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "build", "web"))
CONTA = os.path.join(os.path.dirname(ROOT), "conta.jsonl")      # o que cada aparelho contou sobre o vídeo
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".wasm": "application/wasm",
    ".pck": "application/octet-stream",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".txt": "text/plain; charset=utf-8",
    ".json": "application/json",
    ".ogg": "audio/ogg",
    ".mp3": "audio/mpeg",
    ".ico": "image/x-icon",
    ".jpg": "image/jpeg",
    ".webmanifest": "application/manifest+json",
    ".ttf": "font/ttf",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".vg": "application/octet-stream",
}


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "Vigia13"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # sem log por requisição (journal mais limpo)
        pass

    def _resolve(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path.endswith("/"):
            path += "index.html"
        full = os.path.abspath(os.path.join(ROOT, path.lstrip("/")))
        if not full.startswith(ROOT + os.sep) or not os.path.isfile(full):
            return None
        return full

    def _client_ip(self):
        # atrás de um túnel, o IP real vem neste cabeçalho
        return self.headers.get("CF-Connecting-IP") or self.client_address[0]

    def _authorized(self):
        if AUTH is None:
            return None  # sem arquivo de senha: não serve nada
        user, salt, it, want = AUTH
        header = self.headers.get("Authorization", "")
        if not header.startswith("Basic "):
            return False
        # a mesma credencial vem em todos os pedidos: guarda o resultado por um tempo
        key = hashlib.sha256(header.encode()).hexdigest()
        now = time.time()
        if _session.get(key, 0) > now:
            return True
        ip = self._client_ip()
        n, last = _fails.get(ip, (0, 0.0))
        if n >= 5 and now - last < min(300.0, 2.0 ** (n - 4)):
            return False  # muitas tentativas erradas seguidas: espera
        try:
            u, _, pw = base64.b64decode(header[6:]).decode("utf-8").partition(":")
        except (ValueError, UnicodeDecodeError):
            return False
        got = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, it)
        ok = hmac.compare_digest(got, want) and hmac.compare_digest(u.encode(), user.encode())
        if ok:
            _fails.pop(ip, None)
            if len(_session) > 500:
                _session.clear()
            _session[key] = now + SESSION_SECS
            return True
        _fails[ip] = (n + 1, now)
        time.sleep(0.4)
        return False

    def _deny(self, head_only, ok):
        if ok is None:
            body = "Servidor sem senha configurada. Rode: python3 tools/serve_web.py --set-password".encode()
            self.send_response(503)
        else:
            body = "Acesso restrito".encode()
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="Vigia 13", charset="UTF-8"')
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _send(self, head_only):
        ok = self._authorized()
        if ok is not True:
            self._deny(head_only, ok)
            return
        full = self._resolve()
        if full is None:
            body = b"404"
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head_only:
                self.wfile.write(body)
            return
        ext = os.path.splitext(full)[1]
        send_path = full
        gz = "gzip" in self.headers.get("Accept-Encoding", "") and os.path.isfile(full + ".gz")
        if gz:
            send_path = full + ".gz"
        st = os.stat(send_path)
        etag = '"%x-%x%s"' % (int(st.st_mtime), st.st_size, "-gz" if gz else "")
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        # pedido parcial (Range): o áudio por streaming precisa (o Safari do iPhone não toca sem)
        start, end = 0, st.st_size - 1
        partial = False
        rng = self.headers.get("Range", "")
        if rng.startswith("bytes=") and not gz and "," not in rng:
            a, _, b = rng[6:].partition("-")
            try:
                if a == "":
                    start = max(0, st.st_size - int(b))
                else:
                    start = int(a)
                    if b != "":
                        end = min(int(b), st.st_size - 1)
                partial = start <= end and start < st.st_size
            except ValueError:
                partial = False
            if not partial:
                self.send_response(416)
                self.send_header("Content-Range", "bytes */%d" % st.st_size)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
        self.send_response(206 if partial else 200)
        self.send_header("Content-Type", TYPES.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        if partial:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, st.st_size))
        self.send_header("ETag", etag)
        self.send_header("Last-Modified", formatdate(st.st_mtime, usegmt=True))
        if gz:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        # "private": só o navegador de quem entrou guarda; nenhum cache no caminho pode servir sem senha
        com_hash = ext == ".pck" and "-" in os.path.basename(full) or os.path.basename(os.path.dirname(full)).startswith("som-")
        self.send_header("Cache-Control", "private, max-age=31536000, immutable" if com_hash else "private, no-cache")
        self.end_headers()
        if head_only:
            return
        with open(send_path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 16, left))
                if not chunk:
                    break
                left -= len(chunk)
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return

    def do_GET(self):
        self._send(False)

    def do_POST(self):
        """/conta: o jogo diz se conseguiu desenhar as câmeras neste aparelho. Vai para build/conta.jsonl, com limite de tamanho;
        sem lugar para gravar (serviço com a pasta só para leitura), vai para a saída padrão, numa linha que começa com CONTA"""
        if self._authorized() is not True:
            self._deny(False, False)
            return
        n = int(self.headers.get("Content-Length") or 0) if (self.headers.get("Content-Length") or "0").isdigit() else 0
        if self.path.split("?", 1)[0] != "/conta" or not 0 < n <= 16384:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            return
        try:
            d = json.loads(self.rfile.read(n))
            linha = json.dumps({"quando": time.strftime("%d-%m %H:%M:%S"), **(d if isinstance(d, dict) else {})}, ensure_ascii=False)
        except ValueError:
            linha = ""
        if linha:
            try:
                if os.path.exists(CONTA) and os.path.getsize(CONTA) > 400000:
                    os.replace(CONTA, CONTA + ".velho")
                with open(CONTA, "a", encoding="utf-8") as f:
                    f.write(linha + "\n")
            except OSError:  # o serviço roda com a pasta só para leitura: aí o relato vai para o journal
                print("CONTA " + linha, flush=True)
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self):
        self._send(True)


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    print("Servindo %s em http://127.0.0.1:%d (%s)" % (ROOT, PORT, "com senha" if AUTH else "SEM senha configurada: responde 503"), flush=True)
    Server(("127.0.0.1", PORT), Handler).serve_forever()
