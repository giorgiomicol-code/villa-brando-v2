// Ricerca di comuni e stati nei campi con data-luoghi="stati|comuni|tutti".
// Il valore scelto contiene il codice di 9 cifre usato dal portale (es. "ROMA (RM) · 412058091").
(function () {
  const ITALIA = "100000100";

  function collega(input) {
    const tipo = input.dataset.luoghi;
    const contenitore = document.createElement("div");
    contenitore.className = "suggerimenti";
    input.parentNode.insertBefore(contenitore, input);
    contenitore.appendChild(input);
    const lista = document.createElement("ul");
    lista.id = input.name + "-suggerimenti";
    lista.setAttribute("role", "listbox");
    lista.hidden = true;
    contenitore.appendChild(lista);
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("aria-controls", lista.id);

    let attivo = -1, timer = null, voci = [];

    function chiudi() { lista.hidden = true; input.setAttribute("aria-expanded", "false"); attivo = -1; }
    function scegli(testo) { input.value = testo; chiudi(); input.dispatchEvent(new Event("change", { bubbles: true })); }
    function evidenzia(i) {
      [...lista.children].forEach((li, n) => li.setAttribute("aria-selected", n === i ? "true" : "false"));
      attivo = i;
      if (lista.children[i]) {
        input.setAttribute("aria-activedescendant", lista.children[i].id);
        lista.children[i].scrollIntoView({ block: "nearest" });
      }
    }
    function mostra(risultati) {
      voci = risultati;
      lista.innerHTML = "";
      risultati.forEach((testo, i) => {
        const li = document.createElement("li");
        li.id = lista.id + "-" + i;
        li.setAttribute("role", "option");
        li.textContent = testo;
        li.addEventListener("mousedown", (e) => { e.preventDefault(); scegli(testo); });
        lista.appendChild(li);
      });
      lista.hidden = risultati.length === 0;
      input.setAttribute("aria-expanded", risultati.length ? "true" : "false");
      attivo = -1;
    }
    input.addEventListener("input", () => {
      clearTimeout(timer);
      const q = input.value.trim();
      if (q.length < 2 || /\d{9}/.test(q)) { chiudi(); return; }
      timer = setTimeout(async () => {
        try {
          const r = await fetch("/api/luoghi?tipo=" + encodeURIComponent(tipo) + "&q=" + encodeURIComponent(q), { credentials: "same-origin" });
          if (r.ok) mostra(await r.json());
        } catch (e) { chiudi(); }
      }, 150);
    });
    input.addEventListener("keydown", (e) => {
      if (lista.hidden) return;
      if (e.key === "ArrowDown") { e.preventDefault(); evidenzia(Math.min(attivo + 1, voci.length - 1)); }
      else if (e.key === "ArrowUp") { e.preventDefault(); evidenzia(Math.max(attivo - 1, 0)); }
      else if (e.key === "Enter" && attivo >= 0) { e.preventDefault(); scegli(voci[attivo]); }
      else if (e.key === "Escape") { chiudi(); }
    });
    input.addEventListener("blur", () => setTimeout(chiudi, 100));
  }

  // Mostra i campi "solo Italia" (comune, provincia) solo quando lo stato scelto è l'Italia.
  function aggiornaItalia() {
    document.querySelectorAll(".solo-italia[data-stato]").forEach((blocco) => {
      const stato = document.querySelector('[name="' + blocco.dataset.stato + '"]');
      const italia = stato && stato.value.includes(ITALIA);
      blocco.hidden = !italia;
    });
  }

  // Il documento serve solo per ospite singolo, capo famiglia e capo gruppo.
  function aggiornaDocumento() {
    const tipo = document.getElementById("tipo_alloggiato");
    const doc = document.getElementById("documento");
    if (!tipo || !doc) return;
    const serve = ["16", "17", "18"].includes(tipo.value);
    doc.hidden = !serve;
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("input[data-luoghi]").forEach(collega);
    document.addEventListener("change", () => { aggiornaItalia(); aggiornaDocumento(); });
    document.addEventListener("input", aggiornaItalia);
    aggiornaItalia();
    aggiornaDocumento();
  });
})();
