# SIGAE WEB — Relatório de Decisões e Análise de Complexidade

**Disciplina:** Estrutura de Dados Avançados — Engenharia de Software — Universidade de Vassouras

**Autora:** Raphaela Corrêa Cavalcanti · Matrícula 202523734 · trabalho individual

> O SIGAE é uma simulação exclusivamente acadêmica, sem finalidade assistencial ou clínica. Todos os dados são fictícios.

---

## 1. Resumo da solução

O sistema usa **três estruturas**, todas vistas em aula e com implementação própria:

| Estrutura | Arquivo | Para que serve |
|---|---|---|
| **Tabela Hash** com encadeamento | `estruturas/tabela_hash.py` | Encontrar qualquer registro **pelo ID** |
| **Árvore Rubro-Negra** | `estruturas/rubro_negra.py` | Guardar todos os pacientes em **ordem de chegada** |
| **Árvore AVL** | `estruturas/avl.py` | Filas em que sai sempre o **menor primeiro** (pacientes e médicos) |

| Necessidade do enunciado | Estrutura | Chave | O que a estrutura guarda |
|---|---|---|---|
| Busca por identificador | Tabela Hash | `id` | Todos os pacientes, médicos e atendimentos |
| Organização por chegada | Rubro-Negra `chegada` | `(horario_chegada, id)` | Todos os pacientes (o histórico completo) |
| Prioridade dos pacientes | AVL `fila` | `(risco, horario_chegada, id)` | Só quem está `Aguardando` |
| Distribuição de médicos | AVL `medicos_livres` | `(consultas_concluidas, ordem_ultima_chamada, id)` | Só médicos `Disponíveis` |

**Por que cada árvore no seu lugar?** As duas são árvores de busca balanceadas, com O(log n) garantido. A diferença está no perfil de operações:
- o índice de **chegada** recebe uma inserção por paciente e quase só é percorrido. A Rubro-Negra é **menos rígida** no balanceamento: muitas inserções se resolvem só recolorindo os nós, sem rotação;
- as **filas** (pacientes e médicos) removem e reinserem o tempo todo: a cada chamada, reclassificação, cancelamento ou conclusão. A AVL é **mais baixa** (altura ~1,44·log n contra ~2·log n da Rubro-Negra), então cada busca do mínimo e cada remoção percorre um caminho mais curto. A remoção da AVL também é mais simples (os mesmos 4 casos de rotação da inserção).

A classe AVL foi escrita uma vez e é usada duas vezes, só com chaves diferentes.

### A ideia que faz as árvores servirem para tudo: chave em tupla

O Python compara tuplas **item por item, da esquerda para a direita**. Por isso, a própria chave já carrega a regra de desempate:

```
(1, "10:45", 2)  <  (3, "10:00", 3)   → risco 1 vem antes de risco 3
(3, "10:00", 3)  <  (3, "10:00", 4)   → mesmo risco e horário: menor ID primeiro
```

Duas operações das árvores bastam para todas as necessidades:

- **`minimo()`**, o nó mais à esquerda, entrega o próximo paciente e o médico que vai recebê-lo;
- **`em_ordem()`**, o percurso em-ordem, entrega a lista completa já ordenada: os pacientes em ordem de chegada (Rubro-Negra), a fila na ordem de chamada e a escala dos médicos (AVL).

O ID no fim da chave a torna **única**, já que dois pacientes nunca têm o mesmo ID. As duas árvores recusam chaves repetidas, então nenhum registro pode entrar duas vezes.

---

## 2. Decisões por necessidade

### 2.1 Busca por identificador → Tabela Hash

**Operação predominante:** buscar por ID, que acontece em praticamente toda ação do sistema (reclassificar, cancelar, concluir, buscar).

**Como funciona:**
- o ID vai para o balde `ID % m`, sendo `m` um número **primo**;
- se dois IDs caem no mesmo balde (uma **colisão**), os dois ficam guardados na lista daquele balde. Isso é o encadeamento;
- quando a tabela fica 75% cheia, ela cresce para um primo próximo do dobro e redistribui os itens.

| Operação | Caso médio | Pior caso |
|---|---|---|
| inserir, buscar, remover | **O(1)** | O(n), quando todas as chaves caem no mesmo balde |
| crescer a tabela | O(n), mas raro: em média continua O(1) por inserção | |

**Por que `ID % m` funciona tão bem aqui:** os IDs são gerados em sequência (1, 2, 3...), e IDs seguidos caem em baldes seguidos. Até a tabela encher, **nenhum balde recebe dois IDs**. No teste com 10.000 IDs, o maior balde teve **1 item**.

**Custo de manutenção:** de vez em quando a tabela cresce. A tabela usa um pouco de memória extra, porque sempre há baldes vazios.

