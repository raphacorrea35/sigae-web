"""
Testes automatizados do SIGAE.

Execução: python testes.py (ou o botão "Rodar os testes" na página).
As classes T1 a T5 cobrem os testes obrigatórios do item 7 do enunciado.
"""
import random
import unittest
from datetime import datetime, timedelta

from estruturas.tabela_hash import TabelaHash
from estruturas.avl import AVL
from estruturas.rubro_negra import ArvoreRubroNegra
from sigae.sistema import SistemaSIGAE, ErroNegocio
from sigae.api import API


class RelogioFalso:
    """Relógio determinístico: cada leitura avança 1 segundo."""
    def __init__(self, inicio=datetime(2026, 11, 30, 8, 0, 0)):
        self.t = inicio

    def __call__(self):
        self.t += timedelta(seconds=1)
        return self.t


def novo():
    return SistemaSIGAE(relogio=RelogioFalso())


# --- Estruturas

class TestTabelaHash(unittest.TestCase):
    def test_inserir_buscar_remover(self):
        t = TabelaHash()
        for i in range(1, 501):
            t.inserir(i, f"v{i}")
        self.assertEqual(len(t), 500)
        self.assertEqual(t.buscar(250), "v250")
        self.assertIsNone(t.buscar(9999))
        self.assertEqual(t.remover(250), "v250")
        self.assertIsNone(t.buscar(250))
        with self.assertRaises(KeyError):
            t.remover(250)

    def test_mesmo_id_nao_duplica(self):
        t = TabelaHash()
        t.inserir(7, "a")
        t.inserir(7, "b")
        self.assertEqual(len(t), 1)
        self.assertEqual(t.buscar(7), "b")

    def test_ids_sequenciais_nao_colidem_e_tabela_cresce(self):
        t = TabelaHash()
        for i in range(1, 1001):
            t.inserir(i, i)
        e = t.estatisticas()
        self.assertEqual(e["maior_balde"], 1)                # um ID por balde
        self.assertLessEqual(e["fator_carga"], 0.75)
        self.assertGreater(e["redimensionamentos"], 0)


class TestAVL(unittest.TestCase):
    def test_exemplo_do_slide_30_20_10(self):
        t = AVL()
        for v in (30, 20, 10):          # caso LL da aula
            t.inserir(v, v)
        self.assertEqual(t.raiz.chave, 20)
        self.assertEqual(t.altura(), 2)

    def test_insercao_ordenada_continua_baixa(self):
        t = AVL()
        for i in range(1024):           # pior caso da BST comum
            t.inserir(i, i)
        self.assertEqual(t.validar(), [])
        self.assertEqual(t.altura(), 11)

    def test_insercoes_e_remocoes_aleatorias(self):
        rnd = random.Random(42)
        t = AVL()
        chaves = list(range(3000))
        rnd.shuffle(chaves)
        for k in chaves:
            t.inserir((k % 5, k), k)    # chaves em tupla, como no SIGAE
        rnd.shuffle(chaves)
        for k in chaves[:2000]:
            t.remover((k % 5, k))
        self.assertEqual(t.validar(), [])
        esperado = [k for _, k in sorted((k % 5, k) for k in chaves[2000:])]
        self.assertEqual(t.em_ordem(), esperado)
        self.assertEqual(t.minimo(), esperado[0])

    def test_chave_repetida_e_inexistente(self):
        t = AVL()
        t.inserir((1, 1), "a")
        with self.assertRaises(ValueError):
            t.inserir((1, 1), "b")
        with self.assertRaises(KeyError):
            t.remover((9, 9))
        self.assertEqual(len(t), 1)


