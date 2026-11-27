/* Interações progressivas: o conteúdo permanece visível mesmo sem JavaScript. */
(() => {
  "use strict";

  document.documentElement.classList.add("js-motion");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const revealItems = document.querySelectorAll("[data-reveal]");

  if (reducedMotion || !("IntersectionObserver" in window)) {
    revealItems.forEach((item) => item.classList.add("is-visible"));
  } else {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -35px 0px" });

    revealItems.forEach((item) => revealObserver.observe(item));
  }

  // Confirmação antes de uma ação destrutiva.
  document.querySelectorAll("[data-confirm-delete]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const accepted = window.confirm("Tem certeza de que deseja excluir este evento?");
      if (!accepted) event.preventDefault();
    });
  });

  // Verificação de senha no cadastro, sem substituir a validação do servidor.
  const registerForm = document.querySelector("#form-cadastro");
  if (registerForm) {
    registerForm.addEventListener("submit", (event) => {
      const password = registerForm.querySelector('[name="senha"]');
      const confirmation = registerForm.querySelector('[name="confirmar"]');
      const error = registerForm.querySelector("#error");
      if (password && confirmation && password.value !== confirmation.value) {
        event.preventDefault();
        if (error) error.textContent = "As senhas não coincidem. Confira os campos e tente novamente.";
        confirmation.setAttribute("aria-invalid", "true");
        confirmation.focus();
      } else if (error) {
        error.textContent = "";
        confirmation?.removeAttribute("aria-invalid");
      }
    });
  }

  // Feedback discreto para evitar duplo clique durante o envio.
  document.querySelectorAll("form[data-loading-form]").forEach((form) => {
    form.addEventListener("submit", () => {
      if (!form.checkValidity()) return;
      form.classList.add("is-submitting");
      const submit = form.querySelector('button[type="submit"], input[type="submit"]');
      if (submit) {
        submit.setAttribute("aria-busy", "true");
        if (submit.tagName === "BUTTON") {
          submit.dataset.originalText = submit.innerHTML;
          submit.innerHTML = "<span>Enviando...</span>";
        } else {
          submit.dataset.originalValue = submit.value;
          submit.value = "Enviando...";
        }
      }
    });
  });

  // Filtros no próprio navegador: não enviam formulário nem recarregam a página.
  const eventCards = Array.from(document.querySelectorAll("[data-event-card]"));
  const searchInput = document.querySelector("#event-search");
  const statusSelect = document.querySelector("#event-status");
  const applyFilters = document.querySelector("#apply-filters");
  const clearFilters = document.querySelector("#clear-filters");
  const visibleCount = document.querySelector("[data-visible-count]");
  const filteredEmpty = document.querySelector("#filtered-empty");
  const filterFeedback = document.querySelector("#filter-feedback");

  const applyEventFilters = () => {
    if (!eventCards.length) return;
    const term = (searchInput?.value || "").trim().toLocaleLowerCase("pt-BR");
    const status = statusSelect?.value || "todos";
    const hoje = new Date();
    hoje.setHours(0, 0, 0, 0);
    let exibidos = 0;

    eventCards.forEach((card) => {
      const texto = (card.dataset.eventSearch || "").toLocaleLowerCase("pt-BR");
      const data = new Date(`${card.dataset.eventDate}T00:00:00`);
      const correspondeTexto = !term || texto.includes(term);
      const correspondeStatus =
        status === "todos" ||
        (status === "futuros" && data >= hoje) ||
        (status === "passados" && data < hoje);
      const mostrar = correspondeTexto && correspondeStatus;
      card.hidden = !mostrar;
      if (mostrar) exibidos += 1;
    });

    if (visibleCount) visibleCount.textContent = String(exibidos);
    if (filteredEmpty) filteredEmpty.hidden = exibidos !== 0;
    if (filterFeedback) {
      filterFeedback.textContent = `${exibidos} ${exibidos === 1 ? "evento encontrado" : "eventos encontrados"}.`;
    }
  };

  applyFilters?.addEventListener("click", applyEventFilters);
  searchInput?.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      applyEventFilters();
    }
  });
  searchInput?.addEventListener("input", applyEventFilters);
  statusSelect?.addEventListener("change", applyEventFilters);
  clearFilters?.addEventListener("click", () => {
    if (searchInput) searchInput.value = "";
    if (statusSelect) statusSelect.value = "todos";
    applyEventFilters();
  });

  // Pré-visualização local da miniatura antes do envio do formulário.
  document.querySelectorAll("[data-image-input]").forEach((input) => {
    input.addEventListener("change", () => {
      const preview = input.parentElement.querySelector("[data-image-preview]");
      const image = preview?.querySelector("img");
      const file = input.files?.[0];
      if (!preview || !image) return;
      if (!file) {
        preview.hidden = true;
        image.removeAttribute("src");
        return;
      }
      if (file.size > 2 * 1024 * 1024) {
        input.value = "";
        preview.hidden = true;
        window.alert("A imagem deve ter no máximo 2 MB.");
        return;
      }
      const allowed = ["image/jpeg", "image/png", "image/webp"];
      if (!allowed.includes(file.type)) {
        input.value = "";
        preview.hidden = true;
        window.alert("Selecione uma imagem JPG, PNG ou WEBP.");
        return;
      }
      const objectUrl = URL.createObjectURL(file);
      image.onload = () => URL.revokeObjectURL(objectUrl);
      image.src = objectUrl;
      preview.hidden = false;
    });
  });
})();
