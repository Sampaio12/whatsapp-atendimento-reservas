import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "bot"))
from engine import Assistente  # noqa: E402


class TestaFluxo(unittest.TestCase):
    def setUp(self):
        self.a = Assistente()
        self.tel = "5561999999999"

    def conversa(self, *msgs):
        r = ""
        for m in msgs:
            r = self.a.responder(self.tel, m)
        return r

    def test_menu_inicial(self):
        r = self.a.responder(self.tel, "oi")
        self.assertIn("Reservar uma mesa", r)

    def test_cardapio(self):
        r = self.conversa("oi", "1")
        self.assertIn("Cardápio", r)

    def test_reserva_completa(self):
        r = self.conversa("2", "Maria Silva", "12/12", "19:30", "4", "sim")
        self.assertIn("Reserva confirmada", r)
        self.assertEqual(len(self.a.reservas), 1)
        res = self.a.reservas[0]
        self.assertEqual(res["nome"], "Maria Silva")
        self.assertEqual(res["pessoas"], 4)

    def test_reserva_cancelada(self):
        r = self.conversa("2", "João", "amanhã", "20h", "2", "não")
        self.assertIn("cancelei", r)
        self.assertEqual(len(self.a.reservas), 0)

    def test_data_invalida_repete(self):
        r = self.conversa("2", "Ana", "banana")
        self.assertIn("Não entendi a data", r)

    def test_hora_invalida_repete(self):
        r = self.conversa("2", "Ana", "12/12", "99:99")
        self.assertIn("Horário inválido", r)

    def test_pessoas_fora_da_faixa(self):
        r = self.conversa("2", "Ana", "12/12", "19:00", "99")
        self.assertIn("1 a 30", r)

    def test_atendente_e_volta(self):
        r = self.conversa("4", "quero reclamar")
        self.assertIn("anotada", r)
        r = self.a.responder(self.tel, "menu")
        self.assertIn("Reservar", r)

    def test_sessoes_independentes(self):
        self.a.responder("111", "2")
        r = self.a.responder("222", "oi")
        self.assertIn("Bem-vindo", r)


if __name__ == "__main__":
    unittest.main()