class TestRubroNegra(unittest.TestCase):
    def test_exemplo_10_20_30(self):
        t = ArvoreRubroNegra()
        for v in (10, 20, 30):          # caso 3 (linha reta): rotação no avô
            t.inserir(v, v)
        self.assertEqual(t.raiz.chave, 20)
        self.assertEqual(t.validar(), [])

    def test_insercao_fora_de_ordem_e_percurso(self):
        t = ArvoreRubroNegra()
        for h in ("10:30", "08:00", "09:15", "08:00b", "11:00"):
            t.inserir(h, h)
        self.assertEqual(t.em_ordem(), ["08:00", "08:00b", "09:15", "10:30", "11:00"])
        self.assertEqual(t.buscar("09:15"), "09:15")
        self.assertIsNone(t.buscar("12:00"))

    def test_insercoes_e_remocoes_aleatorias(self):
        rnd = random.Random(7)
        t = ArvoreRubroNegra()
        chaves = list(range(3000))
        rnd.shuffle(chaves)
        for k in chaves:
            t.inserir((k % 5, k), k)
        rnd.shuffle(chaves)
        for k in chaves[:2000]:
            t.remover((k % 5, k))
        self.assertEqual(t.validar(), [])        # as 5 propriedades continuam valendo
        self.assertEqual(t.em_ordem(), [k for _, k in sorted((k % 5, k) for k in chaves[2000:])])

    def test_chave_repetida_e_inexistente(self):
        t = ArvoreRubroNegra()
        t.inserir((1, 1), "a")
        with self.assertRaises(ValueError):
            t.inserir((1, 1), "b")
        with self.assertRaises(KeyError):
            t.remover((9, 9))
        self.assertEqual(len(t), 1)


# --- Casos adversos

class BSTSimples:
    """A alternativa REJEITADA: árvore binária de busca SEM balanceamento (Aula 2). Não é usada no sistema."""
    def __init__(self):
        self.raiz = None

    def inserir(self, chave):
        novo = {"chave": chave, "esq": None, "dir": None}
        if self.raiz is None:
            self.raiz = novo
            return
        no = self.raiz
        while True:
            lado = "esq" if chave < no["chave"] else "dir"
            if no[lado] is None:
                no[lado] = novo
                return
            no = no[lado]

    def altura(self):
        h, nivel = 0, [self.raiz] if self.raiz else []
        while nivel:
            h += 1
            nivel = [f for no in nivel for f in (no["esq"], no["dir"]) if f]
        return h


class TestCasosAdversos(unittest.TestCase):
    def test_pacientes_chegando_em_ordem(self):
        """1000 chegadas em ordem: BST vira lista (altura 1000); AVL fica com 10 e Rubro-Negra com 17."""
        bst, avl, rn = BSTSimples(), AVL(), ArvoreRubroNegra()
        for i in range(1000):                    # chaves crescentes: pior caso da BST
            bst.inserir(i)
            avl.inserir(i, i)
            rn.inserir(i, i)
        self.assertEqual(bst.altura(), 1000)     # busca O(n)
        self.assertEqual(avl.altura(), 10)       # ~1,44·log2(n): busca O(log n)
        self.assertEqual(rn.altura(), 17)        # <= 2·log2(n+1): busca O(log n)
        self.assertEqual(avl.validar(), [])
        self.assertEqual(rn.validar(), [])

    def test_colisoes_na_tabela_hash(self):
        """50 chaves múltiplas de m: todas no MESMO balde (pior caso O(n)), mas a busca continua correta."""
        t = TabelaHash(capacidade=11, crescer=False)
        for k in range(0, 11 * 50, 11):
            t.inserir(k, k)
        self.assertEqual(t.estatisticas()["maior_balde"], 50)
        self.assertTrue(all(t.buscar(k) == k for k in range(0, 550, 11)))
        t.remover(11 * 25)
        self.assertIsNone(t.buscar(11 * 25))
        ids = TabelaHash()                       # IDs sequenciais, como no sistema
        for k in range(1, 1001):
            ids.inserir(k, k)
        self.assertEqual(ids.estatisticas()["maior_balde"], 1)

    def test_muitas_reclassificacoes(self):
        """2000 reclassificações seguidas: nenhum paciente duplicado e a AVL continua balanceada."""
        rnd = random.Random(1)
        s = novo()
        for i in range(300):
            s.cadastrar_paciente(f"P{i}", rnd.randint(1, 5))
        for _ in range(2000):
            p = s.buscar_paciente(rnd.randint(1, 300))
            s.reclassificar_paciente(p.id, rnd.choice([r for r in range(1, 6) if r != p.risco]))
        self.assertEqual(len(s.fila), 300)
        self.assertEqual(s.verificar_consistencia(), [])


