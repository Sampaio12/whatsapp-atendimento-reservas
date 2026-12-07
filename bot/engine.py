"""Motor de conversa do assistente de WhatsApp para restaurantes.

Fluxo: saudacao -> menu -> (cardapio | reserva | infos | atendente)
Reserva coleta nome, data, hora e numero de pessoas, confirma e grava.
Sem dependencias externas: roda com a biblioteca padrao do Python.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime

CARDAPIO = (
    "🍽️ *Cardápio do dia*\n"
    "• Prato executivo — R$ 29,90\n"
    "• Feijoada completa (qua/sáb) — R$ 39,90\n"
    "• Parmegiana de frango — R$ 34,90\n"
    "• Salada da casa — R$ 24,90\n"
    "Digite *2* para reservar uma mesa ou *0* para voltar ao menu."
)
INFOS = (
    "📍 *Endereço:* Rua Exemplo, 123 — Centro\n"
    "🕐 *Horário:* seg a sáb, 11h às 23h\n"
    "🚗 Estacionamento no local\n"
    "Digite *0* para voltar ao menu."
)
MENU = (
    "Como posso ajudar?\n"
    "*1* — Ver o cardápio\n"
    "*2* — Reservar uma mesa\n"
    "*3* — Endereço e horários\n"
    "*4* — Falar com um atendente"
)


@dataclass
class Sessao:
    estado: str = "menu"
    dados: dict = field(default_factory=dict)


class Assistente:
    """Um Assistente por numero de telefone (sessao em memoria)."""

    def __init__(self, nome_restaurante: str = "Restaurante Sabor & Arte"):
        self.nome = nome_restaurante
        self.sessoes: dict[str, Sessao] = {}
        self.reservas: list[dict] = []

    def responder(self, telefone: str, texto: str) -> str:
        s = self.sessoes.setdefault(telefone, Sessao())
        t = (texto or "").strip()
        baixa = t.lower()

        if s.estado == "menu":
            if baixa in ("1", "cardapio", "cardápio"):
                return CARDAPIO
            if baixa in ("2", "reservar", "reserva"):
                s.estado = "reserva_nome"
                return "Perfeito! Para reservar, me diga o *nome* de quem vem."
            if baixa in ("3", "endereco", "endereço", "horario", "horário"):
                return INFOS
            if baixa in ("4", "atendente", "humano"):
                s.estado = "atendente"
                return ("Vou te passar para um atendente. Enquanto isso, pode "
                        "adiantar o assunto por aqui. Para voltar ao robô, digite *menu*.")
            return f"Olá! Bem-vindo ao *{self.nome}* 👋\n{MENU}"

        if s.estado == "atendente":
            if baixa == "menu":
                s.estado = "menu"
                return MENU
            return "Mensagem anotada para o atendente. Digite *menu* para voltar ao robô."

        if s.estado == "reserva_nome":
            if len(t) < 2:
                return "Pode me dizer o nome completo, por favor?"
            s.dados["nome"] = t
            s.estado = "reserva_data"
            return f"Obrigado, {t.split()[0]}! Para qual *data*? (ex.: 12/12 ou amanhã)"

        if s.estado == "reserva_data":
            data = self._parse_data(t)
            if not data:
                return "Não entendi a data. Use o formato *12/12* ou diga *amanhã*."
            s.dados["data"] = data
            s.estado = "reserva_hora"
            return "E qual *horário*? (ex.: 19:30)"

        if s.estado == "reserva_hora":
            if not re.fullmatch(r"([01]?\d|2[0-3])[:h]([0-5]\d)?", t.lower()):
                return "Horário inválido. Use o formato *19:30*."
            s.dados["hora"] = t.lower().replace("h", ":")
            s.estado = "reserva_pessoas"
            return "Para *quantas pessoas*?"

        if s.estado == "reserva_pessoas":
            if not t.isdigit() or not (1 <= int(t) <= 30):
                return "Me diga um número de 1 a 30 pessoas."
            s.dados["pessoas"] = int(t)
            s.estado = "reserva_confirma"
            d = s.dados
            return (f"Confere? Reserva para *{d['nome']}*, dia *{d['data']}* às "
                    f"*{d['hora']}*, *{d['pessoas']} pessoa(s)*.\n"
                    "Digite *sim* para confirmar ou *não* para recomeçar.")

        if s.estado == "reserva_confirma":
            if baixa in ("sim", "s", "confirmar", "ok"):
                d = dict(s.dados, telefone=telefone,
                         criada_em=datetime.now().isoformat(timespec="seconds"))
                self.reservas.append(d)
                s.estado, s.dados = "menu", {}
                return (f"✅ Reserva confirmada para *{d['nome']}* — {d['data']} às "
                        f"{d['hora']}, {d['pessoas']} pessoa(s). Te esperamos!\n{MENU}")
            s.estado, s.dados = "menu", {}
            return f"Sem problema, cancelei esse rascunho.\n{MENU}"

        s.estado = "menu"
        return MENU

    @staticmethod
    def _parse_data(t: str) -> str | None:
        baixa = t.lower()
        hoje = datetime.now()
        if baixa in ("hoje",):
            return hoje.strftime("%d/%m/%Y")
        if baixa in ("amanha", "amanhã"):
            from datetime import timedelta
            return (hoje + timedelta(days=1)).strftime("%d/%m/%Y")
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?", t)
        if m:
            dia, mes = int(m.group(1)), int(m.group(2))
            ano = int(m.group(3)) if m.group(3) else hoje.year
            if ano < 100:
                ano += 2000
            try:
                return datetime(ano, mes, dia).strftime("%d/%m/%Y")
            except ValueError:
                return None
        return None
