/* La Nogalera · la portada: fotos que cambian, barra que se hace sólida, aparecer al bajar, el recorrido 3D a pedido y el formulario de interés
   (guarda en /api/prospecto, Worker de Cloudflare, con tipo "interes"). */
(function () {
  "use strict";
  var quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  /* ---------- fotos de la entrada ---------- */
  var slides = [].slice.call(document.querySelectorAll(".slide")), pie = document.getElementById("pie-slide"), k = 0;
  if (slides.length > 1 && !quieto) setInterval(function () {
    if (document.hidden) return;
    slides[k].classList.remove("on"); k = (k + 1) % slides.length; slides[k].classList.add("on");
    var img = slides[k].querySelector("img"); if (img && img.loading === "lazy") img.loading = "eager";
    if (pie) { pie.style.opacity = 0; setTimeout(function () { pie.textContent = slides[k].dataset.pie || ""; pie.style.opacity = 1; }, 600); }
  }, 7000);
  /* las fotos que siguen se piden en cuanto la primera ya cargó */
  addEventListener("load", function () { slides.slice(1).forEach(function (s) { var i = s.querySelector("img"); if (i) i.loading = "eager"; }); });
  /* ---------- barra ---------- */
  var barra = document.getElementById("barra");
  function barraSolida() { barra.classList.toggle("solida", scrollY > innerHeight * 0.6); }
  addEventListener("scroll", barraSolida, { passive: true }); barraSolida();
  /* ---------- aparecer ---------- */
  var rev = [].slice.call(document.querySelectorAll(".rev"));
  if ("IntersectionObserver" in window && !quieto) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add("ver"); io.unobserve(x.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    rev.forEach(function (el) { io.observe(el); });
  } else rev.forEach(function (el) { el.classList.add("ver"); });
  /* el botón fijo del teléfono se esconde sobre la foto de entrada y sobre el formulario */
  var fijo = document.querySelector(".fijo"), forma = document.getElementById("interes"), hero = document.querySelector(".hero"), vis = { hero: true, forma: false };
  if (fijo && "IntersectionObserver" in window) {
    var oj = new IntersectionObserver(function (es) { es.forEach(function (x) { vis[x.target === hero ? "hero" : "forma"] = x.isIntersecting; }); fijo.classList.toggle("oculto", vis.hero || vis.forma); }, { threshold: 0.15 });
    oj.observe(hero); oj.observe(forma);
  }
  /* ---------- recorrido 3D: se carga sólo cuando le pican ---------- */
  var ini = document.getElementById("iniciar3d"), caja = document.getElementById("visor3d");
  if (ini) ini.addEventListener("click", function () {
    var f = document.createElement("iframe");
    f.src = "/3d/?incrustado=1"; f.title = "Recorrido 3D de La Nogalera"; f.allow = "fullscreen; xr-spatial-tracking"; f.setAttribute("allowfullscreen", "");
    caja.innerHTML = ""; caja.appendChild(f); f.addEventListener("load", function () { try { f.focus(); } catch (e) {} });
  });
  /* ---------- formulario de interés ---------- */
  var F = document.getElementById("forma-interes"); if (!F) return;
  var resto = F.querySelector(".resto"), estado = F.querySelector(".estado"), boton = F.querySelector("button[type=submit]"), gracias = F.querySelector(".gracias");
  function valor(n) { var el = F.querySelector('[name="' + n + '"]'); if (el && el.type === "radio") { el = F.querySelector('[name="' + n + '"]:checked'); return el ? el.value : ""; } return el ? el.value.trim() : ""; }
  [].forEach.call(F.querySelectorAll('[name="interes"]'), function (r) {
    r.addEventListener("change", function () {
      resto.hidden = false;
      [].forEach.call(F.querySelectorAll(".presu"), function (p) { var si = p.dataset.para === r.value; p.hidden = !si; if (!si) [].forEach.call(p.querySelectorAll("input"), function (i) { i.checked = false; }); });
      boton.textContent = r.value === "rentar" ? "Quiero rentar aquí" : "Quiero comprar aquí";
    });
  });
  F.querySelector('[name="celular"]').addEventListener("input", function (ev) { ev.target.value = ev.target.value.replace(/[^\d+ \-()]/g, "").slice(0, 20); });
  function error(t) { estado.textContent = t; estado.className = "estado error"; }
  F.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var d = { tipo: "interes", interes: valor("interes"), presupuesto: valor("presupuesto"), cuando: valor("cuando"), nombre: valor("nombre"), celular: valor("celular"), correo: valor("correo"), mensaje: valor("mensaje"), empresa: valor("empresa"), origen: location.pathname + location.search + "#interes" };
    estado.className = "estado";
    if (!d.interes) return error("Elige si quieres comprar o rentar.");
    if (!d.presupuesto) return error("Elige tu presupuesto.");
    if (d.nombre.length < 2) return error("Escribe tu nombre.");
    if (d.celular.replace(/\D/g, "").length < 10) return error("El celular necesita 10 dígitos.");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.correo)) return error("Revisa el correo.");
    if (!d.cuando) return error("Dinos para cuándo.");
    boton.disabled = true; estado.textContent = "Guardando…";
    fetch("/api/prospecto", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(d) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok && !j.error, j: j }; }); })
      .then(function (res) {
        boton.disabled = false;
        if (!res.ok) return error(res.j.error || "No se pudo guardar. Intenta de nuevo.");
        [].forEach.call(F.children, function (c) { if (c !== gracias) c.hidden = true; });
        gracias.hidden = false; gracias.querySelector("b").textContent = d.nombre.split(" ")[0];
        gracias.scrollIntoView({ behavior: "smooth", block: "center" });
      }).catch(function () { boton.disabled = false; error("Sin conexión. Intenta de nuevo en un momento."); });
  });
})();