# --- Regras de negócio

class T1_OrdemDeChamada(unittest.TestCase):
    """Item 7: inserir pacientes fora de ordem cronológica, repetir prioridades e demonstrar a ordem."""

    def test_risco_prevalece_e_empates_por_horario_e_id(self):
        s = novo()
        # cadastro fora de ordem cronológica, com riscos repetidos
        s.cadastrar_paciente("P1", 3, "2026-11-30 10:30")   # id 1
        s.cadastrar_paciente("P2", 1, "2026-11-30 10:45")   # id 2
        s.cadastrar_paciente("P3", 3, "2026-11-30 10:00")   # id 3
        s.cadastrar_paciente("P4", 3, "2026-11-30 10:00")   # id 4 (mesmo horário do 3)
        s.cadastrar_paciente("P5", 5, "2026-11-30 09:00")   # id 5 (chegou primeiro, menos grave)
        s.cadastrar_paciente("P6", 1, "2026-11-30 10:15")   # id 6
        esperado = [6, 2, 3, 4, 1, 5]
        self.assertEqual([p.id for p in s.fila_espera()], esperado)

        s.cadastrar_medico("Dr A", "CRM 1")
        chamados = []
        for _ in range(6):
            a = s.chamar_proximo()
            chamados.append(a.paciente_id)
            s.concluir_atendimento(a.id)
        self.assertEqual(chamados, esperado)
        self.assertEqual(s.verificar_consistencia(), [])

    def test_lista_por_chegada_e_cronologica(self):
        s = novo()
        s.cadastrar_paciente("Tarde", 3, "2026-11-30 12:00")
        s.cadastrar_paciente("Cedo", 3, "2026-11-30 07:00")
        s.cadastrar_paciente("Meio", 3, "2026-11-30 09:30")
        self.assertEqual([p.nome for p in s.listar_pacientes_por_chegada()], ["Cedo", "Meio", "Tarde"])


class T2_DesempateDeMedicos(unittest.TestCase):
    """Item 7: pelo menos três médicos com o mesmo total; demonstrar todos os desempates."""

    def test_todos_os_desempates(self):
        s = novo()
        for i in range(1, 4):
            s.cadastrar_medico(f"Dr {i}", f"CRM {i}")
        for i in range(10):
            s.cadastrar_paciente(f"P{i}", 3)

        # (a) todos com 0 consultas e sem atribuição: desempate pelo menor ID
        self.assertEqual([m.id for m in s.ordem_distribuicao()], [1, 2, 3])
        a1 = s.chamar_proximo()
        self.assertEqual(a1.medico_id, 1)
        # (b) médico 1 ocupado não pode ser escalado de novo
        a2 = s.chamar_proximo()
        a3 = s.chamar_proximo()
        self.assertEqual((a2.medico_id, a3.medico_id), (2, 3))
        with self.assertRaises(ErroNegocio):
            s.chamar_proximo()                            # todos ocupados

        # conclui na ordem 3, 1, 2: todos ficam com 1 consulta
        for a in (a3, a1, a2):
            s.concluir_atendimento(a.id)
        self.assertEqual([m.consultas_concluidas for m in s.listar_medicos()], [1, 1, 1])
        # (c) empate no total: vence quem está há mais tempo sem paciente,
        #     independentemente da ordem de conclusão
        self.assertEqual([m.id for m in s.ordem_distribuicao()], [1, 2, 3])
        b1 = s.chamar_proximo()
        self.assertEqual(b1.medico_id, 1)
        s.concluir_atendimento(b1.id)
        # (d) médico 1 com 2 consultas passa para o fim: 2, 3, 1
        self.assertEqual([m.id for m in s.ordem_distribuicao()], [2, 3, 1])
        self.assertEqual(s.verificar_consistencia(), [])

    def test_menor_numero_de_consultas_vence_mesmo_que_tenha_recebido_recentemente(self):
        s = novo()
        s.cadastrar_medico("Dr 1", "CRM 1")
        s.cadastrar_medico("Dr 2", "CRM 2")
        for i in range(5):
            s.cadastrar_paciente(f"P{i}", 2)
        a = s.chamar_proximo()                  # médico 1
        s.concluir_atendimento(a.id)            # médico 1: 1 consulta
        b = s.chamar_proximo()                  # médico 2 (0 consultas)
        self.assertEqual(b.medico_id, 2)
        s.cancelar_atendimento(b.id)            # cancelado: médico 2 continua com 0
        c = s.chamar_proximo()
        self.assertEqual(c.medico_id, 2)        # 0 < 1, embora tenha recebido mais recentemente