**Alternativas rejeitadas:**
- **BST comum:** os IDs chegam em ordem crescente, que é o pior caso da BST. Ela vira uma lista e a busca passa a O(n). No caso adverso de `testes.py`, com 1000 IDs em ordem, a altura chegou a 1000.
- **AVL por ID:** funcionaria em O(log n). Mas a busca por ID não precisa de ordem, e a hash faz o mesmo em O(1).

### 2.2 Organização por chegada → Árvore Rubro-Negra com chave (horário, ID)

**Operações predominantes:** inserir cada paciente cadastrado, inclusive **fora de ordem cronológica** (quando a recepção registra uma chegada anterior), e listar todos em ordem de chegada. Esse índice guarda o **histórico completo**: pacientes cancelados ou concluídos continuam nele.

**Como funciona** (igual ao slide da aula):
- o paciente desce como numa ABB e entra como nó **RUBRO**;
- se o pai também for rubro (dois rubros seguidos), a correção olha o **tio**:
  - **Caso 1**, tio rubro: recolore pai, tio e avô, e sobe;
  - **Casos 2 e 3**, tio negro: uma ou duas rotações, e termina;
- no fim, a raiz é pintada de negro.

As 5 propriedades (nó rubro ou negro, raiz negra, folhas NIL negras, pai de rubro é negro, mesma altura negra em todos os caminhos) garantem altura ≤ 2·log₂(n+1).

| Operação | Pior caso |
|---|---|
| inserir, remover, buscar | **O(log n)** |
| listar em ordem de chegada | O(n) |

**Custo de manutenção:** cada nó guarda 1 cor e o ponteiro para o pai. Por inserção, no máximo 2 rotações; o resto é recoloração, que é barata.

**Tratamento de empates:** quando dois pacientes chegam no mesmo horário, o ID decide a ordem.

**Remoção:** a classe tem remoção completa, porque o enunciado pede uma estrutura que **suporte** remoções. No SIGAE, porém, ninguém sai do histórico de chegada: cancelar ou concluir só muda a situação do paciente.

**Alternativas rejeitadas:**
- **Lista ou fila simples:** só funciona se todos chegarem em ordem. Inserir fora de ordem exige percorrer a lista até achar a posição, o que custa O(n).
- **BST comum:** os pacientes normalmente chegam em ordem crescente de horário, que é o pior caso da BST. Ela degenera em lista: no caso adverso de `testes.py`, a altura chegou a 1000, contra 17 da Rubro-Negra.
- **AVL:** também daria O(log n), e as duas fariam bem esse trabalho. A Rubro-Negra foi preferida porque o balanceamento dela é menos rígido: muitas inserções se resolvem só recolorindo, sem rotação. A vantagem da AVL (ser mais baixa e buscar mais rápido) não ajuda um índice que é percorrido inteiro e quase nunca recebe buscas.

### 2.3 Prioridade dos pacientes → AVL com chave (risco, horário, ID)

**Operações predominantes:**
- pegar e retirar o paciente mais prioritário, a cada chamada;
- inserir um paciente novo;
- **reclassificar** alguém que está no meio da fila;
- **cancelar** alguém que está no meio da fila.

**Como funciona:**
- **Chamar:** `minimo()` pega o paciente e `remover(chave)` o retira da árvore.
- **Reclassificar:** remove com a chave antiga, muda o risco e insere com a chave nova.
- **Cancelar:** `remover(chave)`.
- **Mostrar a fila:** `em_ordem()`.

| Operação | Pior caso |
|---|---|
| chamar o próximo | **O(log n)** |
| cadastrar, reclassificar, cancelar | **O(log n)** |
| mostrar a fila na ordem de chamada | O(n) |

**Tratamento de empates:** a chave aplica exatamente a regra do enunciado. Primeiro vale o **risco**; se empatar, o **menor horário de chegada**; se empatar de novo, o **menor ID**.

**Alternativas rejeitadas:**
- **Rubro-Negra:** também daria O(log n), mas a fila remove e reinsere o tempo todo. A AVL é mais baixa, então cada busca do mínimo e cada remoção percorre um caminho mais curto, e a remoção dela é mais simples.
- **Heap binário:** é ótimo para pegar o mínimo, mas só enxerga a raiz. Para reclassificar ou cancelar alguém **no meio** da fila, ele teria que procurar a pessoa no vetor em O(n), ou manter uma estrutura extra só para guardar as posições. Mostrar a fila em ordem também exigiria ordenar uma cópia, em O(n log n). A AVL faz tudo isso em O(log n), sem estrutura extra, e entrega a fila em ordem em O(n).
- **Lista ordenada:** inserir e reclassificar custam O(n), porque é preciso percorrer a lista para achar e para reposicionar o paciente.
- **Cinco filas, uma por risco:** os pacientes podem chegar fora de ordem, então cada fila precisaria de inserção ordenada, em O(n). Reclassificar e cancelar também exigiriam busca linear.

