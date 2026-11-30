"""Árvore AVL com chave e valor. FB = altura(dir) - altura(esq), sempre em {-1, 0, +1}."""


class No:
    def __init__(self, chave, valor):
        self.chave = chave
        self.valor = valor
        self.esquerda = None
        self.direita = None
        self.altura = 1


class AVL:
    def __init__(self):
        self.raiz = None
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def vazia(self):
        return self.raiz is None

    def _h(self, no):
        return no.altura if no else 0

    def _fb(self, no):
        return self._h(no.direita) - self._h(no.esquerda)

    def _atualiza_altura(self, no):
        no.altura = 1 + max(self._h(no.esquerda), self._h(no.direita))

    def _rotacao_direita(self, y):
        x = y.esquerda
        y.esquerda = x.direita
        x.direita = y
        self._atualiza_altura(y)
        self._atualiza_altura(x)
        return x

    def _rotacao_esquerda(self, x):
        y = x.direita
        x.direita = y.esquerda
        y.esquerda = x
        self._atualiza_altura(x)
        self._atualiza_altura(y)
        return y

    def _balancear(self, no):
        # O caso (LL, LR, RR ou RL) é decidido pelo FB do filho do lado mais pesado.
        # Assim a mesma função serve para a inserção e para a remoção.
        self._atualiza_altura(no)
        fb = self._fb(no)
        if fb < -1:
            if self._fb(no.esquerda) > 0:                          # LR
                no.esquerda = self._rotacao_esquerda(no.esquerda)
            return self._rotacao_direita(no)                       # LL
        if fb > 1:
            if self._fb(no.direita) < 0:                           # RL
                no.direita = self._rotacao_direita(no.direita)
            return self._rotacao_esquerda(no)                      # RR
        return no

    def inserir(self, chave, valor):
        self.raiz = self._inserir(self.raiz, chave, valor)
        self.tamanho += 1

    def _inserir(self, no, chave, valor):
        if no is None:
            return No(chave, valor)
        if chave < no.chave:
            no.esquerda = self._inserir(no.esquerda, chave, valor)
        elif chave > no.chave:
            no.direita = self._inserir(no.direita, chave, valor)
        else:
            raise ValueError(f"Chave repetida: {chave}")
        return self._balancear(no)

    def remover(self, chave):
        self.raiz = self._remover(self.raiz, chave)
        self.tamanho -= 1

    def _remover(self, no, chave):
        if no is None:
            raise KeyError(f"Chave não encontrada: {chave}")
        if chave < no.chave:
            no.esquerda = self._remover(no.esquerda, chave)
        elif chave > no.chave:
            no.direita = self._remover(no.direita, chave)
        else:
            if no.esquerda is None:
                return no.direita
            if no.direita is None:
                return no.esquerda
            suc = no.direita
            while suc.esquerda:
                suc = suc.esquerda
            no.chave, no.valor = suc.chave, suc.valor
            no.direita = self._remover(no.direita, suc.chave)
        return self._balancear(no)

    def buscar(self, chave):
        no = self.raiz
        while no:
            if chave == no.chave:
                return no.valor
            no = no.esquerda if chave < no.chave else no.direita
        return None

    def minimo(self):
        no = self.raiz
        if no is None:
            return None
        while no.esquerda:
            no = no.esquerda
        return no.valor

    def em_ordem(self):
        resultado = []
        self._em_ordem(self.raiz, resultado)
        return resultado

    def _em_ordem(self, no, resultado):
        if no:
            self._em_ordem(no.esquerda, resultado)
            resultado.append(no.valor)
            self._em_ordem(no.direita, resultado)

    def altura(self):
        return self._h(self.raiz)

    def validar(self):
        """Confere ordem de BST, alturas e FB. Retorna a lista de erros encontrados."""
        erros = []

        def visita(no, minimo, maximo):
            if no is None:
                return 0, 0
            if (minimo is not None and no.chave <= minimo) or (maximo is not None and no.chave >= maximo):
                erros.append(f"Ordem de BST violada em {no.chave}")
            he, ne = visita(no.esquerda, minimo, no.chave)
            hd, nd = visita(no.direita, no.chave, maximo)
            if no.altura != 1 + max(he, hd):
                erros.append(f"Altura errada em {no.chave}")
            if abs(hd - he) > 1:
                erros.append(f"FB fora de {{-1, 0, +1}} em {no.chave}")
            return 1 + max(he, hd), 1 + ne + nd

        _, n = visita(self.raiz, None, None)
        if n != self.tamanho:
            erros.append("Tamanho não confere")
        return erros