class T3_ChamadasSimultaneasECarga(unittest.TestCase):
    """Item 7: chamadas simultâneas, conclusões, médicos indisponíveis e distribuição de carga."""

    def test_carga_distribuida_conforme_regra(self):
        s = novo()
        for i in range(1, 5):
            s.cadastrar_medico(f"Dr {i}", f"CRM {i}")
        for i in range(40):
            s.cadastrar_paciente(f"P{i}", (i % 5) + 1)

        s.alterar_disponibilidade(4, "Indisponível")
        # 3 chamadas simultâneas (3 médicos ocupados ao mesmo tempo)
        ativos = [s.chamar_proximo() for _ in range(3)]
        self.assertEqual(sorted(a.medico_id for a in ativos), [1, 2, 3])
        with self.assertRaises(ErroNegocio) as ctx:
            s.chamar_proximo()
        self.assertIn("permanece na fila", str(ctx.exception))
        self.assertEqual(len(s.fila), 37)       # ninguém foi removido sem médico

        # não pode tornar indisponível quem está em atendimento
        with self.assertRaises(ErroNegocio):
            s.alterar_disponibilidade(1, "Indisponível")

        for a in ativos:
            s.concluir_atendimento(a.id)
        s.alterar_disponibilidade(4, "Disponível")
        # médico 4 tem 0 consultas e deve ser o próximo escalado
        self.assertEqual(s.chamar_proximo().medico_id, 4)

        # roda o restante concluindo sempre: a diferença de carga nunca passa de 1
        for a in s.listar_atendimentos("Em andamento"):
            s.concluir_atendimento(a.id)
        while not s.fila.vazia():
            a = s.chamar_proximo()
            s.concluir_atendimento(a.id)
            cargas = [m.consultas_concluidas for m in s.listar_medicos()]
            self.assertLessEqual(max(cargas) - min(cargas), 1)
        self.assertEqual(sum(m.consultas_concluidas for m in s.listar_medicos()), 40)
        self.assertEqual(s.verificar_consistencia(), [])

    def test_medico_indisponivel_nunca_recebe(self):
        s = novo()
        s.cadastrar_medico("Dr 1", "CRM 1")
        s.cadastrar_medico("Dr 2", "CRM 2")
        s.alterar_disponibilidade(1, "Indisponível")
        for i in range(5):
            s.cadastrar_paciente(f"P{i}", 1)
        for _ in range(5):
            a = s.chamar_proximo()
            self.assertEqual(a.medico_id, 2)
            s.concluir_atendimento(a.id)

    def test_contador_so_incrementa_na_conclusao(self):
        s = novo()
        s.cadastrar_medico("Dr 1", "CRM 1")
        for i in range(3):
            s.cadastrar_paciente(f"P{i}", 2)
        m = s.buscar_medico(1)
        a = s.chamar_proximo()
        self.assertEqual(m.consultas_concluidas, 0)
        s.desfazer_chamada(a.id)
        self.assertEqual(m.consultas_concluidas, 0)
        a = s.chamar_proximo()
        s.cancelar_atendimento(a.id)
        self.assertEqual(m.consultas_concluidas, 0)
        a = s.chamar_proximo()
        s.concluir_atendimento(a.id)
        self.assertEqual(m.consultas_concluidas, 1)
        with self.assertRaises(ErroNegocio):
            s.concluir_atendimento(a.id)        # concluir duas vezes não conta duas vezes
        self.assertEqual(m.consultas_concluidas, 1)


