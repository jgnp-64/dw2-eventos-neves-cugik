document.addEventListener("DOMContentLoaded", () => {
    const root = document.documentElement;
    const $ = (sel, ctx = document) => ctx.querySelector(sel);
    const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));
    const eventList = $("#event-list");
    const createForm = $(".create-panel form");
    const dateInput = $("#data");

    // ------------------------------------------------------------------
    // Avisos (toast): aparecem na tela mesmo com a página rolada
    // ------------------------------------------------------------------
    let toastStack = $(".toast-stack");
    if (!toastStack) {
        toastStack = document.createElement("div");
        toastStack.className = "toast-stack";
        toastStack.setAttribute("aria-live", "polite");
        document.body.appendChild(toastStack);
    }

    function mostrarMensagem(texto, tipo = "info") {
        const p = document.createElement("p");
        p.className = `aviso aviso-${tipo} toast`;
        p.setAttribute("role", tipo === "error" ? "alert" : "status");
        p.textContent = texto;
        toastStack.appendChild(p);
        requestAnimationFrame(() => p.classList.add("is-in"));
        setTimeout(() => {
            p.classList.remove("is-in");
            setTimeout(() => p.remove(), 350);
        }, 5000);
    }

    // mensagem guardada antes de recarregar a página (criação via API)
    try {
        const pendente = sessionStorage.getItem("ea-aviso");
        if (pendente) {
            sessionStorage.removeItem("ea-aviso");
            mostrarMensagem(pendente, "success");
        }
    } catch (_) { /* armazenamento indisponível */ }

    // ------------------------------------------------------------------
    // Menu no celular
    // ------------------------------------------------------------------
    const navToggle = $("[data-nav-toggle]");
    const nav = $("[data-nav]");
    if (navToggle && nav) {
        const fechar = () => { nav.classList.remove("is-open"); navToggle.setAttribute("aria-expanded", "false"); };
        navToggle.addEventListener("click", () => {
            const abrir = !nav.classList.contains("is-open");
            nav.classList.toggle("is-open", abrir);
            navToggle.setAttribute("aria-expanded", String(abrir));
        });
        document.addEventListener("keydown", (e) => { if (e.key === "Escape") fechar(); });
        document.addEventListener("click", (e) => { if (!nav.contains(e.target) && !navToggle.contains(e.target)) fechar(); });
        matchMedia("(min-width: 861px)").addEventListener("change", fechar);
    }

    // ------------------------------------------------------------------
    // Animação de entrada ao rolar (só quando o <head> liberou "js-motion")
    // ------------------------------------------------------------------
    const alvos = $$("[data-reveal]");
    if (root.classList.contains("js-motion") && "IntersectionObserver" in window) {
        alvos.forEach((el, i) => { if (!el.closest(".event-card")) el.style.setProperty("--d", `${Math.min(i, 5) * 70}ms`); });
        $$(".event-card[data-reveal]").forEach((el, i) => el.style.setProperty("--d", `${Math.min(i, 8) * 55}ms`));
        const io = new IntersectionObserver((entradas) => {
            entradas.forEach((en) => {
                if (en.isIntersecting) { en.target.classList.add("is-visible"); io.unobserve(en.target); }
            });
        }, { threshold: 0.08, rootMargin: "0px 0px -6% 0px" });
        alvos.forEach((el) => io.observe(el));
    } else {
        alvos.forEach((el) => el.classList.add("is-visible"));
    }

    // ------------------------------------------------------------------
    // Formulários: estado "enviando" (evita duplo clique)
    // ------------------------------------------------------------------
    $$("form[data-loading-form]").forEach((form) => {
        form.addEventListener("submit", () => {
            setTimeout(() => {
                if (form.dataset.ajax === "1") return; // envio feito por fetch: não trava
                form.classList.add("is-submitting");
                const b = $("button[type=submit]", form);
                if (b) { b.dataset.rotulo = b.innerHTML; b.innerHTML = "Enviando…"; b.disabled = true; }
                const i = $("input[type=submit]", form);
                if (i) { i.dataset.rotulo = i.value; i.value = "Enviando…"; i.disabled = true; }
            }, 0);
        });
    });
    window.addEventListener("pageshow", (e) => {
        if (!e.persisted) return; // voltou pelo histórico: libera os botões
        $$("form.is-submitting").forEach((f) => {
            f.classList.remove("is-submitting");
            const b = $("button[type=submit]", f); if (b && b.dataset.rotulo) { b.innerHTML = b.dataset.rotulo; b.disabled = false; }
            const i = $("input[type=submit]", f); if (i && i.dataset.rotulo) { i.value = i.dataset.rotulo; i.disabled = false; }
        });
    });

    // ------------------------------------------------------------------
    // Prévia da imagem escolhida
    // ------------------------------------------------------------------
    $$("[data-image-input]").forEach((input) => {
        const box = input.closest(".field")?.querySelector("[data-image-preview]");
        const img = box?.querySelector("img");
        if (!box || !img) return;
        let url = null;
        input.addEventListener("change", () => {
            const f = input.files && input.files[0];
            if (url) { URL.revokeObjectURL(url); url = null; }
            if (!f) { box.hidden = true; return; }
            if (f.size > 2 * 1024 * 1024) {
                mostrarMensagem("A imagem deve ter no máximo 2 MB.", "error");
                input.value = ""; box.hidden = true; return;
            }
            url = URL.createObjectURL(f);
            img.src = url;
            box.hidden = false;
        });
    });

    // ------------------------------------------------------------------
    // Cartões: situação (próximo / hoje / encerrado), busca e filtro de período
    // ------------------------------------------------------------------
    const cards = $$("[data-event-card]");
    const hoje = (() => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; })();
    const situacao = (data) => (data === hoje ? "hoje" : data > hoje ? "futuro" : "passado");
    const ROTULOS = { hoje: "Hoje", futuro: "Próximo", passado: "Encerrado" };

    cards.forEach((card) => {
        const s = situacao(card.dataset.eventDate || "");
        card.dataset.status = s;
        const main = $(".event-main", card);
        if (main && !$(".event-tag", main)) {
            const tag = document.createElement("span");
            tag.className = `event-tag event-tag-${s}`;
            tag.textContent = ROTULOS[s];
            main.insertBefore(tag, main.firstChild);
        }
    });

    const busca = $("#event-search");
    const periodo = $("#event-status");
    const feedback = $("#filter-feedback");
    const vazio = $("#filtered-empty");
    const contador = $("[data-visible-count]");

    function aplicarFiltros() {
        if (!cards.length) return;
        const termo = (busca?.value || "").trim().toLowerCase();
        const per = periodo?.value || "todos";
        let visiveis = 0;
        cards.forEach((card) => {
            const s = card.dataset.status;
            const okTermo = !termo || (card.dataset.eventSearch || "").includes(termo);
            const okPer = per === "todos" || (per === "futuros" && s !== "passado") || (per === "passados" && s === "passado");
            const mostrar = okTermo && okPer;
            card.hidden = !mostrar;
            if (mostrar) { visiveis++; card.classList.add("is-visible"); }
        });
        if (contador) contador.textContent = String(visiveis);
        if (vazio) vazio.hidden = visiveis !== 0;
        if (feedback) {
            const filtrando = termo || per !== "todos";
            feedback.textContent = filtrando ? `${visiveis} de ${cards.length} evento(s) exibido(s).` : "";
        }
    }
    $("#apply-filters")?.addEventListener("click", aplicarFiltros);
    busca?.addEventListener("input", aplicarFiltros);
    busca?.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); aplicarFiltros(); } });
    periodo?.addEventListener("change", aplicarFiltros);
    $("#clear-filters")?.addEventListener("click", () => {
        if (busca) busca.value = "";
        if (periodo) periodo.value = "todos";
        aplicarFiltros();
        busca?.focus();
    });

    // ------------------------------------------------------------------
    // 1. Consumo de API Pública Externa (BrasilAPI - Feriados Nacionais)
    // ------------------------------------------------------------------
    const cacheFeriados = {};

    async function buscarFeriadosAno(ano) {
        if (cacheFeriados[ano]) return cacheFeriados[ano];
        try {
            const resp = await fetch(`https://brasilapi.com.br/api/feriados/v1/${ano}`);
            if (!resp.ok) throw new Error(`Erro HTTP ${resp.status} ao consultar BrasilAPI`);
            const lista = await resp.json();
            const mapa = {};
            for (const item of lista) mapa[item.date] = item.name;
            cacheFeriados[ano] = mapa;
            return mapa;
        } catch (erro) {
            console.warn("Não foi possível carregar feriados da API externa:", erro);
            return {};
        }
    }

    async function marcarFeriadosNosCards() {
        const anos = new Set();
        cards.forEach((card) => {
            const d = card.dataset.eventDate;
            if (d && d.length >= 4) anos.add(d.slice(0, 4));
        });
        for (const ano of anos) {
            const feriados = await buscarFeriadosAno(ano);
            cards.forEach((card) => {
                const nomeFeriado = feriados[card.dataset.eventDate];
                const meta = $(".event-meta", card);
                if (nomeFeriado && meta && !$(".feriado-badge", meta)) {
                    const span = document.createElement("span");
                    span.className = "feriado-badge";
                    const b = document.createElement("b");
                    b.textContent = "FERIADO NACIONAL";
                    span.append(b, document.createTextNode(nomeFeriado)); // textContent: sem injeção de HTML
                    meta.appendChild(span);
                }
            });
        }
    }

    if (dateInput) {
        dateInput.addEventListener("change", async () => {
            const valor = dateInput.value;
            if (!valor || valor.length < 4) return;
            const feriados = await buscarFeriadosAno(valor.slice(0, 4));
            if (feriados[valor]) mostrarMensagem(`Atenção: ${valor} é feriado nacional (${feriados[valor]}).`, "warning");
        });
    }
    marcarFeriadosNosCards();

    // ------------------------------------------------------------------
    // 2. Interações Assíncronas com a API REST (/api/eventos)
    // ------------------------------------------------------------------
    async function requisicaoApi(url, opcoes = {}) {
        const resposta = await fetch(url, {
            credentials: "same-origin",
            headers: {
                Accept: "application/json",
                ...(opcoes.body ? { "Content-Type": "application/json" } : {}),
                ...(opcoes.headers || {}),
            },
            ...opcoes,
        });
        let dados = null;
        try { dados = await resposta.json(); } catch (_) { dados = null; }
        if (resposta.status === 401) { window.location.href = "/login"; throw new Error("Sessão expirada. Entre novamente."); }
        if (!resposta.ok) throw new Error((dados && dados.erro) || `Erro inesperado (HTTP ${resposta.status}).`);
        return dados;
    }

    // Criação assíncrona via POST /api/eventos quando não há arquivo de imagem
    if (createForm) {
        createForm.addEventListener("submit", async (e) => {
            const fileInput = $('input[type="file"]', createForm);
            if (fileInput && fileInput.files && fileInput.files.length > 0) return; // com imagem: envio multipart tradicional

            e.preventDefault();
            createForm.dataset.ajax = "1";
            const botao = $("button[type=submit]", createForm);
            const rotulo = botao?.innerHTML;
            if (botao) { botao.disabled = true; botao.textContent = "Enviando…"; }
            const payload = {
                nome: $("#nome", createForm)?.value || "",
                data: $("#data", createForm)?.value || "",
                local: $("#local", createForm)?.value || "",
                vagas: $("#vagas", createForm)?.value || null,
            };
            try {
                const novo = await requisicaoApi("/api/eventos", { method: "POST", body: JSON.stringify(payload) });
                try { sessionStorage.setItem("ea-aviso", `Evento "${novo.nome}" criado!`); } catch (_) { /* ok */ }
                createForm.reset();
                window.location.reload();
            } catch (erro) {
                mostrarMensagem(erro.message, "error");
                if (botao) { botao.disabled = false; botao.innerHTML = rotulo; }
            } finally {
                delete createForm.dataset.ajax;
            }
        });
    }

    function atualizarVagas(form, evento) {
        const card = form.closest("[data-event-card]");
        if (!card || !evento) return;
        $$(".event-meta span", card).forEach((sp) => {
            const rot = $("b", sp)?.textContent;
            if (rot === "INSCRITOS" || rot === "VAGAS") {
                const b = document.createElement("b");
                b.textContent = rot;
                const texto = rot === "VAGAS" && evento.vagas != null ? `${evento.total_inscritos} / ${evento.vagas}` : String(evento.total_inscritos);
                sp.replaceChildren(b, document.createTextNode(texto));
            }
        });
    }

    // Delegação de eventos: inscrição, cancelamento e exclusão
    if (eventList) {
        eventList.addEventListener("submit", async (e) => {
            const form = e.target;
            const action = form.getAttribute("action") || "";
            const botao = $("button", form);

            const matchDelete = action.match(/\/deletar\/(\d+)/);
            if (matchDelete) {
                e.preventDefault();
                const card = form.closest("[data-event-card]");
                const nome = $("h3", card)?.textContent?.trim() || "este evento";
                if (!window.confirm(`Excluir "${nome}"? Essa ação não pode ser desfeita.`)) return;
                try {
                    const res = await requisicaoApi(`/api/eventos/${matchDelete[1]}`, { method: "DELETE" });
                    if (card) {
                        card.classList.add("is-removing");
                        setTimeout(() => {
                            const i = cards.indexOf(card); if (i >= 0) cards.splice(i, 1);
                            card.remove();
                            aplicarFiltros();
                            if (contador && !cards.length) contador.textContent = "0";
                        }, 300);
                    }
                    mostrarMensagem(res.mensagem || "Evento excluído.", "success");
                } catch (erro) { mostrarMensagem(erro.message, "error"); }
                return;
            }

            const matchInscrever = action.match(/\/inscrever\/(\d+)/);
            const matchCancelar = action.match(/\/cancelar-inscricao\/(\d+)/);
            if (matchInscrever || matchCancelar) {
                e.preventDefault();
                const id = (matchInscrever || matchCancelar)[1];
                if (botao) botao.disabled = true;
                try {
                    const res = await requisicaoApi(`/api/eventos/${id}/inscricao`, { method: matchInscrever ? "POST" : "DELETE" });
                    mostrarMensagem(res.mensagem, "success");
                    form.setAttribute("action", matchInscrever ? `/cancelar-inscricao/${id}` : `/inscrever/${id}`);
                    if (botao) botao.innerHTML = matchInscrever ? "Cancelar inscrição" : 'Inscrever-se <span>↗</span>';
                    form.closest("[data-event-card]")?.classList.toggle("is-enrolled", !!matchInscrever);
                    atualizarVagas(form, res.evento);
                } catch (erro) { mostrarMensagem(erro.message, "error"); }
                finally { if (botao) botao.disabled = false; }
            }
        });
    }

    // cartões em que o usuário já está inscrito ganham destaque
    $$("[data-event-card]").forEach((c) => {
        if ($('form[action*="/cancelar-inscricao/"]', c)) c.classList.add("is-enrolled");
    });
});
