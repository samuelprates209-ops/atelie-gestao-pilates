"""Entrada da Vercel para o painel Ateliê Gestão Pilates.

O painel foi escrito com o servidor HTTP padrão do Python (http.server).
A Vercel roda apps WSGI, então este arquivo traduz cada requisição WSGI
para o Handler original, sem mudar nada da lógica do painel.
"""
from __future__ import annotations

import io
import os
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent / "Atelie_Gestao_Pilates"
sys.path.insert(0, str(APP_DIR))

import app as painel  # noqa: E402  (Atelie_Gestao_Pilates/app.py)

_initialized = False
_init_error = None


def _ensure_initialized():
    global _initialized, _init_error
    if _initialized:
        return
    if not painel.DATABASE_URL:
        _init_error = "Configure DATABASE_URL nas variáveis de ambiente da Vercel."
    elif not painel.APP_PASSWORD:
        _init_error = "Configure APP_PASSWORD nas variáveis de ambiente da Vercel."
    else:
        painel.initialize()
        _init_error = None
    _initialized = True


class _FakeServer:
    server_name = "vercel"
    server_port = 443


class _WSGIHandler(painel.Handler):
    """Roda o Handler original lendo/escrevendo em memória."""

    def __init__(self, raw_request: bytes, client_address):
        self._raw_request = raw_request
        super().__init__(None, client_address, _FakeServer())

    def setup(self):
        self.connection = None
        self.rfile = io.BytesIO(self._raw_request)
        self.wfile = io.BytesIO()

    def finish(self):
        pass


def _build_raw_request(environ) -> bytes:
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "/") or "/"
    query = environ.get("QUERY_STRING", "")
    target = path + (f"?{query}" if query else "")
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    body = environ["wsgi.input"].read(length) if length > 0 else b""

    headers = []
    for key, value in environ.items():
        if key.startswith("HTTP_"):
            name = key[5:].replace("_", "-").title()
            headers.append((name, value))
    if environ.get("CONTENT_TYPE"):
        headers.append(("Content-Type", environ["CONTENT_TYPE"]))
    headers.append(("Content-Length", str(len(body))))

    lines = [f"{method} {target} HTTP/1.1"] + [f"{k}: {v}" for k, v in headers]
    head = ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1", "replace")
    return head + body


def _parse_response(raw: bytes):
    head, _, body = raw.partition(b"\r\n\r\n")
    lines = head.decode("latin-1").split("\r\n")
    status_parts = lines[0].split(" ", 2)
    status = f"{status_parts[1]} {status_parts[2] if len(status_parts) > 2 else ''}".strip()
    headers = []
    for line in lines[1:]:
        if ":" in line:
            name, value = line.split(":", 1)
            if name.strip().lower() in {"connection", "server", "date"}:
                continue
            headers.append((name.strip(), value.strip()))
    return status, headers, body


def app(environ, start_response):
    _ensure_initialized()
    if _init_error:
        body = _init_error.encode("utf-8")
        start_response("500 Internal Server Error",
                       [("Content-Type", "text/plain; charset=utf-8"), ("Content-Length", str(len(body)))])
        return [body]

    raw_request = _build_raw_request(environ)
    client = (environ.get("REMOTE_ADDR", "0.0.0.0"), 0)
    handler = _WSGIHandler(raw_request, client)
    status, headers, body = _parse_response(handler.wfile.getvalue())
    start_response(status, headers)
    if environ.get("REQUEST_METHOD") == "HEAD":
        return [b""]
    return [body]
