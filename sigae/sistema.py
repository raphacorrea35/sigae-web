"""
Regras de negócio do SIGAE.

Índices (todos guardam o mesmo objeto Paciente/Medico):
    pacientes, medicos, atendimentos  TabelaHash        id
    chegada                           ArvoreRubroNegra  (horario_chegada, id)
    fila                              AVL               (risco, horario_chegada, id)   apenas Aguardando
    medicos_livres                    AVL               (consultas, ordem_ultima, id)  apenas Disponível

Um campo que faz parte da chave só é alterado com o objeto fora da árvore:
remove com a chave antiga, altera e insere com a chave nova.
"""
from datetime import datetime

from estruturas.tabela_hash import TabelaHash
from estruturas.avl import AVL
from estruturas.rubro_negra import ArvoreRubroNegra
from sigae.modelos import (
    Paciente, Medico, Atendimento, RISCOS,
    AGUARDANDO, EM_ATENDIMENTO, CONCLUIDO, CANCELADO, SITUACOES_PACIENTE,
    DISPONIVEL, MEDICO_EM_ATENDIMENTO, INDISPONIVEL,
    AT_EM_ANDAMENTO, AT_CONCLUIDO, AT_CANCELADO, AT_DESFEITO,
)

FORMATO_HORA = "%Y-%m-%d %H:%M:%S"


class ErroNegocio(Exception):
    """Erro de validação ou de regra de negócio; a mensagem é exibida ao usuário."""


