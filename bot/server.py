"""Webhook HTTP do assistente (biblioteca padrao apenas).

Recebe POST /webhook com JSON {"telefone": "...", "texto": "..."} e devolve
{"resposta": ...}. Reservas confirmadas vao para reservas.jsonl (ou Supabase,
se SUPABASE_URL e SUPABASE_KEY estiverem definidas).
"""
from __future__ import annotations

import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

from engine import Assistente

assistente = Assistente()


def salvar(reserva: dict) -> None:
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY")
    if url and key:
        req = urllib.request.Request(
            f"{url}/rest/v1/reservas",
            data=json.dumps(reserva).encode(),
            headers={"apikey": key, "Authorization": f"Bearer {key}",
                     "Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=10)
    else:
        with open("reservas.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(reserva, ensure_ascii=False) + "\n")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):  # noqa: N802
        if self.path != "/webhook":
            self.send_response(404); self.end_headers(); return
        corpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        antes = len(assistente.reservas)
        resposta = assistente.responder(corpo.get("telefone", ""), corpo.get("texto", ""))
        if len(assistente.reservas) > antes:
            salvar(assistente.reservas[-1])
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"resposta": resposta}).encode())

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", "8080"))
    print(f"Assistente ouvindo em http://localhost:{porta}/webhook")
    HTTPServer(("0.0.0.0", porta), Handler).serve_forever()