class T4_BuscaCancelamentoReclassificacao(unittest.TestCase):
    """Item 7: busca, cancelamento e reclassificação após várias atualizações, sem duplicados."""

    def test_varias_atualizacoes_sem_duplicacao(self):
        rnd = random.Random(2026)
        s = novo()
        for i in range(60):
            horario = f"2026-11-30 {rnd.randint(6, 18):02d}:{rnd.randint(0, 59):02d}"
            s.cadastrar_paciente(f"P{i}", rnd.randint(1, 5), horario)
        for _ in range(300):                    # muitas reclassificações
            pid = rnd.randint(1, 60)
            p = s.buscar_paciente(pid)
            if p.situacao == "Aguardando":
                novo_risco = rnd.choice([r for r in range(1, 6) if r != p.risco])
                s.reclassificar_paciente(pid, novo_risco)
        for pid in rnd.sample(range(1, 61), 15):
            s.cancelar_paciente(pid)

        self.assertEqual(s.verificar_consistencia(), [])
        self.assertEqual(len(s.pacientes), 60)
        self.assertEqual(len(s.chegada), 60)
        self.assertEqual(len(s.fila), 45)
        ids_fila = [p.id for p in s.fila_espera()]
        self.assertEqual(len(ids_fila), len(set(ids_fila)))          # sem duplicados
        chaves = [p.chave_prioridade() for p in s.fila_espera()]
        self.assertEqual(chaves, sorted(chaves))                     # ordem correta

        # busca por ID continua apontando para o mesmo objeto atualizado
        p = s.buscar_paciente(ids_fila[0])
        self.assertIs(p, s.fila.minimo())

    def test_reclassificacao_muda_posicao(self):
        s = novo()
        s.cadastrar_paciente("A", 4, "2026-11-30 08:00")
        s.cadastrar_paciente("B", 3, "2026-11-30 08:05")
        self.assertEqual(s.fila.minimo().id, 2)
        s.reclassificar_paciente(1, 1)
        self.assertEqual(s.fila.minimo().id, 1)
        self.assertEqual(s.buscar_paciente(1).reclassificacoes, 1)

    def test_regras_de_validacao(self):
        s = novo()
        s.cadastrar_paciente("A", 3)
        with self.assertRaises(ErroNegocio):
            s.cadastrar_paciente("", 3)
        with self.assertRaises(ErroNegocio):
            s.cadastrar_paciente("X Y", 7)
        with self.assertRaises(ErroNegocio):
            s.cadastrar_paciente("X Y", 3, "ontem")
        with self.assertRaises(ErroNegocio):
            s.reclassificar_paciente(1, 3)        # igual à atual
        with self.assertRaises(ErroNegocio):
            s.buscar_paciente(99)
        with self.assertRaises(ErroNegocio):
            s.buscar_paciente("abc")
        s.cancelar_paciente(1)
        with self.assertRaises(ErroNegocio):
            s.reclassificar_paciente(1, 2)        # cancelado não reclassifica
        with self.assertRaises(ErroNegocio):
            s.cancelar_paciente(1)                # não cancela duas vezes
        s.cadastrar_medico("Dr A", "crm 1")
        with self.assertRaises(ErroNegocio):
            s.cadastrar_medico("Dr B", "CRM 1")   # registro duplicado
        self.assertEqual(len(s.pacientes), 1)     # validações não criaram registros
        self.assertEqual(s.verificar_consistencia(), [])

    def test_desfazer_devolve_paciente_com_mesma_prioridade(self):
        s = novo()
        s.cadastrar_medico("Dr A", "CRM 1")
        s.cadastrar_medico("Dr B", "CRM 2")
        s.cadastrar_paciente("Grave", 1, "2026-11-30 08:00")
        s.cadastrar_paciente("Leve", 5, "2026-11-30 07:00")
        a = s.chamar_proximo()
        self.assertEqual((a.paciente_id, a.medico_id), (1, 1))
        s.desfazer_chamada(a.id)
        self.assertEqual(s.fila.minimo().id, 1)               # volta na frente
        m1 = s.buscar_medico(1)
        self.assertEqual(m1.ordem_ultima_atribuicao, 0)     # como se não tivesse recebido
        self.assertEqual([m.id for m in s.ordem_distribuicao()], [1, 2])
        self.assertEqual(s.verificar_consistencia(), [])

    def test_cancelar_paciente_em_atendimento_libera_medico(self):
        s = novo()
        s.cadastrar_medico("Dr A", "CRM 1")
        s.cadastrar_paciente("P", 2)
        a = s.chamar_proximo()
        s.cancelar_paciente(1)
        self.assertEqual(s.buscar_paciente(1).situacao, "Cancelado")
        self.assertEqual(s.buscar_medico(1).situacao, "Disponível")
        self.assertEqual(s.atendimentos.buscar(a.id).situacao, "Cancelado")
        self.assertEqual(s.verificar_consistencia(), [])