def _normalizar_horario(valor):
    """Aceita 'AAAA-MM-DD HH:MM[:SS]' e o formato do campo datetime-local."""
    if isinstance(valor, datetime):
        return valor.strftime(FORMATO_HORA)
    texto = str(valor).strip().replace("T", " ")
    for formato in (FORMATO_HORA, "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(texto, formato).strftime(FORMATO_HORA)
        except ValueError:
            pass
    raise ErroNegocio(f"Horário inválido: '{valor}'. Use AAAA-MM-DD HH:MM.")


class SistemaSIGAE:
    def __init__(self, relogio=datetime.now):
        self._relogio = relogio
        self.pacientes = TabelaHash()
        self.medicos = TabelaHash()
        self.atendimentos = TabelaHash()
        self.chegada = ArvoreRubroNegra()
        self.fila = AVL()
        self.medicos_livres = AVL()
        self._prox_paciente = 1
        self._prox_medico = 1
        self._prox_atendimento = 1
        self._seq_chamada = 0          # define quem está há mais tempo sem receber paciente
        self.log = []

    def agora(self):
        return self._relogio()

    def _agora(self):
        return self._relogio().strftime(FORMATO_HORA)

    def _registrar(self, msg):
        self.log.append(f"[{self._agora()}] {msg}")
        del self.log[:-300]

    @staticmethod
    def _id(valor):
        try:
            return int(valor)
        except (TypeError, ValueError):
            raise ErroNegocio("ID deve ser um número inteiro.")

    def buscar_paciente(self, id_):
        p = self.pacientes.buscar(self._id(id_))
        if p is None:
            raise ErroNegocio(f"Paciente {id_} não encontrado.")
        return p

    def buscar_medico(self, id_):
        m = self.medicos.buscar(self._id(id_))
        if m is None:
            raise ErroNegocio(f"Médico {id_} não encontrado.")
        return m

    def buscar_atendimento(self, id_):
        a = self.atendimentos.buscar(self._id(id_))
        if a is None:
            raise ErroNegocio(f"Atendimento {id_} não encontrado.")
        return a

    @staticmethod
    def _validar_risco(risco):
        try:
            r = int(risco)
        except (TypeError, ValueError):
            r = 0
        if r not in RISCOS:
            raise ErroNegocio("Classificação de risco deve estar entre 1 (Emergência) e 5 (Não urgente).")
        return r

    @staticmethod
    def _validar_texto(texto, campo="Nome"):
        texto = (texto or "").strip()
        if not texto:
            raise ErroNegocio(f"{campo} é obrigatório.")
        if len(texto) > 100:
            raise ErroNegocio(f"{campo} deve ter no máximo 100 caracteres.")
        return texto

    # --- Pacientes
    def cadastrar_paciente(self, nome, risco, horario_chegada=None):
        nome = self._validar_texto(nome)
        risco = self._validar_risco(risco)
        horario = _normalizar_horario(horario_chegada) if horario_chegada else self._agora()
        p = Paciente(id=self._prox_paciente, nome=nome, horario_chegada=horario, risco=risco)
        self._prox_paciente += 1
        self.pacientes.inserir(p.id, p)
        self.chegada.inserir(p.chave_chegada(), p)
        self.fila.inserir(p.chave_prioridade(), p)
        self._registrar(f"Paciente #{p.id} ({p.nome}) cadastrado, risco {risco}, chegada {horario}")
        return p

    def reclassificar_paciente(self, id_, novo_risco):
        p = self.buscar_paciente(id_)
        novo = self._validar_risco(novo_risco)
        if p.situacao != AGUARDANDO:
            raise ErroNegocio(f"Só é possível reclassificar quem está aguardando (situação atual: {p.situacao}).")
        if novo == p.risco:
            raise ErroNegocio("A nova classificação é igual à atual.")
        self.fila.remover(p.chave_prioridade())
        antigo, p.risco = p.risco, novo
        p.reclassificacoes += 1
        self.fila.inserir(p.chave_prioridade(), p)
        self._registrar(f"Paciente #{p.id} reclassificado: {antigo} -> {novo}")
        return p

    def cancelar_paciente(self, id_):
        p = self.buscar_paciente(id_)
        if p.situacao == AGUARDANDO:
            self.fila.remover(p.chave_prioridade())
            p.situacao = CANCELADO
            self._registrar(f"Paciente #{p.id} cancelado (saiu da fila)")
            return p
        if p.situacao == EM_ATENDIMENTO:
            self.cancelar_atendimento(p.atendimento_id)
            return p
        raise ErroNegocio(f"Paciente #{p.id} já está '{p.situacao}' e não pode ser cancelado.")

    def listar_pacientes_por_chegada(self, situacao=None):
        """Pacientes em ordem de chegada (percurso em-ordem da Rubro-Negra)."""
        return [p for p in self.chegada.em_ordem() if situacao is None or p.situacao == situacao]

    def fila_espera(self):
        """Pacientes aguardando na ordem em que serão chamados."""
        return self.fila.em_ordem()

    # --- Médicos
    def cadastrar_medico(self, nome, registro):
        nome = self._validar_texto(nome)
        registro = self._validar_texto(registro, "Registro profissional").upper()
        for m in self.medicos.valores():
            if m.registro == registro:
                raise ErroNegocio(f"Registro {registro} já cadastrado para o médico #{m.id}.")
        m = Medico(id=self._prox_medico, nome=nome, registro=registro)
        self._prox_medico += 1
        self.medicos.inserir(m.id, m)
        self.medicos_livres.inserir(m.chave_distribuicao(), m)
        self._registrar(f"Médico #{m.id} ({m.nome}) cadastrado")
        return m

    def alterar_disponibilidade(self, id_, nova_situacao):
        m = self.buscar_medico(id_)
        if nova_situacao not in (DISPONIVEL, INDISPONIVEL):
            raise ErroNegocio("Situação deve ser 'Disponível' ou 'Indisponível'.")
        if m.situacao == MEDICO_EM_ATENDIMENTO:
            raise ErroNegocio(f"Médico #{m.id} está em atendimento. Conclua, cancele ou desfaça o atendimento antes.")
        if m.situacao == nova_situacao:
            raise ErroNegocio(f"Médico #{m.id} já está '{nova_situacao}'.")
        if nova_situacao == INDISPONIVEL:
            self.medicos_livres.remover(m.chave_distribuicao())
        else:
            self.medicos_livres.inserir(m.chave_distribuicao(), m)
        m.situacao = nova_situacao
        self._registrar(f"Médico #{m.id} agora está {nova_situacao}")
        return m

    def listar_medicos(self):
        return [self.medicos.buscar(i) for i in range(1, self._prox_medico)]

    def ordem_distribuicao(self):
        """Médicos disponíveis na ordem em que seriam escalados."""
        return self.medicos_livres.em_ordem()

    # --- Atendimentos
    def chamar_proximo(self):
        if self.fila.vazia():
            raise ErroNegocio("Não há pacientes aguardando.")
        if self.medicos_livres.vazia():          # o paciente só sai da fila se houver médico
            raise ErroNegocio("Nenhum médico disponível. O paciente permanece na fila.")
        p = self.fila.minimo()
        m = self.medicos_livres.minimo()
        self.fila.remover(p.chave_prioridade())
        self.medicos_livres.remover(m.chave_distribuicao())

        agora = self._agora()
        a = Atendimento(id=self._prox_atendimento, paciente_id=p.id, medico_id=m.id, inicio=agora,
                        medico_ordem_anterior=m.ordem_ultima_atribuicao,
                        medico_horario_anterior=m.horario_ultima_atribuicao)
        self._prox_atendimento += 1
        self.atendimentos.inserir(a.id, a)

        self._seq_chamada += 1
        m.ordem_ultima_atribuicao = self._seq_chamada
        m.horario_ultima_atribuicao = agora
        m.situacao, m.atendimento_id = MEDICO_EM_ATENDIMENTO, a.id
        p.situacao, p.atendimento_id = EM_ATENDIMENTO, a.id
        self._registrar(f"Chamada: paciente #{p.id} (risco {p.risco}) -> médico #{m.id} [atendimento #{a.id}]")
        return a

    def _encerrar(self, id_, nova_situacao):
        """Parte comum de concluir, cancelar e desfazer."""
        a = self.buscar_atendimento(id_)
        if a.situacao != AT_EM_ANDAMENTO:
            raise ErroNegocio(f"Atendimento #{a.id} já está '{a.situacao}'.")
        a.situacao = nova_situacao
        a.fim = self._agora()
        return a, self.pacientes.buscar(a.paciente_id), self.medicos.buscar(a.medico_id)

    def _liberar_medico(self, m):
        m.situacao, m.atendimento_id = DISPONIVEL, None
        self.medicos_livres.inserir(m.chave_distribuicao(), m)

    def concluir_atendimento(self, id_):
        a, p, m = self._encerrar(id_, AT_CONCLUIDO)
        m.consultas_concluidas += 1
        p.situacao = CONCLUIDO
        self._liberar_medico(m)
        self._registrar(f"Atendimento #{a.id} concluído (médico #{m.id} agora com {m.consultas_concluidas})")
        return a

    def cancelar_atendimento(self, id_):
        a, p, m = self._encerrar(id_, AT_CANCELADO)
        p.situacao = CANCELADO
        self._liberar_medico(m)
        self._registrar(f"Atendimento #{a.id} cancelado (não conta para o médico #{m.id})")
        return a

    def desfazer_chamada(self, id_):
        """Devolve o paciente à fila e restaura a última atribuição do médico."""
        a, p, m = self._encerrar(id_, AT_DESFEITO)
        m.ordem_ultima_atribuicao = a.medico_ordem_anterior
        m.horario_ultima_atribuicao = a.medico_horario_anterior
        self._liberar_medico(m)
        p.situacao, p.atendimento_id = AGUARDANDO, None
        self.fila.inserir(p.chave_prioridade(), p)
        self._registrar(f"Chamada do atendimento #{a.id} desfeita: paciente #{p.id} voltou à fila")
        return a

    def listar_atendimentos(self, situacao=None):
        todos = [self.atendimentos.buscar(i) for i in range(1, self._prox_atendimento)]
        return [a for a in todos if situacao is None or a.situacao == situacao]

    def quantidade_por_medico(self):
        return [(m.id, m.nome, m.consultas_concluidas) for m in self.listar_medicos()]

    # --- Painel
    def painel(self):
        pacientes = self.pacientes.valores()
        medicos = self.medicos.valores()
        return {
            "totais": {s: sum(1 for p in pacientes if p.situacao == s) for s in SITUACOES_PACIENTE},
            "aguardando": len(self.fila),
            "proximo": self.fila.minimo().para_dict() if not self.fila.vazia() else None,
            "proximo_medico": self.medicos_livres.minimo().para_dict() if not self.medicos_livres.vazia() else None,
            "medicos": {s: sum(1 for m in medicos if m.situacao == s)
                        for s in (DISPONIVEL, MEDICO_EM_ATENDIMENTO, INDISPONIVEL)},
            "atendimentos_em_andamento": len(self.listar_atendimentos(AT_EM_ANDAMENTO)),
        }

    # --- Consistência
    def verificar_consistencia(self):
        """Confere as árvores e os vínculos entre os registros. Retorna a lista de erros."""
        erros = []
        for nome, arvore in (("Rubro-Negra de chegada", self.chegada), ("AVL da fila", self.fila),
                             ("AVL de médicos livres", self.medicos_livres)):
            erros += [f"{nome}: {e}" for e in arvore.validar()]

        pacientes = self.pacientes.valores()
        if len(self.chegada) != len(pacientes):
            erros.append("Hash e Rubro-Negra de chegada têm quantidades diferentes de pacientes")
        if len(self.fila) != sum(1 for p in pacientes if p.situacao == AGUARDANDO):
            erros.append("A fila não tem exatamente os pacientes aguardando")
        for p in pacientes:
            if self.chegada.buscar(p.chave_chegada()) is not p:
                erros.append(f"Paciente #{p.id} ausente da Rubro-Negra de chegada")
            if (p.situacao == AGUARDANDO) != (self.fila.buscar(p.chave_prioridade()) is p):
                erros.append(f"Paciente #{p.id} ({p.situacao}) inconsistente com a fila")
            if p.situacao == EM_ATENDIMENTO:
                a = self.atendimentos.buscar(p.atendimento_id)
                if a is None or a.situacao != AT_EM_ANDAMENTO or a.paciente_id != p.id:
                    erros.append(f"Paciente #{p.id} em atendimento sem vínculo válido")

        medicos = self.medicos.valores()
        if len(self.medicos_livres) != sum(1 for m in medicos if m.situacao == DISPONIVEL):
            erros.append("A AVL de livres não tem exatamente os médicos disponíveis")
        for m in medicos:
            if (m.situacao == DISPONIVEL) != (self.medicos_livres.buscar(m.chave_distribuicao()) is m):
                erros.append(f"Médico #{m.id} ({m.situacao}) inconsistente com a AVL de livres")
            ativos = [a for a in self.atendimentos.valores() if a.medico_id == m.id and a.situacao == AT_EM_ANDAMENTO]
            if len(ativos) > 1:
                erros.append(f"Médico #{m.id} com dois atendimentos ao mesmo tempo")
            if (m.situacao == MEDICO_EM_ATENDIMENTO) != (len(ativos) == 1):
                erros.append(f"Médico #{m.id} ({m.situacao}) sem vínculo válido")
            concluidas = sum(1 for a in self.atendimentos.valores()
                             if a.medico_id == m.id and a.situacao == AT_CONCLUIDO)
            if concluidas != m.consultas_concluidas:
                erros.append(f"Médico #{m.id}: contador {m.consultas_concluidas}, mas {concluidas} concluídos")
        return erros

    # --- Exportação e importação
    def exportar(self):
        return {
            "versao": 2,
            "seq": [self._prox_paciente, self._prox_medico, self._prox_atendimento, self._seq_chamada],
            "pacientes": [self.pacientes.buscar(i).para_dict() for i in range(1, self._prox_paciente)],
            "medicos": [m.para_dict() for m in self.listar_medicos()],
            "atendimentos": [a.para_dict() for a in self.listar_atendimentos()],
            "log": self.log[-100:],
        }

    @classmethod
    def importar(cls, dados, relogio=datetime.now):
        """Reconstrói os índices a partir dos registros exportados."""
        s = cls(relogio=relogio)
        s._prox_paciente, s._prox_medico, s._prox_atendimento, s._seq_chamada = dados["seq"]
        for d in dados["pacientes"]:
            d = {k: v for k, v in d.items() if k != "risco_descricao"}
            p = Paciente(**d)
            s.pacientes.inserir(p.id, p)
            s.chegada.inserir(p.chave_chegada(), p)
            if p.situacao == AGUARDANDO:
                s.fila.inserir(p.chave_prioridade(), p)
        for d in dados["medicos"]:
            m = Medico(**d)
            s.medicos.inserir(m.id, m)
            if m.situacao == DISPONIVEL:
                s.medicos_livres.inserir(m.chave_distribuicao(), m)
        for d in dados["atendimentos"]:
            a = Atendimento(**d)
            s.atendimentos.inserir(a.id, a)
        s.log = list(dados.get("log", []))
        return s
