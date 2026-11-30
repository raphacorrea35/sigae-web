"""Tabela hash com encadeamento separado, indexada por chaves inteiras (IDs)."""

FATOR_CARGA_MAX = 0.75


def _eh_primo(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def _proximo_primo(n):
    while not _eh_primo(n):
        n += 1
    return n


class TabelaHash:
    def __init__(self, capacidade=11, crescer=True):
        self.capacidade = _proximo_primo(capacidade)
        self.baldes = [[] for _ in range(self.capacidade)]
        self.tamanho = 0
        self.crescer = crescer
        self.redimensionamentos = 0

    def __len__(self):
        return self.tamanho

    def _hash(self, chave):
        return chave % self.capacidade

    def inserir(self, chave, valor):
        balde = self.baldes[self._hash(chave)]
        for par in balde:
            if par[0] == chave:
                par[1] = valor
                return
        balde.append([chave, valor])
        self.tamanho += 1
        if self.crescer and self.tamanho / self.capacidade > FATOR_CARGA_MAX:
            self._redimensionar()

    def buscar(self, chave):
        for c, v in self.baldes[self._hash(chave)]:
            if c == chave:
                return v
        return None

    def remover(self, chave):
        balde = self.baldes[self._hash(chave)]
        for i, (c, v) in enumerate(balde):
            if c == chave:
                del balde[i]
                self.tamanho -= 1
                return v
        raise KeyError(chave)

    def _redimensionar(self):
        # m continua primo para manter a distribuição de k % m uniforme
        antigos = self.baldes
        self.capacidade = _proximo_primo(2 * self.capacidade)
        self.baldes = [[] for _ in range(self.capacidade)]
        self.tamanho = 0
        self.redimensionamentos += 1
        for balde in antigos:
            for chave, valor in balde:
                self.inserir(chave, valor)

    def valores(self):
        return [v for balde in self.baldes for _, v in balde]

    def estatisticas(self):
        ocupados = sum(1 for b in self.baldes if b)
        return {
            "tamanho": self.tamanho,
            "capacidade": self.capacidade,
            "fator_carga": round(self.tamanho / self.capacidade, 3),
            "baldes_ocupados": ocupados,
            "maior_balde": max(len(b) for b in self.baldes),
            "colisoes": self.tamanho - ocupados,
            "redimensionamentos": self.redimensionamentos,
        }
