# WhatsApp Atendimento & Reservas — Assistente com n8n + Supabase

Assistente de WhatsApp para restaurantes e negócios locais: atende o cliente, mostra o cardápio, dá endereço/horários, faz reservas completas (nome, data, hora, pessoas, com confirmação) e encaminha para um atendente humano quando pedem. Construído pela NEXUS DIGITAL SYSTEMS como projeto demonstrativo real e funcional — sem dependências externas no motor (Python puro).

## Arquitetura

Cliente (WhatsApp) → Evolution API / Z-API → n8n (workflow.json) → Motor de conversa em Python (bot/) → Supabase (reservas) → resposta automática no WhatsApp

- bot/engine.py — máquina de estados da conversa (menu, cardápio, reserva em 5 passos com validação, atendente humano, sessões independentes por número).
- bot/server.py — webhook HTTP (POST /webhook) que recebe {"telefone", "texto"} e devolve {"resposta"}; grava reservas no Supabase (REST) ou em reservas.jsonl.
- n8n/workflow.json — fluxo n8n pronto para importar.
- supabase/schema.sql — tabelas clientes, reservas e mensagens.
- tests/ — 9 testes automatizados do fluxo completo de conversa.

## Como rodar

python bot/server.py (sobe o webhook na porta 8080)
python -m unittest discover tests (roda os testes)

---
NEXUS DIGITAL SYSTEMS — automação e soluções digitais. Contato: WhatsApp +55 61 99552-3093.
