// Interface do SIGAE WEB. As regras e as estruturas ficam no Python (sigae/), executado
// no navegador com o Pyodide; este arquivo só carrega o Python e desenha a tela.

const RISCOS = {1: "Emergência", 2: "Muito urgente", 3: "Urgente", 4: "Pouco urgente", 5: "Não urgente"};
const COR_RISCO = (r) => `var(--r${r})`;

// --- Ícones
const ICONES = {
  painel: '<rect x="3" y="3" width="7" height="9" rx="2"/><rect x="14" y="3" width="7" height="5" rx="2"/><rect x="14" y="12" width="7" height="9" rx="2"/><rect x="3" y="16" width="7" height="5" rx="2"/>',
  triagem: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="M9 11h6M12 8v6M9 17h6"/>',
  fila: '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1.5"/><circle cx="4.5" cy="12" r="1.5"/><circle cx="4.5" cy="18" r="1.5"/>',
  consultorio: '<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13v2a5 5 0 0 0 10 0v-2"/><circle cx="20" cy="11" r="2"/>',
  medico: '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M19 8v6M16 11h6"/>',
  relogio: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  chamar: '<path d="M3 11v2a1 1 0 0 0 1 1h3l5 4V6L7 10H4a1 1 0 0 0-1 1z"/><path d="M16 9a3 3 0 0 1 0 6M19 6a7 7 0 0 1 0 12"/>',
  exemplo: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
  lixeira: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
  mais: '<path d="M12 5v14M5 12h14"/>',
  lupa: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
  seta: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  ok: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  erro: '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
  ajustar: '<path d="M7 4v16M7 4 4 7M7 4l3 3M17 20V4M17 20l-3-3M17 20l3-3"/>',
  fechar: '<path d="M6 6l12 12M18 6 6 18"/>',
  check: '<path d="m5 12 5 5 9-10"/>',
  desfazer: '<path d="M4 9h11a5 5 0 0 1 0 10H9"/><path d="M8 5 4 9l4 4"/>',
  ampulheta: '<path d="M6 3h12M6 21h12M7 3c0 5 10 5 10 9s-10 4-10 9M17 3c0 5-10 5-10 9s10 4 10 9"/>',
  entrada: '<path d="M10 17l5-5-5-5M15 12H3M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>',
  usuarios: '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0M16 4a4 4 0 0 1 0 8M22 21a7 7 0 0 0-5-6.7"/>',
  cama: '<path d="M3 18V6M3 14h18v4M21 14v-2a3 3 0 0 0-3-3h-7v5"/><circle cx="7" cy="11" r="2"/>',
  alerta: '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
};
const ic = (nome) => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${ICONES[nome] || ""}</svg>`;
function aplicarIcones(raiz = document) {
  raiz.querySelectorAll("i[data-icone]").forEach((el) => { el.innerHTML = ic(el.dataset.icone); });
}

// --- Utilitários
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) =>
  ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const dataHora = (t) => t ? `${t.slice(8, 10)}/${t.slice(5, 7)} ${t.slice(11, 16)}` : "—";
const soHora = (t) => t ? t.slice(11, 16) : "—";
const paraData = (t) => new Date(t.replace(" ", "T"));
const classeSituacao = (s) => "s-" + String(s).toLowerCase().replace(/ /g, "-");
const risco = (r) => `<span class="risco" style="--cor:${COR_RISCO(r)}">${r} · ${RISCOS[r]}</span>`;
const situacao = (s) => `<span class="situacao ${classeSituacao(s)}">${esc(s)}</span>`;

function iniciais(nome) {
  const partes = String(nome).replace(/^(dra?\.?)\s+/i, "").split(/\s+/).filter(Boolean);
  return ((partes[0]?.[0] || "") + (partes.length > 1 ? partes[partes.length - 1][0] : "")).toUpperCase();
}

function duracao(desde) {
  if (!desde) return "—";
  const min = Math.floor((Date.now() - paraData(desde)) / 60000);
  if (min < 0) return "—";
  if (min < 60) return `${min} min`;
  const h = Math.floor(min / 60);
  return h < 48 ? `${h} h ${min % 60} min` : `${Math.floor(h / 24)} dias`;
}

function cronometro(desde) {
  const s = Math.max(0, Math.floor((Date.now() - paraData(desde)) / 1000));
  const p = (n) => String(n).padStart(2, "0");
  return `${p(Math.floor(s / 3600))}:${p(Math.floor(s / 60) % 60)}:${p(s % 60)}`;
}

// --- Python no navegador
const ARQUIVOS_PY = [
  "estruturas/tabela_hash.py", "estruturas/avl.py", "estruturas/rubro_negra.py",
  "sigae/modelos.py", "sigae/sistema.py", "sigae/api.py", "sigae/navegador.py",
];
const CHAVE_DADOS = "sigae-web-dados";
let navegador = null;

function lerDados() {
  try { return localStorage.getItem(CHAVE_DADOS) || ""; } catch { return ""; }
}

function salvarDados(texto) {
  try { localStorage.setItem(CHAVE_DADOS, texto); } catch { /* navegador sem armazenamento local */ }
}

function agoraISO() {
  const d = new Date(), p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}

async function iniciarPython() {
  const pyodide = await loadPyodide();
  for (const arquivo of ARQUIVOS_PY) {
    const resp = await fetch(arquivo, {cache: "no-cache"});
    if (!resp.ok) throw new Error(`Não foi possível carregar ${arquivo} (${resp.status})`);
    pyodide.FS.mkdirTree("/sigae/" + arquivo.split("/").slice(0, -1).join("/"));
    pyodide.FS.writeFile("/sigae/" + arquivo, await resp.text());
  }
  pyodide.runPython("import sys; sys.path.insert(0, '/sigae')");
  const {Navegador} = pyodide.pyimport("sigae.navegador");
  navegador = Navegador(lerDados, salvarDados, agoraISO);
}

async function api(caminho, opcoes = {}) {
  const [rota, query = ""] = caminho.split("?");
  const consulta = Object.fromEntries(new URLSearchParams(query));
  const resposta = navegador.tratar(opcoes.method || "GET", rota, JSON.stringify(opcoes.body || {}), JSON.stringify(consulta));
  const {status, dados} = JSON.parse(resposta);
  if (status >= 400) throw new Error(dados?.erro || `Erro ${status}`);
  return dados;
}
const post = (c, body = {}) => api(c, {method: "POST", body});

function avisar(msg, tipo = "sucesso") {
  const el = document.createElement("div");
  el.className = `aviso ${tipo}`;
  el.innerHTML = `${ic(tipo === "falha" ? "erro" : "ok")}<span>${esc(msg)}</span>`;
  $("#avisos").appendChild(el);
  setTimeout(() => el.remove(), tipo === "falha" ? 6000 : 3500);
}

/** Diálogo de confirmação para operações críticas. Retorna Promise<boolean>. */
function confirmar(titulo, texto, {extra = "", ok = "Confirmar", perigo = false, icone = "info"} = {}) {
  const d = $("#dialogo");
  $("#dialogo-titulo").textContent = titulo;
  $("#dialogo-texto").textContent = texto;
  $("#dialogo-extra").innerHTML = extra;
  $("#dialogo-icone").innerHTML = ic(icone);
  $("#dialogo-icone").className = "dialogo-icone" + (perigo ? " perigo" : "");
  const bOk = $("#dialogo-ok");
  bOk.textContent = ok;
  bOk.className = "btn " + (perigo ? "btn-perigo" : "btn-marinho");
  d.returnValue = "";
  d.showModal();
  return new Promise((res) => d.addEventListener("close", () => res(d.returnValue === "sim"), {once: true}));
}

/** Executa uma operação e mostra sucesso/erro sem perder o que foi digitado. */
async function executar(fn, msgOk) {
  try {
    const r = await fn();
    if (msgOk) avisar(typeof msgOk === "function" ? msgOk(r) : msgOk);
    await atualizar();
    return r;
  } catch (e) {
    avisar(e.message, "falha");
    return null;
  }
}

function tabela(el, cabecalhos, linhas, vazio = "Nenhum registro.") {
  el.innerHTML = `<thead><tr>${cabecalhos.map((h) => `<th>${h}</th>`).join("")}</tr></thead>
    <tbody>${linhas.length ? linhas.join("") :
    `<tr><td colspan="${cabecalhos.length}" class="vazio">${vazio}</td></tr>`}</tbody>`;
}

const vazioBonito = (icone, texto) => `<div class="vazio-bonito">${ic(icone)}<div>${texto}</div></div>`;

/** Monta o seletor de risco em botões coloridos dentro de `el`. */
function seletorRisco(el, nome, valor = 3) {
  el.innerHTML = Object.entries(RISCOS).map(([k, v]) => `
    <label style="--cor:${COR_RISCO(k)}" title="${v}">
      <input type="radio" name="${nome}" value="${k}" ${+k === +valor ? "checked" : ""} required>
      <span><b>${k}</b>${v}</span>
    </label>`).join("");
}

// --- Navegação
const SECOES = {
  painel: ["Visão geral", "Acompanhe o plantão em tempo real."],
  triagem: ["Recepção e triagem", "Registre a chegada e classifique o risco de cada paciente."],
  fila: ["Fila de prioridade", "A ordem em que os pacientes serão chamados e quem os atenderá."],
  consultorios: ["Consultórios", "Atendimentos em curso, produção da equipe e histórico."],
  medicos: ["Corpo clínico", "Médicos cadastrados e sua disponibilidade."],
};
let secaoAtual = "painel";
$$("#menu button").forEach((b) => b.addEventListener("click", () => {
  secaoAtual = b.dataset.secao;
  $$("#menu button").forEach((x) => x.classList.toggle("ativo", x === b));
  $$(".secao").forEach((s) => s.classList.toggle("ativa", s.id === "secao-" + secaoAtual));
  $("#titulo-secao").textContent = SECOES[secaoAtual][0];
  $("#subtitulo-secao").textContent = SECOES[secaoAtual][1];
  window.scrollTo({top: 0});
  atualizar();
}));

$$(".pilulas").forEach((grupo) => grupo.addEventListener("click", (ev) => {
  const b = ev.target.closest("button");
  if (!b) return;
  grupo.dataset.valor = b.dataset.v;
  $$("button", grupo).forEach((x) => x.classList.toggle("ativa", x === b));
  atualizar();
}));

// --- Cabeçalho
async function atualizarCabecalho() {
  try {
    const p = await api("/painel");
    $("#menu-fila").textContent = p.aguardando;
    $("#menu-ativos").textContent = p.atendimentos_em_andamento;
    $("#status-conexao").className = "status-ponto on";
    $("#status-texto").textContent = "Python rodando no navegador";
    return p;
  } catch {
    $("#status-conexao").className = "status-ponto off";
    $("#status-texto").textContent = "Python não carregou";
    return null;
  }
}

// --- Visão geral
async function renderPainel(p) {
  const log = await api("/log");
  const cartoes = [
    ["Aguardando", "ampulheta", "var(--ambar)", "var(--ambar-suave)"],
    ["Em atendimento", "cama", "var(--azul)", "var(--azul-suave)"],
    ["Concluído", "ok", "var(--menta-escura)", "var(--menta-suave)"],
    ["Cancelado", "fechar", "var(--alerta)", "var(--alerta-suave)"],
  ];
  $("#estatisticas").innerHTML = cartoes.map(([k, icone, cor, fundo]) => `
    <div class="estat"><div class="estat-icone" style="--cor:${cor};--fundo:${fundo}">${ic(icone)}</div>
    <div><b>${p.totais[k]}</b><span>${k === "Concluído" ? "Concluídos" : k === "Cancelado" ? "Cancelados" : k}</span></div></div>`).join("");

  const pr = p.proximo, md = p.proximo_medico;
  $("#proximo-par").innerHTML = !pr ? vazioBonito("fila", "Nenhum paciente aguardando no momento.") : `
    <div class="par">
      <div class="pessoa"><span class="avatar paciente" style="--cor:${COR_RISCO(pr.risco)}">${esc(iniciais(pr.nome))}</span>
        <div><strong>${esc(pr.nome)}</strong><small>Paciente #${pr.id} · chegou ${soHora(pr.horario_chegada)}</small>
        <div style="margin-top:6px">${risco(pr.risco)}</div></div></div>
      <div class="seta">${ic("seta")}</div>
      ${md ? `<div class="pessoa"><span class="avatar">${esc(iniciais(md.nome))}</span>
        <div><strong>${esc(md.nome)}</strong><small>Médico #${md.id}</small>
        <small>${md.consultas_concluidas} consulta(s) concluída(s)</small></div></div>`
      : `<div class="pessoa"><span class="avatar" style="background:#cfd9e1">?</span><div><strong>Sem médico livre</strong><small>aguardando liberação</small></div></div>`}
    </div>
    ${md ? "" : `<div class="aviso-sem-medico">${ic("alerta")}Nenhum médico disponível. O paciente permanece na fila.</div>`}
    <p class="regra" style="margin:14px 0 0">${ic("usuarios")}${p.aguardando} paciente(s) aguardando atendimento</p>`;

  const eq = p.medicos;
  const total = eq["Disponível"] + eq["Em atendimento"] + eq["Indisponível"];
  const partes = [["Disponível", "var(--menta)"], ["Em atendimento", "var(--azul)"], ["Indisponível", "#cfd9e1"]];
  $("#equipe-resumo").innerHTML = !total ? vazioBonito("medico", "Nenhum médico cadastrado ainda.") : `
    <div class="barra-equipe">${partes.map(([k, c]) => `<div style="width:${eq[k] / total * 100}%;background:${c}"></div>`).join("")}</div>
    <ul class="legenda-equipe">${partes.map(([k, c]) => `<li><span class="bolinha" style="--cor:${c}"></span>${k}<b>${eq[k]}</b></li>`).join("")}</ul>`;

  $("#linha-tempo").innerHTML = log.length
    ? log.slice(0, 40).map((l) => {
        const m = l.match(/^\[(.+?)\]\s(.*)$/);
        return `<li><time>${m ? esc(m[1].slice(11)) : ""}</time>${esc(m ? m[2] : l)}</li>`;
      }).join("")
    : `<li>Nenhuma operação registrada ainda. Cadastre pacientes ou carregue os dados de exemplo.</li>`;
}

// --- Recepção e triagem
function acoesPaciente(p) {
  const b = [];
  if (p.situacao === "Aguardando")
    b.push(`<button type="button" class="btn btn-ic" title="Reclassificar" data-recl="${p.id}" data-risco="${p.risco}">${ic("ajustar")}</button>`);
  if (p.situacao === "Aguardando" || p.situacao === "Em atendimento")
    b.push(`<button type="button" class="btn btn-ic perigo" title="Cancelar" data-cancp="${p.id}">${ic("fechar")}</button>`);
  return `<div class="acoes-linha">${b.join("")}</div>`;
}

async function renderTriagem() {
  const filtro = $("#filtro-situacao").dataset.valor;
  const lista = await api("/pacientes" + (filtro ? `?situacao=${encodeURIComponent(filtro)}` : ""));
  tabela($("#tab-pacientes"), ["Ordem", "ID", "Paciente", "Chegada", "Risco", "Situação", ""],
    lista.map((p, i) => `<tr><td class="mono">${String(i + 1).padStart(2, "0")}</td><td class="id">#${p.id}</td>
      <td><strong>${esc(p.nome)}</strong>${p.reclassificacoes ? `<br><small style="color:var(--apagado)">reclassificado ${p.reclassificacoes}×</small>` : ""}</td>
      <td class="mono">${dataHora(p.horario_chegada)}</td><td>${risco(p.risco)}</td>
      <td>${situacao(p.situacao)}</td><td>${acoesPaciente(p)}</td></tr>`),
    "Nenhum paciente nesta situação.");
}

// --- Fila de prioridade
async function renderFila() {
  const [fila, escala] = await Promise.all([api("/fila"), api("/medicos-ordem")]);
  $("#lista-fila").innerHTML = fila.length ? fila.map((p, i) => `
    <li class="item-fila" style="--cor:${COR_RISCO(p.risco)}">
      <span class="posicao">${i + 1}º</span>
      <div><strong>${esc(p.nome)}</strong>
        <div class="meta">${risco(p.risco)}<span>${ic("entrada")}chegou ${dataHora(p.horario_chegada)}</span>
        <span>${ic("ampulheta")}aguarda há ${duracao(p.horario_chegada)}</span><span class="id">#${p.id}</span></div></div>
      ${acoesPaciente(p)}
    </li>`).join("") : `<li>${vazioBonito("ok", "Fila vazia. Nenhum paciente aguardando.")}</li>`;

  $("#lista-escala").innerHTML = escala.length ? escala.map((m, i) => `
    <li class="item-escala"><span class="ordem">${i + 1}º</span><span class="avatar">${esc(iniciais(m.nome))}</span>
      <div><strong>${esc(m.nome)}</strong>
      <small>${m.ordem_ultima_atribuicao ? `último paciente: ${m.ordem_ultima_atribuicao}ª chamada, às ${soHora(m.horario_ultima_atribuicao)}` : "ainda não recebeu paciente"}</small></div>
      <span class="numero">${m.consultas_concluidas}<small>concluídas</small></span></li>`).join("")
    : `<li>${vazioBonito("medico", "Nenhum médico disponível.")}</li>`;
}

// --- Consultórios
async function renderConsultorios() {
  const filtro = $("#filtro-atendimento").dataset.valor;
  const [ativos, hist, prod] = await Promise.all([
    api("/atendimentos?situacao=" + encodeURIComponent("Em andamento")),
    api("/atendimentos" + (filtro ? `?situacao=${encodeURIComponent(filtro)}` : "")),
    api("/por-medico"),
  ]);
  $("#consultorios").innerHTML = ativos.length ? ativos.map((a) => `
    <div class="consultorio">
      <div class="consultorio-topo"><div><strong>Atendimento #${a.id}</strong><br><span>iniciado às ${soHora(a.inicio)}</span></div>
        <span class="cronometro" data-inicio="${esc(a.inicio)}">${cronometro(a.inicio)}</span></div>
      <div class="consultorio-corpo">
        <div class="pessoa"><span class="avatar">${esc(iniciais(a.medico))}</span><div><small>Médico #${a.medico_id}</small><strong>${esc(a.medico)}</strong></div></div>
        <div class="pessoa"><span class="avatar paciente" style="--cor:var(--marinho-2)">${esc(iniciais(a.paciente))}</span><div><small>Paciente #${a.paciente_id}</small><strong>${esc(a.paciente)}</strong></div></div>
      </div>
      <div class="consultorio-rodape">
        <button class="btn btn-menta" data-at="${a.id}" data-op="concluir">${ic("check")}Concluir</button>
        <button class="btn btn-contorno" data-at="${a.id}" data-op="desfazer" title="Devolve o paciente à fila">${ic("desfazer")}Desfazer</button>
        <button class="btn btn-ic perigo" data-at="${a.id}" data-op="cancelar" title="Cancelar atendimento">${ic("fechar")}</button>
      </div>
    </div>`).join("")
    : `<div class="cartao" style="grid-column:1/-1;margin:0">${vazioBonito("consultorio", "Nenhum consultório ocupado. Use <b>Chamar próximo</b> para iniciar um atendimento.")}</div>`;

  const max = Math.max(1, ...prod.map((m) => m.concluidas));
  $("#producao").innerHTML = prod.length ? `<div class="producao">${prod.map((m) => `
    <div class="producao-linha"><strong>#${m.id} · ${esc(m.nome)}</strong><b>${m.concluidas}</b>
    <div class="trilho"><div style="width:${m.concluidas / max * 100}%"></div></div></div>`).join("")}</div>`
    : vazioBonito("medico", "Nenhum médico cadastrado.");

  tabela($("#tab-historico"), ["Nº", "Paciente", "Médico", "Início", "Fim", "Situação"],
    hist.map((a) => `<tr><td class="id">#${a.id}</td><td>${esc(a.paciente)}</td><td>${esc(a.medico)}</td>
      <td class="mono">${soHora(a.inicio)}</td><td class="mono">${soHora(a.fim)}</td><td>${situacao(a.situacao)}</td></tr>`),
    "Nenhum atendimento nesta situação.");
}

// --- Corpo clínico
async function renderMedicos() {
  const lista = await api("/medicos");
  $("#cartoes-medicos").innerHTML = lista.length ? lista.map((m) => {
    const ocupado = m.situacao === "Em atendimento";
    const ligado = m.situacao === "Disponível";
    return `<div class="medico">
      <div class="medico-topo"><span class="avatar">${esc(iniciais(m.nome))}</span>
        <div><strong>${esc(m.nome)}</strong><small>#${m.id} · ${esc(m.registro)}</small></div></div>
      <div class="medico-numeros">
        <div><b>${m.consultas_concluidas}</b><span>consultas concluídas</span></div>
        <div><b>${m.ordem_ultima_atribuicao ? soHora(m.horario_ultima_atribuicao) : "—"}</b><span>último paciente</span></div>
      </div>
      <div class="medico-rodape">${situacao(m.situacao)}
        <button type="button" class="interruptor ${ligado ? "ligado" : ""}" data-disp="${m.id}"
          data-valor="${ligado ? "Indisponível" : "Disponível"}" ${ocupado ? "disabled title='Em atendimento: conclua, cancele ou desfaça antes'" : ""}>
          <span class="trilha"></span>${ocupado ? "em consulta" : ligado ? "no plantão" : "fora do plantão"}</button>
      </div></div>`;
  }).join("") : `<div class="cartao" style="grid-column:1/-1">${vazioBonito("medico", "Nenhum médico cadastrado ainda.")}</div>`;
}

// --- Atualização da tela
const renderizadores = {painel: renderPainel, triagem: renderTriagem, fila: renderFila,
  consultorios: renderConsultorios, medicos: renderMedicos};
async function atualizar() {
  const p = await atualizarCabecalho();
  if (!p) return;
  try { await renderizadores[secaoAtual](p); }
  catch (e) { avisar("Falha ao comunicar com o servidor: " + e.message, "falha"); }
}

// --- Formulários
$("#form-paciente").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const f = ev.target, d = Object.fromEntries(new FormData(f));
  const r = await executar(() => post("/pacientes", d), (p) => `${p.nome} registrado(a) com o ID #${p.id}.`);
  if (r) { f.reset(); seletorRisco($(".seletor-risco", f), "risco"); }   // só limpa se deu certo
});

