"""
Roteamento das ações da interface para o SistemaSIGAE.

tratar() recebe método e caminho (ex.: "POST", "/chamar") e devolve
(status, dados, alterou), em que alterou indica que os dados precisam ser salvos.
"""
from datetime import timedelta

from sigae.sistema import ErroNegocio
from sigae.modelos import RISCOS


def carregar_exemplo(sistema):
    """Carrega dados fictícios: pacientes fora da ordem de chegada e com riscos repetidos."""
    base = sistema.agora().replace(second=0, microsecond=0) - timedelta(hours=1)
    pacientes = [
        ("Ana Fictícia", 3, 40), ("Bruno Exemplo", 1, 25), ("Carla Teste", 3, 10),
        ("Diego Simulado", 5, 5), ("Elisa Modelo", 2, 50), ("Fábio Demo", 1, 30),
        ("Gabriela Ficta", 4, 15), ("Heitor Amostra", 3, 10), ("Isabela Caso", 2, 20),
    ]
    for nome, risco, minutos in pacientes:
        sistema.cadastrar_paciente(nome, risco, base + timedelta(minutes=minutos))
    for nome, crm in [("Dra. Helena Souza", "CRM-RJ 00001"), ("Dr. Paulo Lima", "CRM-RJ 00002"),
                      ("Dra. Marta Reis", "CRM-RJ 00003"), ("Dr. Otávio Nunes", "CRM-RJ 00004")]:
        sistema.cadastrar_medico(nome, crm)


class API:
    def __init__(self, sistema, fabrica_sistema):
        self.s = sistema
        self._fabrica = fabrica_sistema

    def tratar(self, metodo, caminho, corpo=None, consulta=None):
        corpo = corpo or {}
        consulta = consulta or {}
        partes = [p for p in caminho.strip("/").split("/") if p]
        try:
            dados, alterou = self._rotear(metodo.upper(), partes, corpo, consulta)
            return 200, dados, alterou
        except ErroNegocio as e:
            return 400, {"erro": str(e)}, False
        except (ValueError, TypeError, KeyError) as e:
            return 400, {"erro": f"Dados inválidos: {e}"}, False

    def _rotear(self, metodo, p, corpo, consulta):
        s = self.s
        situacao = consulta.get("situacao") or None
        n = len(p)

        if metodo == "GET":
            if p == ["painel"]:
                return s.painel(), False
            if p == ["riscos"]:
                return [{"nivel": k, "descricao": v} for k, v in RISCOS.items()], False
            if p == ["pacientes"]:
                return [x.para_dict() for x in s.listar_pacientes_por_chegada(situacao)], False
            if n == 2 and p[0] == "pacientes":
                paciente = s.buscar_paciente(p[1])
                r = paciente.para_dict()
                if paciente.atendimento_id:
                    r["atendimento"] = s.atendimentos.buscar(paciente.atendimento_id).para_dict()
                return r, False
            if p == ["fila"]:
                return [x.para_dict() for x in s.fila_espera()], False
            if p == ["medicos"]:
                return [m.para_dict() for m in s.listar_medicos()], False
            if n == 2 and p[0] == "medicos":
                return s.buscar_medico(p[1]).para_dict(), False
            if p == ["medicos-ordem"]:
                return [m.para_dict() for m in s.ordem_distribuicao()], False
            if p == ["atendimentos"]:
                res = []
                for a in s.listar_atendimentos(situacao):
                    d = a.para_dict()
                    d["paciente"] = s.pacientes.buscar(a.paciente_id).nome
                    d["medico"] = s.medicos.buscar(a.medico_id).nome
                    res.append(d)
                return res, False
            if p == ["por-medico"]:
                return [{"id": i, "nome": nome, "concluidas": c} for i, nome, c in s.quantidade_por_medico()], False
            if p == ["log"]:
                return s.log[-100:][::-1], False

        if metodo == "POST":
            if p == ["pacientes"]:
                return s.cadastrar_paciente(corpo.get("nome"), corpo.get("risco"),
                                            corpo.get("horario_chegada") or None).para_dict(), True
            if n == 3 and p[0] == "pacientes" and p[2] == "reclassificar":
                return s.reclassificar_paciente(p[1], corpo.get("risco")).para_dict(), True
            if n == 3 and p[0] == "pacientes" and p[2] == "cancelar":
                return s.cancelar_paciente(p[1]).para_dict(), True
            if p == ["medicos"]:
                return s.cadastrar_medico(corpo.get("nome"), corpo.get("registro")).para_dict(), True
            if n == 3 and p[0] == "medicos" and p[2] == "disponibilidade":
                return s.alterar_disponibilidade(p[1], corpo.get("situacao")).para_dict(), True
            if p == ["chamar"]:
                return s.chamar_proximo().para_dict(), True
            if n == 3 and p[0] == "atendimentos":
                acoes = {"concluir": s.concluir_atendimento,
                         "cancelar": s.cancelar_atendimento,
                         "desfazer": s.desfazer_chamada}
                if p[2] not in acoes:
                    raise ErroNegocio("Ação inválida.")
                return acoes[p[2]](p[1]).para_dict(), True
            if p == ["reiniciar"]:
                self.s = self._fabrica()
                if corpo.get("exemplo"):
                    carregar_exemplo(self.s)
                return {"ok": True}, True

        raise ErroNegocio(f"Rota não encontrada: {metodo} /api/{'/'.join(p)}")
