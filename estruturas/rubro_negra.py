"""
Árvore Rubro-Negra com chave e valor.

Propriedades:
  1. Todo nó é RUBRO ou NEGRO.
  2. A raiz é NEGRA.
  3. Toda folha NIL é NEGRA.
  4. O pai de um nó RUBRO é NEGRO.
  5. Todo caminho de um nó até as folhas tem a mesma quantidade de nós NEGROS.
"""

RED, BLACK = 0, 1


class No:
    def __init__(self, chave, valor=None):
        self.chave = chave
        self.valor = valor
        self.cor = RED
        self.esq = self.dir = None
        self.pai = None


class ArvoreRubroNegra:
    def __init__(self):
        self.NIL = No(None)
        self.NIL.cor = BLACK
        self.raiz = self.NIL
        self.tamanho = 0

    def __len__(self):
        return self.tamanho

    def _rot_esq(self, x):
        y = x.dir
        x.dir = y.esq
        if y.esq != self.NIL:
            y.esq.pai = x
        y.pai = x.pai
        if x.pai is None:
            self.raiz = y
        elif x == x.pai.esq:
            x.pai.esq = y
        else:
            x.pai.dir = y
        y.esq = x
        x.pai = y

    def _rot_dir(self, x):
        y = x.esq
        x.esq = y.dir
        if y.dir != self.NIL:
            y.dir.pai = x
        y.pai = x.pai
        if x.pai is None:
            self.raiz = y
        elif x == x.pai.dir:
            x.pai.dir = y
        else:
            x.pai.esq = y
        y.dir = x
        x.pai = y

    def inserir(self, chave, valor=None):
        novo = No(chave, valor)
        novo.esq = novo.dir = self.NIL
        pai, atual = None, self.raiz
        while atual != self.NIL:
            pai = atual
            if chave == atual.chave:
                raise ValueError(f"Chave repetida: {chave}")
            atual = atual.esq if chave < atual.chave else atual.dir
        novo.pai = pai
        if pai is None:
            self.raiz = novo
        elif chave < pai.chave:
            pai.esq = novo
        else:
            pai.dir = novo
        self.tamanho += 1
        self._corrigir_insercao(novo)

    def _corrigir_insercao(self, z):
        while z.pai and z.pai.cor == RED:
            avo = z.pai.pai
            if z.pai == avo.esq:
                tio = avo.dir
                if tio.cor == RED:                      # caso 1: recolore e sobe
                    z.pai.cor = tio.cor = BLACK
                    avo.cor = RED
                    z = avo
                else:
                    if z == z.pai.dir:                  # caso 2: zig-zag vira linha reta
                        z = z.pai
                        self._rot_esq(z)
                    z.pai.cor = BLACK                   # caso 3: rotação no avô
                    avo.cor = RED
                    self._rot_dir(avo)
            else:
                tio = avo.esq
                if tio.cor == RED:
                    z.pai.cor = tio.cor = BLACK
                    avo.cor = RED
                    z = avo
                else:
                    if z == z.pai.esq:
                        z = z.pai
                        self._rot_dir(z)
                    z.pai.cor = BLACK
                    avo.cor = RED
                    self._rot_esq(avo)
        self.raiz.cor = BLACK

    def _buscar_no(self, chave):
        atual = self.raiz
        while atual != self.NIL:
            if chave == atual.chave:
                return atual
            atual = atual.esq if chave < atual.chave else atual.dir
        return None

    def buscar(self, chave):
        no = self._buscar_no(chave)
        return no.valor if no else None

    def em_ordem(self):
        resultado = []

        def visitar(no):
            if no != self.NIL:
                visitar(no.esq)
                resultado.append(no.valor)
                visitar(no.dir)

        visitar(self.raiz)
        return resultado

    def altura(self):
        def h(no):
            return 0 if no == self.NIL else 1 + max(h(no.esq), h(no.dir))
        return h(self.raiz)

    def remover(self, chave):
        z = self._buscar_no(chave)
        if z is None:
            raise KeyError(f"Chave não encontrada: {chave}")
        y = z
        cor_original = y.cor
        if z.esq == self.NIL:
            x = z.dir
            self._transplantar(z, z.dir)
        elif z.dir == self.NIL:
            x = z.esq
            self._transplantar(z, z.esq)
        else:
            y = z.dir
            while y.esq != self.NIL:
                y = y.esq
            cor_original = y.cor
            x = y.dir
            if y.pai == z:
                x.pai = y
            else:
                self._transplantar(y, y.dir)
                y.dir = z.dir
                y.dir.pai = y
            self._transplantar(z, y)
            y.esq = z.esq
            y.esq.pai = y
            y.cor = z.cor
        self.tamanho -= 1
        if cor_original == BLACK:
            self._corrigir_remocao(x)

    def _transplantar(self, u, v):
        if u.pai is None:
            self.raiz = v
        elif u == u.pai.esq:
            u.pai.esq = v
        else:
            u.pai.dir = v
        v.pai = u.pai

    def _corrigir_remocao(self, x):
        # x carrega um negro extra; os casos dependem da cor do irmão (w) e dos filhos dele
        while x != self.raiz and x.cor == BLACK:
            if x == x.pai.esq:
                w = x.pai.dir
                if w.cor == RED:
                    w.cor = BLACK
                    x.pai.cor = RED
                    self._rot_esq(x.pai)
                    w = x.pai.dir
                if w.esq.cor == BLACK and w.dir.cor == BLACK:
                    w.cor = RED
                    x = x.pai
                else:
                    if w.dir.cor == BLACK:
                        w.esq.cor = BLACK
                        w.cor = RED
                        self._rot_dir(w)
                        w = x.pai.dir
                    w.cor = x.pai.cor
                    x.pai.cor = BLACK
                    w.dir.cor = BLACK
                    self._rot_esq(x.pai)
                    x = self.raiz
            else:
                w = x.pai.esq
                if w.cor == RED:
                    w.cor = BLACK
                    x.pai.cor = RED
                    self._rot_dir(x.pai)
                    w = x.pai.esq
                if w.dir.cor == BLACK and w.esq.cor == BLACK:
                    w.cor = RED
                    x = x.pai
                else:
                    if w.esq.cor == BLACK:
                        w.dir.cor = BLACK
                        w.cor = RED
                        self._rot_esq(w)
                        w = x.pai.esq
                    w.cor = x.pai.cor
                    x.pai.cor = BLACK
                    w.esq.cor = BLACK
                    self._rot_dir(x.pai)
                    x = self.raiz
        x.cor = BLACK

    def validar(self):
        """Confere ordem de BST, ponteiros PAI e as 5 propriedades. Retorna a lista de erros."""
        erros = []
        if self.raiz.cor != BLACK:
            erros.append("Propriedade 2: raiz não é negra")

        def visita(no, minimo, maximo):
            if no == self.NIL:
                return 1, 0
            if (minimo is not None and no.chave <= minimo) or (maximo is not None and no.chave >= maximo):
                erros.append(f"Ordem de BST violada em {no.chave}")
            if no.cor == RED and (no.esq.cor == RED or no.dir.cor == RED):
                erros.append(f"Propriedade 4: dois rubros seguidos em {no.chave}")
            for filho in (no.esq, no.dir):
                if filho != self.NIL and filho.pai != no:
                    erros.append(f"Ponteiro pai errado em {filho.chave}")
            he, ne = visita(no.esq, minimo, no.chave)
            hd, nd = visita(no.dir, no.chave, maximo)
            if he != hd:
                erros.append(f"Propriedade 5: altura negra diferente em {no.chave}")
            return he + (1 if no.cor == BLACK else 0), 1 + ne + nd

        _, n = visita(self.raiz, None, None)
        if n != self.tamanho:
            erros.append("Tamanho não confere")
        return erros
