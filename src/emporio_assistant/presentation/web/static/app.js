"use strict";

// Página de chat reutilizável: depende só de GET /api/v1/config e POST /api/v1/chat.
// Todo texto entra por textContent; nada do modelo é interpretado como HTML.

const SLOW_AFTER_MS = 8000;
const element = (id) => document.getElementById(id);

const ui = {
  chat: document.querySelector(".chat"),
  messages: element("messages"),
  status: element("status"),
  suggestions: element("suggestions"),
  form: element("composer"),
  input: element("message"),
  send: element("send"),
  restart: element("restart"),
  personas: element("persona-options"),
  hint: element("persona-hint"),
  counter: element("counter"),
};

const state = { config: null, persona: null, conversationId: null, busy: false, generation: 0 };

function create(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Formatação mínima das respostas: parágrafos, listas e **negrito**.
function appendInline(parent, line) {
  line.split(/\*\*(.+?)\*\*/).forEach((part, index) => {
    if (!part) return;
    parent.append(index % 2 ? create("strong", "", part) : document.createTextNode(part));
  });
}

function appendText(parent, text) {
  let list = null;
  for (const line of text.split("\n")) {
    const item = line.match(/^\s*[-*•]\s+(.*)$/);
    if (item) {
      if (!list) parent.append((list = create("ul")));
      const entry = create("li");
      appendInline(entry, item[1]);
      list.append(entry);
    } else if (line.trim()) {
      list = null;
      const paragraph = create("p");
      appendInline(paragraph, line);
      parent.append(paragraph);
    }
  }
}

function sourceLabel({ kind, reference }) {
  const rest = reference.slice(reference.indexOf(":") + 1);
  if (kind === "product") return `produto ${rest}`;
  if (kind === "order") return `pedido ${rest}`;
  const [section, page] = rest.split(":p");
  const name = section === "capa" ? "capa" : `§${section}`;
  return page ? `manual ${name}, p. ${page}` : `manual ${name}`;
}

function addMessage(from, text, { sources = [], handoff = false } = {}) {
  const item = create("li", `message from-${from}`);
  if (from !== "error") {
    item.append(create("span", "author", from === "user" ? "Você" : state.config.assistantName));
  }
  appendText(item, text);
  if (sources.length) {
    item.append(create("div", "sources", `Fontes: ${sources.map(sourceLabel).join("; ")}`));
  }
  if (handoff) {
    item.append(create("div", "handoff", "Sinalizado para atendimento humano (demonstração: ninguém é notificado)."));
  }
  ui.messages.append(item);
  item.scrollIntoView({ block: "nearest" });
}

function setBusy(busy) {
  state.busy = busy;
  ui.send.disabled = busy;
  ui.suggestions.querySelectorAll("button").forEach((button) => (button.disabled = busy));
}

function startConversation() {
  state.generation += 1; // descarta respostas de uma conversa anterior
  state.conversationId = null;
  setBusy(false);
  ui.status.textContent = "";
  ui.messages.replaceChildren();
  addMessage("assistant", state.config.greeting);
  ui.hint.textContent = state.persona.hint;
  ui.suggestions.replaceChildren(
    ...state.persona.suggestions.map((suggestion) => {
      const button = create("button", "", suggestion);
      button.type = "button";
      button.addEventListener("click", () => submit(suggestion));
      return button;
    }),
  );
}

// O clique precisa ser percebido mesmo quando a conversa ainda está vazia.
function restart() {
  if (!state.config) return;
  startConversation();
  ui.input.value = "";
  updateCounter();
  ui.status.textContent = `Nova conversa iniciada com ${state.persona.label}.`;
  ui.chat.classList.remove("restarted");
  void ui.chat.offsetWidth; // permite repetir a animação
  ui.chat.classList.add("restarted");
  ui.input.focus();
}

async function submit(raw) {
  const message = raw.trim();
  if (!message || state.busy || !state.persona) return;
  const generation = state.generation;
  addMessage("user", message);
  ui.input.value = "";
  updateCounter();
  setBusy(true);
  ui.status.textContent = `${state.config.assistantName} está escrevendo…`;
  const slow = setTimeout(() => {
    if (generation === state.generation) {
      ui.status.textContent = "Está demorando mais que o normal. Aguarde só um pouco.";
    }
  }, SLOW_AFTER_MS);

  try {
    const response = await fetch("/api/v1/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, persona: state.persona.key, conversationId: state.conversationId }),
    });
    const body = await response.json();
    if (generation !== state.generation) return;
    if (response.ok) {
      state.conversationId = body.conversationId;
      addMessage("assistant", body.reply, { sources: body.sources, handoff: body.handoffRequired });
    } else {
      addMessage("error", body.message || "Não foi possível enviar a mensagem.");
    }
  } catch {
    if (generation === state.generation) {
      addMessage("error", "Sem resposta do serviço. Confira a conexão e tente de novo.");
    }
  } finally {
    clearTimeout(slow);
    if (generation === state.generation) {
      setBusy(false);
      ui.status.textContent = "";
      ui.input.focus();
    }
  }
}

function updateCounter() {
  const length = ui.input.value.length;
  const limit = state.config.maxMessageLength;
  ui.counter.textContent = length > limit * 0.8 ? `${length}/${limit}` : "";
}

function applyIdentity(config) {
  for (const [name, color] of Object.entries(config.theme)) {
    document.documentElement.style.setProperty(`--${name}`, color);
  }
  document.title = `${config.storeName} — atendimento`;
  element("store-name").textContent = config.storeName;
  element("tagline").textContent = config.tagline;
  element("notice").textContent = config.notice;
  ui.input.maxLength = config.maxMessageLength;
}

function buildPersonas(config) {
  ui.personas.replaceChildren(
    ...config.personas.map((persona, index) => {
      const label = create("label");
      const radio = create("input");
      radio.type = "radio";
      radio.name = "persona";
      radio.value = persona.key;
      radio.checked = index === 0;
      radio.addEventListener("change", () => {
        state.persona = persona;
        startConversation();
      });
      label.append(radio, document.createTextNode(persona.label));
      return label;
    }),
  );
}

async function load() {
  setBusy(true);
  ui.status.textContent = "Carregando…";
  try {
    const response = await fetch("/api/v1/config");
    if (!response.ok) throw new Error("config");
    state.config = await response.json();
  } catch {
    ui.status.textContent = "Não foi possível carregar o atendimento. Recarregue a página em instantes.";
    return;
  }
  applyIdentity(state.config);
  buildPersonas(state.config);
  state.persona = state.config.personas[0];
  startConversation();
}

ui.form.addEventListener("submit", (event) => {
  event.preventDefault();
  submit(ui.input.value);
});
ui.input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    submit(ui.input.value);
  }
});
ui.input.addEventListener("input", () => state.config && updateCounter());
ui.restart.addEventListener("click", restart);

load();