### 2.4 Distribuição de médicos → AVL com chave (consultas concluídas, ordem da última chamada, ID)

**Regra do enunciado:** recebe o paciente o médico disponível com **menos consultas concluídas**. No empate, recebe quem está **há mais tempo sem paciente**. Se o empate continuar, recebe o **menor ID**.

**Como funciona:**
- A árvore guarda **só os médicos disponíveis**, então um médico ocupado **não pode** ser escalado.
- **Chamar:** `minimo()` escolhe o médico e `remover` o tira da árvore enquanto ele atende.
- **Concluir:** o contador aumenta e o médico volta para a árvore com a chave nova.
- **Cancelar ou desfazer:** o médico volta **sem** aumentar o contador.
- **Indisponível:** o médico sai da árvore. Se ele estiver em atendimento, a mudança é recusada.

**"Há mais tempo sem paciente"** é medido por um contador que aumenta a cada chamada. O valor 0 significa que o médico nunca recebeu paciente. O contador é usado no lugar do relógio porque duas chamadas no mesmo segundo empatariam no horário, e o contador nunca empata.

| Operação | Pior caso |
|---|---|
| escolher o médico | **O(log m)** |
| devolver, tirar ou colocar médico | **O(log m)** |

**Alternativas rejeitadas:**
- **Percorrer todos os médicos a cada chamada:** custa O(m) e repete a comparação dos 3 critérios a cada vez.
- **Heap:** pelo mesmo motivo do item 2.3. Como a AVL já estava pronta e testada, reutilizá-la evita uma segunda estrutura.

---

## 3. A regra que garante consistência

> **Antes de mudar um campo que faz parte da chave, tire o objeto da árvore. Depois de mudar, coloque de volta.**

É assim que reclassificar não cria um paciente duplicado e concluir não deixa um médico órfão. Exemplo, em `reclassificar_paciente`:

```python
self.fila.remover(p.chave_prioridade())     # 1) tira com a chave antiga
p.risco = novo                               # 2) muda o risco
self.fila.inserir(p.chave_prioridade(), p)  # 3) coloca de volta com a chave nova
```

Além disso, a hash e as árvores guardam **o mesmo objeto** em memória. Quando a situação de um paciente muda, a mudança aparece em todos eles ao mesmo tempo.

A função `verificar_consistencia()` é chamada pelos testes depois de cada cenário. Ela confere:
- a Rubro-Negra: ordem de BST, ponteiros PAI e **as 5 propriedades**;
- as 2 AVLs: ordem de BST, altura de cada nó e **FB entre −1 e +1 em todos os nós**;
- se a fila tem **exatamente** os pacientes aguardando;
- se a árvore de médicos tem **exatamente** os médicos disponíveis;
- se todo paciente ou médico em atendimento tem um vínculo válido, e se nenhum médico atende duas pessoas ao mesmo tempo;
- se o contador de cada médico é igual ao número de consultas concluídas por ele.

---

## 4. Regras de negócio e onde estão no código (`sigae/sistema.py`)

| Regra do enunciado | Implementação |
|---|---|
| ID único e automático | Contadores `_prox_paciente`, `_prox_medico` e `_prox_atendimento`, que só aumentam |
| Risco prevalece; empate por horário, depois por ID | Chave `(risco, horario, id)` em `Paciente.chave_prioridade()` |
| Reclassificar sem duplicar | Regra "tira, muda, coloca" |
| Médico com menos consultas; empate por tempo sem paciente, depois por ID | Chave em `Medico.chave_distribuicao()` |
| Médico ocupado não é escalado | Ele fica fora da AVL `medicos_livres` enquanto atende |
| Contador sobe só na conclusão | `concluir_atendimento`, o único lugar com `consultas_concluidas += 1` |
| Sem médico livre, o paciente fica na fila | `chamar_proximo` confere os médicos **antes** de tirar o paciente |
| Disponibilidade respeita consultas em andamento | `alterar_disponibilidade` recusa a mudança se o médico estiver em atendimento |
| Desfazer chamada | O paciente volta com a mesma chave (mesma posição) e o médico volta como estava antes |
| Confirmação de operações críticas | Janela de confirmação na interface |
| Validação sem perda de dados | Mensagens de erro claras, formulário mantido e dados salvos no navegador após cada alteração |

---

## 5. Complexidade de cada operação do sistema

n = número de pacientes, m = número de médicos.

