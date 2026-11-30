# SIGAE WEB

Sistema Inteligente de Gerenciamento de Atendimentos de Emergência: cadastro e triagem de pacientes, fila por classificação de risco e distribuição automática entre médicos clínicos.

Trabalho final da disciplina **Estrutura de Dados Avançados** (Engenharia de Software, Universidade de Vassouras).

**Acesse:** https://raphacorrea35.github.io/sigae-web/

> Simulação acadêmica, sem finalidade assistencial ou clínica. Todos os dados são fictícios.

## Estruturas de dados

Todas as estruturas têm implementação própria, sem `dict`, `heapq` ou bibliotecas de árvore.

| Necessidade | Estrutura | Chave |
|---|---|---|
| Busca por identificador | Tabela Hash com encadeamento (`id % m`, m primo) | `id` |
| Organização por chegada | Árvore Rubro-Negra | `(horário de chegada, id)` |
| Prioridade dos pacientes | Árvore AVL | `(risco, horário de chegada, id)` |
| Distribuição de médicos | Árvore AVL | `(consultas concluídas, última chamada, id)` |

A justificativa de cada escolha, as alternativas descartadas e a análise de complexidade estão no [relatório](RELATORIO.md).

## Tecnologias

- **Python 3** nas estruturas de dados e nas regras de negócio
- **HTML, CSS e JavaScript**, sem frameworks, na interface
- **[Pyodide](https://pyodide.org)** para executar o Python no navegador. Assim o sistema funciona no GitHub Pages, sem servidor.

Os dados ficam salvos no navegador de quem acessa. Na primeira visita, o sistema abre com dados de exemplo.

## Como executar

Pelo link acima, sem instalar nada.

Para rodar no computador, é preciso ter o Python 3.10 ou mais recente e conexão com a internet (para carregar o Pyodide):

- **Windows:** execute o `iniciar.bat`.
- **Qualquer sistema:** na pasta do projeto, rode o comando abaixo e abra http://localhost:8000.

```bash
python -m http.server 8000
```

## Testes

São 30 testes automatizados, que cobrem as estruturas, os casos adversos e os testes obrigatórios do enunciado.

Para executá-los, rode na pasta do projeto (é preciso ter Python 3.10 ou mais recente):

```bash
python testes.py
```

A saída da última execução está em [`evidencias/resultado_testes.txt`](evidencias/resultado_testes.txt).

## Estrutura do projeto

```
├── index.html            página
├── app.js                interface: carrega o Python e responde às ações
├── style.css             estilos
├── estruturas/
│   ├── tabela_hash.py
│   ├── rubro_negra.py
│   └── avl.py
├── sigae/
│   ├── modelos.py        Paciente, Médico e Atendimento
│   ├── sistema.py        regras de negócio
│   ├── api.py            encaminha as ações da interface para as regras
│   └── navegador.py      integração com a página e com o armazenamento local
├── testes.py
├── iniciar.bat
├── RELATORIO.md          decisões de projeto e complexidade
└── evidencias/           saída dos testes e capturas de tela
```

## Autora

Raphaela Corrêa Cavalcanti · Matrícula 202523734
