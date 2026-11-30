"""Entidades e situações do SIGAE."""
from dataclasses import dataclass, asdict
from typing import Optional

RISCOS = {
    1: "Emergência",
    2: "Muito urgente",
    3: "Urgente",
    4: "Pouco urgente",
    5: "Não urgente",
}

AGUARDANDO = "Aguardando"
EM_ATENDIMENTO = "Em atendimento"
CONCLUIDO = "Concluído"
CANCELADO = "Cancelado"
SITUACOES_PACIENTE = (AGUARDANDO, EM_ATENDIMENTO, CONCLUIDO, CANCELADO)

DISPONIVEL = "Disponível"
MEDICO_EM_ATENDIMENTO = "Em atendimento"
INDISPONIVEL = "Indisponível"

AT_EM_ANDAMENTO = "Em andamento"
AT_CONCLUIDO = "Concluído"
AT_CANCELADO = "Cancelado"
AT_DESFEITO = "Desfeito"


@dataclass
class Paciente:
    id: int
    nome: str
    horario_chegada: str          # "AAAA-MM-DD HH:MM:SS", ordenável como texto
    risco: int
    situacao: str = AGUARDANDO
    atendimento_id: Optional[int] = None
    reclassificacoes: int = 0

    def chave_prioridade(self):
        """Menor risco primeiro; empate pelo horário de chegada e depois pelo ID."""
        return (self.risco, self.horario_chegada, self.id)

    def chave_chegada(self):
        return (self.horario_chegada, self.id)

    def para_dict(self):
        d = asdict(self)
        d["risco_descricao"] = RISCOS[self.risco]
        return d


@dataclass
class Medico:
    id: int
    nome: str
    registro: str
    situacao: str = DISPONIVEL
    consultas_concluidas: int = 0
    ordem_ultima_atribuicao: int = 0      # 0: nunca recebeu paciente
    horario_ultima_atribuicao: Optional[str] = None
    atendimento_id: Optional[int] = None

    def chave_distribuicao(self):
        """Menos consultas primeiro; empate por quem está há mais tempo sem paciente e depois pelo ID."""
        return (self.consultas_concluidas, self.ordem_ultima_atribuicao, self.id)

    def para_dict(self):
        return asdict(self)


@dataclass
class Atendimento:
    id: int
    paciente_id: int
    medico_id: int
    inicio: str
    situacao: str = AT_EM_ANDAMENTO
    fim: Optional[str] = None
    # usados para restaurar o médico ao desfazer a chamada
    medico_ordem_anterior: int = 0
    medico_horario_anterior: Optional[str] = None

    def para_dict(self):
        return asdict(self)