| Operação | Estruturas usadas | Custo |
|---|---|---|
| Cadastrar paciente | Hash + Rubro-Negra chegada + AVL fila | O(log n) |
| Buscar por ID | Hash | O(1) |
| Reclassificar | Hash + AVL fila (remove e insere) | O(log n) |
| Cancelar paciente | Hash + AVL fila | O(log n) |
| Listar por chegada | Rubro-Negra chegada, em-ordem | O(n) |
| Mostrar a fila | AVL fila, em-ordem | O(n) |
| Chamar próximo | AVL fila + AVL médicos + Hash | O(log n + log m) |
| Concluir, cancelar ou desfazer | Hash + AVL médicos (+ AVL fila no desfazer) | O(log m), ou O(log n + log m) no desfazer |
| Cadastrar médico | Hash + AVL médicos (+ checagem de registro repetido) | O(m) |
| Alterar disponibilidade | Hash + AVL médicos | O(log m) |

---

## 6. Casos adversos (item 7)

Os casos adversos estão na classe `TestCasosAdversos`, em `testes.py`, e rodam junto com os outros testes. Cada um usa uma entrada que provoca o pior caso de uma estrutura:

| Caso | Entrada adversa | Comportamento observado |
|---|---|---|
| Chegadas em ordem | 1000 chaves sempre crescentes | BST comum: altura **1000** (virou lista). AVL: altura **10**. Rubro-Negra: altura **17**. As duas árvores escolhidas continuam O(log n). |
| Colisões na hash | 50 chaves múltiplas de m, sem deixar a tabela crescer | Todas caem no **mesmo balde** (pior caso, O(n)), mas busca e remoção continuam corretas. Com IDs sequenciais (o uso real), cada balde tem no máximo 1 item. |
| Muitas atualizações | 2000 reclassificações seguidas em 300 pacientes | A fila continua com exatamente 300 pacientes, sem duplicados, e a verificação de consistência passa. |

---

## 7. Testes (item 7)

São **30 testes automatizados**, todos no arquivo `testes.py`. Eles rodam com `python testes.py`. A saída está em `evidencias/resultado_testes.txt`.

| Teste exigido pelo enunciado | Onde está |
|---|---|
| Pacientes fora de ordem cronológica e prioridades repetidas | `T1_OrdemDeChamada` |
| Três médicos com o mesmo total e todos os desempates | `T2_DesempateDeMedicos` |
| Chamadas simultâneas, conclusões, médicos indisponíveis e carga | `T3_ChamadasSimultaneasECarga` (vários atendimentos ao mesmo tempo) |
| Busca, cancelamento e reclassificação após várias atualizações | `T4_BuscaCancelamentoReclassificacao` (300 reclassificações) |
| Caso adverso | `TestCasosAdversos` (seção 6) |
| As estruturas funcionam sozinhas | `TestTabelaHash`, `TestAVL` e `TestRubroNegra` |
| Dados não se perdem ao recarregar a página | `T5_Persistencia` |
| Tela recebe mensagens de erro sem criar registros | `TestAPI` |

---

## 8. Como a aplicação é executada (item 6)

A aplicação é acessada por um **link do GitHub Pages**, sem servidor e sem instalar nada:

1. a página carrega o **Pyodide**, o interpretador Python compilado para rodar no navegador;
2. o `app.js` baixa os arquivos `.py` do repositório e cria um objeto de `sigae/navegador.py`, que lê e grava os dados no navegador;
3. cada ação da tela vira uma chamada como `("POST", "/chamar")`, que `sigae/api.py` encaminha para o método certo de `SistemaSIGAE`.

Os dados ficam salvos no navegador de quem acessa (`localStorage`). Na primeira visita, o sistema abre com dados de exemplo fictícios.

Os mesmos arquivos também rodam **no computador**, com Python instalado (e internet, para carregar o Pyodide):

- **a aplicação, no Windows:** dois cliques em `iniciar.bat`, que abre http://localhost:8000 no navegador;
- **a aplicação, em qualquer sistema:** `python -m http.server 8000` na pasta do projeto, e abrir http://localhost:8000;
- **os testes:** `python testes.py`.

## 9. Recursos auxiliares da linguagem (item 6)

O enunciado permite usar recursos da linguagem, desde que a função e os limites de cada um sejam explicados:

| Recurso | Função | Limite |
|---|---|---|
| `list` do Python | Vetor de baldes da hash e lista de itens dentro de cada balde | A lógica de hash, colisão e crescimento é implementação própria |
| Tuplas | Chaves compostas, comparadas item por item | Só formam a chave; não guardam dados |
| Pyodide | Executa o Python do projeto dentro do navegador, no GitHub Pages | Só executa o código; não fornece nenhuma estrutura de dados ao sistema |
| `json` | Salva os dados no navegador para não perdê-los | Ao carregar, as estruturas são **reconstruídas** com as classes do projeto |

A solução **não usa** `dict`, `heapq`, `bisect` nem bibliotecas de árvore como estrutura do sistema. A BST sem balanceamento que aparece em `testes.py` **não é usada** pelo sistema. Ela existe apenas para demonstrar por que essa alternativa foi rejeitada.
