"""Servidor web local do CyberSec Harness. Uso individual no loopback."""
import json
import os
import secrets
import threading
import time
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from harness.engine import Session, SKILLS

WEB = Path(__file__).resolve().parent
HOST = '127.0.0.1'
PORT = int(os.getenv('CYBERSEC_PORT', '8765'))
PROVIDER = os.getenv('CYBERSEC_PROVIDER', 'dry-run')
MODEL = os.getenv('CYBERSEC_MODEL', '')
ENDPOINT = os.getenv('CYBERSEC_ENDPOINT') or None
CSRF_TOKEN = secrets.token_urlsafe(32)

MAX_SESSIONS = 40
SESSION_TTL_SECONDS = 3600  # 1 hora
sessions = OrderedDict()  # sid -> (Session, last_seen_ts)
sessions_lock = threading.Lock()


def _get_or_create_session(sid: str):
    now = time.monotonic()
    with sessions_lock:
        # Remove sessões expiradas
        expired = [k for k, (_, ts) in sessions.items() if now - ts > SESSION_TTL_SECONDS]
        for k in expired:
            sessions.pop(k, None)

        if sid and sid in sessions:
            session, _ = sessions.pop(sid)
            sessions[sid] = (session, now)
            return sid, session

        # Evacuação LRU quando atingir o limite
        while len(sessions) >= MAX_SESSIONS:
            sessions.popitem(last=False)

        new_sid = secrets.token_urlsafe(24)
        session = Session(PROVIDER, MODEL, ENDPOINT)
        sessions[new_sid] = (session, now)
        return new_sid, session


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Não registrar prompts ou corpos de respostas.
        print('[web]', self.address_string(), fmt % args)

    def send_bytes(self, status, content, ctype='application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cache-Control', 'no-store')
        self.send_header(
            'Content-Security-Policy',
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status, obj):
        self.send_bytes(status, json.dumps(obj, ensure_ascii=False).encode('utf-8'))

    def do_GET(self):
        paths = {'/': 'index.html', '/index.html': 'index.html', '/style.css': 'style.css', '/app.js': 'app.js'}
        path = urlsplit(self.path).path
        if path == '/api/status':
            return self.send_json(200, {
                'provider': PROVIDER,
                'model': MODEL or 'Não definido',
                'mode': 'Simulação' if PROVIDER == 'dry-run' else 'Modelo configurado',
                'skills': len(SKILLS),
                'csrf_token': CSRF_TOKEN,
            })
        if path == '/api/skills':
            return self.send_json(200, {'skills': list(SKILLS)})
        if path not in paths:
            return self.send_json(404, {'error': 'Não encontrado'})
        file = WEB / paths[path]
        ctype = {
            'html': 'text/html; charset=utf-8',
            'css': 'text/css; charset=utf-8',
            'js': 'application/javascript; charset=utf-8',
        }[file.suffix[1:]]
        try:
            content = file.read_bytes()
        except OSError:
            return self.send_json(404, {'error': 'Arquivo estático indisponível'})
        return self.send_bytes(200, content, ctype)

    def do_POST(self):
        if urlsplit(self.path).path != '/api/chat':
            return self.send_json(404, {'error': 'Não encontrado'})
        # Proteção básica contra requisições cross-site para execução local.
        host = self.headers.get('Host', '').lower()
        origin = self.headers.get('Origin', '')
        allowed_hosts = (f'127.0.0.1:{PORT}', f'localhost:{PORT}')
        allowed_origins = (f'http://127.0.0.1:{PORT}', f'http://localhost:{PORT}')
        if host not in allowed_hosts or origin not in allowed_origins:
            return self.send_json(403, {'error': 'Origem não permitida'})
        if not secrets.compare_digest(self.headers.get('X-CyberSec-Token', ''), CSRF_TOKEN):
            return self.send_json(403, {'error': 'Origem não permitida'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            return self.send_json(400, {'error': 'Tamanho inválido'})
        if length <= 0 or length > 30000:
            return self.send_json(413, {'error': 'Requisição fora do limite'})
        if not self.headers.get('Content-Type', '').startswith('application/json'):
            return self.send_json(415, {'error': 'É necessário enviar JSON'})
        try:
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                return self.send_json(400, {'error': 'O corpo JSON deve ser um objeto'})
            text = data.get('message', '')
            skill = data.get('skill') or None
            sid = data.get('session') or ''
            if not isinstance(text, str) or not isinstance(sid, str) or (skill is not None and not isinstance(skill, str)):
                return self.send_json(400, {'error': 'Dados inválidos'})
            if len(sid) > 96:
                return self.send_json(400, {'error': 'Sessão inválida'})
            sid, session = _get_or_create_session(sid)
            selected, answer = session.ask(text, skill)
            return self.send_json(200, {'session': sid, 'skills': selected, 'answer': answer})
        except (ValueError, RuntimeError) as exc:
            return self.send_json(400, {'error': str(exc)})
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self.send_json(400, {'error': 'JSON inválido'})


if __name__ == '__main__':
    print(f'CyberSec Harness Web em http://{HOST}:{PORT} | provedor: {PROVIDER}')
    print('Uso local. Não exponha este servidor à internet. Ctrl+C para encerrar.')
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
