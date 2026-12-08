document.addEventListener("DOMContentLoaded", () => {
    const flashStack = document.querySelector(".flash-stack");
    const eventList = document.getElementById("event-list");
    const createForm = document.querySelector(".create-panel form");
    const dateInput = document.getElementById("data");

    function mostrarMensagem(texto, tipo = "info") {
        if (!flashStack) return;
        const p = document.createElement("p");
        p.className = `aviso aviso-${tipo}`;
        p.textContent = texto;
        flashStack.prepend(p);
        setTimeout(() => p.remove(), 5000);
    }

    // ------------------------------------------------------------------
    // 1. Consumo de API Pública Externa (BrasilAPI - Feriados Nacionais)
    // ------------------------------------------------------------------
    const cacheFeriados = {};

    async function buscarFeriadosAno(ano) {
        if (cacheFeriados[ano]) return cacheFeriados[ano];
        try {
            const resp = await fetch(`https://brasilapi.com.br/api/feriados/v1/${ano}`);
            if (!resp.ok) {
                throw new Error(`Erro HTTP ${resp.status} ao consultar BrasilAPI`);
            }
            const lista = await resp.json();
            const mapa = {};
            for (const item of lista) {
                mapa[item.date] = item.name;
            }
            cacheFeriados[ano] = mapa;
            return mapa;
        } catch (erro) {
            console.warn("Não foi possível carregar feriados da API externa:", erro);
            return {};
        }
    }

    async function marcarFeriadosNosCards() {
        const cards = document.querySelectorAll("[data-event-card]");
        const anos = new Set();
        cards.forEach((card) => {
            const d = card.dataset.eventDate;
            if (d && d.length >= 4) anos.add(d.slice(0, 4));
        });

        for (const ano of anos) {
            const feriados = await buscarFeriadosAno(ano);
            cards.forEach((card) => {
                const dataEvento = card.dataset.eventDate;
                const nomeFeriado = feriados[dataEvento];
                const meta = card.querySelector(".event-meta");
                if (nomeFeriado && meta && !meta.querySelector(".feriado-badge")) {
                    const span = document.createElement("span");
                    span.className = "feriado-badge";
                    span.innerHTML = `<b>FERIADO NACIONAL</b>${nomeFeriado}`;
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
            if (feriados[valor]) {
                mostrarMensagem(
                    `Atenção: ${valor} é feriado nacional (${feriados[valor]}).`,
                    "warning"
                );
            }
        });
    }

    marcarFeriadosNosCards();

    // ------------------------------------------------------------------
    // 2. Interações Assíncronas com a API REST (/api/eventos)
    // ------------------------------------------------------------------
    async function requisicaoApi(url, opcoes = {}) {
        const resposta = await fetch(url, {
            headers: {
                Accept: "application/json",
                ...(opcoes.body ? { "Content-Type": "application/json" } : {}),
                ...(opcoes.headers || {}),
            },
            ...opcoes,
        });

        let dados = null;
        try {
            dados = await resposta.json();
        } catch (_) {
            dados = null;
        }

        if (!resposta.ok) {
            const msg = (dados && dados.erro) || `Erro inesperado (HTTP ${resposta.status}).`;
            throw new Error(msg);
        }
        return dados;
    }

    // Criação assíncrona via POST /api/eventos quando não há arquivo de imagem
    if (createForm) {
        createForm.addEventListener("submit", async (e) => {
            const fileInput = createForm.querySelector('input[type="file"]');
            const temArquivo = fileInput && fileInput.files && fileInput.files.length > 0;
            if (temArquivo) return; // mantém envio multipart tradicional quando há imagem

            e.preventDefault();
            const payload = {
                nome: createForm.querySelector("#nome")?.value || "",
                data: createForm.querySelector("#data")?.value || "",
                local: createForm.querySelector("#local")?.value || "",
                vagas: createForm.querySelector("#vagas")?.value || null,
            };

            try {
                const novoEvento = await requisicaoApi("/api/eventos", {
                    method: "POST",
                    body: JSON.stringify(payload),
                });
                mostrarMensagem(`Evento "${novoEvento.nome}" criado via API!`, "success");
                createForm.reset();
                window.location.reload();
            } catch (erro) {
                mostrarMensagem(erro.message, "error");
            }
        });
    }

    // Delegação de eventos para Inscrição (POST/DELETE /api/eventos/<id>/inscricao)
    // e Exclusão (DELETE /api/eventos/<id>)
    if (eventList) {
        eventList.addEventListener("submit", async (e) => {
            const form = e.target;
            const action = form.getAttribute("action") || "";

            // Excluir evento via DELETE /api/eventos/<id>
            const matchDelete = action.match(/\/deletar\/(\d+)/);
            if (matchDelete) {
                e.preventDefault();
                const eventoId = matchDelete[1];
                try {
                    const res = await requisicaoApi(`/api/eventos/${eventoId}`, {
                        method: "DELETE",
                    });
                    const card = form.closest("[data-event-card]");
                    if (card) card.remove();
                    mostrarMensagem(res.mensagem || "Evento excluído.", "success");
                } catch (erro) {
                    mostrarMensagem(erro.message, "error");
                }
                return;
            }

            // Inscrever-se via POST /api/eventos/<id>/inscricao
            const matchInscrever = action.match(/\/inscrever\/(\d+)/);
            if (matchInscrever) {
                e.preventDefault();
                const eventoId = matchInscrever[1];
                try {
                    const res = await requisicaoApi(`/api/eventos/${eventoId}/inscricao`, {
                        method: "POST",
                    });
                    mostrarMensagem(res.mensagem, "success");
                    form.setAttribute("action", `/cancelar-inscricao/${eventoId}`);
                    const btn = form.querySelector("button");
                    if (btn) btn.textContent = "Cancelar inscrição";
                    atualizarContadorInscritos(form, res.evento.total_inscritos);
                } catch (erro) {
                    mostrarMensagem(erro.message, "error");
                }
                return;
            }

            // Cancelar inscrição via DELETE /api/eventos/<id>/inscricao
            const matchCancelar = action.match(/\/cancelar-inscricao\/(\d+)/);
            if (matchCancelar) {
                e.preventDefault();
                const eventoId = matchCancelar[1];
                try {
                    const res = await requisicaoApi(`/api/eventos/${eventoId}/inscricao`, {
                        method: "DELETE",
                    });
                    mostrarMensagem(res.mensagem, "success");
                    form.setAttribute("action", `/inscrever/${eventoId}`);
                    const btn = form.querySelector("button");
                    if (btn) btn.innerHTML = 'Inscrever-se <span>↗</span>';
                    atualizarContadorInscritos(form, res.evento.total_inscritos);
                } catch (erro) {
                    mostrarMensagem(erro.message, "error");
                }
            }
        });
    }

    function atualizarContadorInscritos(elementoFilho, total) {
        const card = elementoFilho.closest("[data-event-card]");
        if (!card) return;
        const spans = card.querySelectorAll(".event-meta span");
        spans.forEach((sp) => {
            if (sp.textContent.includes("INSCRITOS")) {
                sp.innerHTML = `<b>INSCRITOS</b>${total}`;
            }
        });
    }
});