class T5_Persistencia(unittest.TestCase):
    def test_exportar_importar_reconstroi_estruturas(self):
        s = novo()
        for i in range(1, 4):
            s.cadastrar_medico(f"Dr {i}", f"CRM {i}")
        for i in range(12):
            s.cadastrar_paciente(f"P{i}", (i % 5) + 1, f"2026-11-30 {8 + i % 4:02d}:{i:02d}")
        a = s.chamar_proximo()
        s.concluir_atendimento(a.id)
        s.chamar_proximo()
        s.cancelar_paciente(12)
        s.alterar_disponibilidade(3, "Indisponível")

        r = SistemaSIGAE.importar(s.exportar(), relogio=RelogioFalso())
        self.assertEqual(r.verificar_consistencia(), [])
        self.assertEqual([p.id for p in r.fila_espera()], [p.id for p in s.fila_espera()])
        self.assertEqual([m.id for m in r.ordem_distribuicao()], [m.id for m in s.ordem_distribuicao()])
        self.assertEqual(r.painel()["totais"], s.painel()["totais"])
        self.assertEqual(r.cadastrar_paciente("Novo", 3).id, 13)    # IDs continuam únicos


# --- Ponte com a tela (sigae/api.py)

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.api = API(novo(), novo)

    def test_fluxo_completo_pela_api(self):
        status, p, alterou = self.api.tratar("POST", "/pacientes", {"nome": "Ana", "risco": 2})
        self.assertEqual((status, p["id"], alterou), (200, 1, True))
        self.api.tratar("POST", "/medicos", {"nome": "Dr X", "registro": "CRM 9"})
        status, a, _ = self.api.tratar("POST", "/chamar")
        self.assertEqual(a["paciente_id"], 1)
        self.api.tratar("POST", f"/atendimentos/{a['id']}/concluir")
        _, por_medico, alterou = self.api.tratar("GET", "/por-medico")
        self.assertEqual(por_medico[0]["concluidas"], 1)
        self.assertFalse(alterou)                       # consulta não altera nada
        self.assertEqual(self.api.s.verificar_consistencia(), [])

    def test_erros_viram_mensagem_sem_criar_registro(self):
        for corpo in ({"nome": "", "risco": 1}, {"nome": "Ana", "risco": 0}, {"nome": "Ana", "risco": "x"}):
            status, dados, alterou = self.api.tratar("POST", "/pacientes", corpo)
            self.assertEqual(status, 400)
            self.assertIn("erro", dados)
            self.assertFalse(alterou)
        self.assertEqual(self.api.tratar("GET", "/pacientes/99")[0], 400)
        self.assertEqual(self.api.tratar("POST", "/chamar")[0], 400)
        self.assertEqual(self.api.tratar("POST", "/atendimentos/1/explodir")[0], 400)
        self.assertEqual(self.api.tratar("GET", "/rota-que-nao-existe")[0], 400)
        self.assertEqual(self.api.tratar("GET", "/painel")[1]["totais"]["Aguardando"], 0)

    def test_dados_de_exemplo_e_zerar(self):
        self.api.tratar("POST", "/reiniciar", {"exemplo": True})
        self.assertEqual(len(self.api.tratar("GET", "/fila")[1]), 9)
        self.assertEqual(len(self.api.tratar("GET", "/medicos")[1]), 4)
        self.api.tratar("POST", "/reiniciar", {})
        self.assertEqual(self.api.tratar("GET", "/fila")[1], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