$("#form-medico").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const f = ev.target;
  const r = await executar(() => post("/medicos", Object.fromEntries(new FormData(f))), (m) => `${m.nome} entrou na equipe com o ID #${m.id}.`);
  if (r) f.reset();
});

$("#form-busca-paciente").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const alvo = $("#resultado-busca");
  try {
    const p = await api("/pacientes/" + encodeURIComponent(ev.target.id.value));
    alvo.innerHTML = `<div class="resultado ficha">
      <div class="ficha-topo"><span class="avatar paciente" style="--cor:${COR_RISCO(p.risco)}">${esc(iniciais(p.nome))}</span>
        <div><strong>${esc(p.nome)}</strong>${situacao(p.situacao)}</div><div style="margin-left:auto">${acoesPaciente(p)}</div></div>
      <dl><dt>ID</dt><dd class="id">#${p.id}</dd><dt>Risco</dt><dd>${risco(p.risco)}</dd>
        <dt>Chegada</dt><dd>${dataHora(p.horario_chegada)}</dd><dt>Reclassificações</dt><dd>${p.reclassificacoes}</dd>
        ${p.atendimento ? `<dt>Atendimento</dt><dd>#${p.atendimento.id} com o médico #${p.atendimento.medico_id}, desde ${soHora(p.atendimento.inicio)}</dd>` : ""}
      </dl></div>`;
  } catch (e) { alvo.innerHTML = `<p class="erro-texto">${esc(e.message)}</p>`; }
});

$("#form-busca-medico").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const alvo = $("#resultado-busca-medico");
  try {
    const m = await api("/medicos/" + encodeURIComponent(ev.target.id.value));
    alvo.innerHTML = `<div class="resultado ficha"><div class="ficha-topo"><span class="avatar">${esc(iniciais(m.nome))}</span>
      <div><strong>${esc(m.nome)}</strong>${situacao(m.situacao)}</div></div>
      <dl><dt>ID</dt><dd class="id">#${m.id}</dd><dt>Registro</dt><dd>${esc(m.registro)}</dd>
      <dt>Concluídas</dt><dd>${m.consultas_concluidas}</dd></dl></div>`;
  } catch (e) { alvo.innerHTML = `<p class="erro-texto">${esc(e.message)}</p>`; }
});

// --- Ações dos botões
document.addEventListener("click", async (ev) => {
  const b = ev.target.closest("button");
  if (!b || b.closest("dialog") || b.closest("#menu") || b.closest(".pilulas")) return;

  if (b.dataset.acao === "chamar") {
    return executar(() => post("/chamar"),
      (a) => `Atendimento #${a.id} iniciado: paciente #${a.paciente_id} com o médico #${a.medico_id}.`);
  }
  if (b.dataset.acao === "exemplo") {
    if (await confirmar("Carregar dados de exemplo?", "Todos os dados atuais serão apagados e substituídos por pacientes e médicos fictícios.",
      {ok: "Apagar e carregar", perigo: true, icone: "exemplo"}))
      return executar(() => post("/reiniciar", {exemplo: true}), "Dados de exemplo carregados.");
    return;
  }
  if (b.dataset.acao === "zerar") {
    if (await confirmar("Zerar o sistema?", "Pacientes, médicos e atendimentos serão apagados. Esta ação não pode ser desfeita.",
      {ok: "Apagar tudo", perigo: true, icone: "lixeira"}))
      return executar(() => post("/reiniciar", {}), "Sistema zerado.");
    return;
  }
  if (b.dataset.recl) {
    const id = b.dataset.recl;
    const extra = `<div class="seletor-risco" id="novo-risco"></div>`;
    const promessa = confirmar(`Reclassificar paciente #${id}`, "Escolha a nova classificação. O paciente será reposicionado na fila.",
      {extra, ok: "Reclassificar", icone: "ajustar"});
    seletorRisco($("#novo-risco"), "novo-risco", b.dataset.risco);
    if (await promessa) {
      const novo = $("#novo-risco input:checked").value;
      return executar(() => post(`/pacientes/${id}/reclassificar`, {risco: novo}), `Paciente #${id} reclassificado para ${novo} · ${RISCOS[novo]}.`);
    }
    return;
  }
  if (b.dataset.cancp) {
    const id = b.dataset.cancp;
    if (await confirmar(`Cancelar paciente #${id}?`, "Ele sairá da fila. Se já estiver em atendimento, o atendimento será cancelado sem contar para o médico.",
      {ok: "Cancelar paciente", perigo: true, icone: "fechar"}))
      return executar(() => post(`/pacientes/${id}/cancelar`), `Paciente #${id} cancelado.`);
    return;
  }
  if (b.dataset.disp) {
    const id = b.dataset.disp, v = b.dataset.valor;
    const entrando = v === "Disponível";
    if (await confirmar(entrando ? `Colocar médico #${id} no plantão?` : `Tirar médico #${id} do plantão?`,
      entrando ? "Ele passará a receber pacientes." : "Ele deixará de receber novos pacientes até voltar a ficar disponível.",
      {ok: entrando ? "Tornar disponível" : "Tornar indisponível", icone: "medico"}))
      return executar(() => post(`/medicos/${id}/disponibilidade`, {situacao: v}), `Médico #${id} agora está ${v.toLowerCase()}.`);
    return;
  }
  if (b.dataset.at) {
    const id = b.dataset.at, op = b.dataset.op;
    const textos = {
      concluir: ["Concluir atendimento", "A consulta será contabilizada para o médico, que volta a ficar disponível.", "check", false],
      desfazer: ["Desfazer chamada", "O paciente volta para a fila com a mesma prioridade. O médico é liberado sem contar atendimento.", "desfazer", false],
      cancelar: ["Cancelar atendimento", "O paciente ficará como Cancelado. O médico é liberado sem contar atendimento.", "fechar", true],
    };
    const [titulo, texto, icone, perigo] = textos[op];
    if (await confirmar(`${titulo} #${id}?`, texto, {ok: titulo, icone, perigo}))
      return executar(() => post(`/atendimentos/${id}/${op}`), `${titulo} #${id}: feito.`);
  }
});

// --- Inicialização
aplicarIcones();
seletorRisco($("#form-paciente .seletor-risco"), "risco");
$("#legenda-risco").innerHTML = Object.entries(RISCOS)
  .map(([k, v]) => `<li style="--cor:${COR_RISCO(k)}"><b>${k}</b>${v}</li>`).join("");

function tique() {
  $("#relogio").textContent = new Date().toLocaleTimeString("pt-BR", {hour: "2-digit", minute: "2-digit", second: "2-digit"});
  $$(".cronometro[data-inicio]").forEach((el) => { el.textContent = cronometro(el.dataset.inicio); });
}
tique();
setInterval(tique, 1000);
iniciarPython()
  .then(() => {
    $("#carregando").remove();
    atualizar();
    setInterval(() => { if (!$("#dialogo").open) atualizar(); }, 5000);
  })
  .catch((erro) => {
    $("#carregando-texto").outerHTML = `<p class="falha"><strong>Não foi possível iniciar o sistema.</strong><br>
      ${esc(erro.message)}<br>Verifique a conexão com a internet e recarregue a página.</p>`;
    console.error(erro);
  });
