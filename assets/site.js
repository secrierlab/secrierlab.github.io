(function () {
  var doc = document;
  doc.documentElement.classList.add("js");

  // Menu on small screens
  var button = doc.querySelector(".menu-button"), menu = doc.getElementById("menu");
  button.addEventListener("click", function () {
    var open = menu.classList.toggle("open");
    button.setAttribute("aria-expanded", open);
  });

  // Email addresses are put together here so that they are not in the page source
  doc.querySelectorAll("a.mail").forEach(function (a) {
    var address = a.dataset.u + "@" + a.dataset.d;
    a.href = "mailto:" + address;
    if (a.hasAttribute("data-show")) a.textContent = address;
  });

  // Papers: filter and search
  var form = doc.getElementById("filters");
  if (form) {
    var papers = Array.from(doc.querySelectorAll(".year .paper")), count = doc.getElementById("count"), all = count.textContent;
    var fold = function (s) { return s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); };
    papers.forEach(function (p) { p.words = fold(p.textContent + " " + (p.closest(".year").querySelector("h2").textContent)); });
    var update = function () {
      var show = form.elements.show.value, terms = fold(doc.getElementById("q").value).split(/\s+/).filter(Boolean), n = 0;
      papers.forEach(function (p) {
        var ok = (show === "all" || p.dataset.part === show || p.dataset.kind === show) &&
          terms.every(function (t) { return p.words.includes(t); });
        p.hidden = !ok;
        if (ok) n++;
      });
      doc.querySelectorAll(".year").forEach(function (y) { y.hidden = !y.querySelector(".paper:not([hidden])"); });
      count.textContent = n === papers.length ? all : n === 0 ? "No papers match. Try a shorter search, or show all papers." : n + (n === 1 ? " paper." : " papers.");
    };
    form.hidden = false;
    form.addEventListener("input", update);
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    update();
  }

  // Photos: open large
  var gallery = doc.getElementById("gallery"), box = doc.getElementById("lightbox");
  if (gallery && box && box.showModal) {
    var shots = Array.from(gallery.querySelectorAll("a")), now = 0;
    var show = function (i) {
      now = (i + shots.length) % shots.length;
      var img = box.querySelector("img");
      img.src = shots[now].href;
      img.alt = box.querySelector("p").textContent = shots[now].dataset.caption;
    };
    gallery.addEventListener("click", function (e) {
      var a = e.target.closest("a");
      if (!a || e.metaKey || e.ctrlKey) return;
      e.preventDefault();
      show(shots.indexOf(a));
      box.showModal();
    });
    box.addEventListener("click", function (e) {
      if (e.target === box) return box.close();
      var b = e.target.closest("button");
      if (b) b.dataset.go === "0" ? box.close() : show(now + Number(b.dataset.go));
    });
    box.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") show(now - 1);
      if (e.key === "ArrowRight") show(now + 1);
    });
  }
})();
