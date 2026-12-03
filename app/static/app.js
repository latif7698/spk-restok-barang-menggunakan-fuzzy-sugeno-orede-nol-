// Interaksi tabel (cari, urut, paginasi) dan menu geser. Tanpa JS, semua baris tetap tampil.
(function () {
  var UKURAN = 8; // baris per halaman

  // Menu geser (layar kecil)
  var body = document.body;
  var tombol = document.querySelector("[data-buka-menu]");
  function menu(buka) {
    body.classList.toggle("menu-buka", buka);
    if (tombol) tombol.setAttribute("aria-expanded", String(buka));
    if (buka) { var a = document.querySelector("#sidebar a"); if (a) a.focus(); } else if (tombol && document.activeElement && document.activeElement.closest("#sidebar")) tombol.focus();
  }
  if (tombol) tombol.addEventListener("click", function () { menu(!body.classList.contains("menu-buka")); });
  var lapisan = document.querySelector("[data-tutup-menu]");
  if (lapisan) lapisan.addEventListener("click", function () { menu(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") menu(false); });

  // Tabel
  document.querySelectorAll("[data-tabel]").forEach(function (kartu) {
    var tbody = kartu.querySelector("tbody");
    if (!tbody) return; // keadaan data kosong
    var baris = Array.prototype.slice.call(tbody.rows);
    var cari = kartu.querySelector("[data-cari]");
    var urut = kartu.querySelector("[data-urut]");
    var info = kartu.querySelector("[data-info]");
    var nav = kartu.querySelector("[data-halaman]");
    var kosong = kartu.querySelector("[data-kosong]");
    var kaki = kartu.querySelector("[data-kaki]");
    var alat = kartu.querySelector("[data-alat]");
    var halaman = 1;
    if (alat) alat.hidden = false;
    if (kaki) kaki.hidden = false;

    function bandingkan(kunci, arah) {
      return function (a, b) {
        var x = a.dataset[kunci], y = b.dataset[kunci];
        if (x === "" || x === undefined) return (y === "" || y === undefined) ? 0 : 1; // data kosong selalu di bawah
        if (y === "" || y === undefined) return -1;
        var h = isNaN(x) || isNaN(y) ? x.localeCompare(y, "id") : Number(x) - Number(y);
        return arah === "desc" ? -h : h;
      };
    }

    function tombolHalaman(teks, label, p, opsi) {
      var b = document.createElement("button");
      b.type = "button"; b.textContent = teks; b.setAttribute("aria-label", label);
      if (opsi && opsi.mati) b.disabled = true;
      if (opsi && opsi.aktif) b.setAttribute("aria-current", "page");
      b.addEventListener("click", function () { halaman = p; tampil(); });
      return b;
    }

    function daftarHalaman(total) {
      var s = {}; [1, total, halaman - 1, halaman, halaman + 1].forEach(function (n) { if (n >= 1 && n <= total) s[n] = 1; });
      if (halaman <= 3) [2, 3, 4].forEach(function (n) { if (n < total) s[n] = 1; });
      if (halaman >= total - 2) [total - 3, total - 2, total - 1].forEach(function (n) { if (n > 1) s[n] = 1; });
      return Object.keys(s).map(Number).sort(function (a, b) { return a - b; });
    }

    function tampil() {
      var kata = cari ? cari.value.trim().toLowerCase() : "";
      var cocok = baris.filter(function (r) { return r.textContent.toLowerCase().indexOf(kata) !== -1; });
      if (urut && urut.value) { var p = urut.value.split(":"); cocok.sort(bandingkan(p[0], p[1])); }
      baris.forEach(function (r) { r.hidden = true; });
      var total = Math.max(1, Math.ceil(cocok.length / UKURAN));
      if (halaman > total) halaman = total;
      var mulai = (halaman - 1) * UKURAN;
      cocok.slice(mulai, mulai + UKURAN).forEach(function (r) { r.hidden = false; tbody.appendChild(r); });
      if (kosong) kosong.hidden = cocok.length > 0;
      if (info) info.textContent = cocok.length
        ? "Menampilkan data " + (mulai + 1) + " sampai " + Math.min(mulai + UKURAN, cocok.length) + " dari " + cocok.length + " data"
        : "Tidak ada data";
      if (!nav) return;
      nav.textContent = "";
      nav.hidden = total === 1;
      nav.appendChild(tombolHalaman("‹", "Halaman sebelumnya", halaman - 1, { mati: halaman === 1 }));
      var terakhir = 0;
      daftarHalaman(total).forEach(function (n) {
        if (n - terakhir > 1) { var t = document.createElement("span"); t.className = "titik"; t.textContent = "..."; nav.appendChild(t); }
        nav.appendChild(tombolHalaman(String(n), "Halaman " + n, n, { aktif: n === halaman }));
        terakhir = n;
      });
      nav.appendChild(tombolHalaman("›", "Halaman berikutnya", halaman + 1, { mati: halaman === total }));
    }

    if (cari) cari.addEventListener("input", function () { halaman = 1; tampil(); });
    if (urut) urut.addEventListener("change", function () { halaman = 1; tampil(); });
    tampil();
  });

  // Modal konfirmasi hapus barang
  var modalHapus = document.getElementById("modal-hapus");
  if (modalHapus && typeof modalHapus.showModal === "function") {
    var formTarget = null;
    var pesanHapus = document.getElementById("modal-hapus-pesan");
    var tombolBatal = modalHapus.querySelector("[data-batal-hapus]");
    var tombolSetuju = modalHapus.querySelector("[data-setuju-hapus]");

    document.addEventListener("submit", function (e) {
      var form = e.target.closest("form[data-konfirmasi-hapus]");
      if (!form) return;
      e.preventDefault();
      formTarget = form;
      if (pesanHapus) {
        pesanHapus.textContent = 'Apakah Anda yakin ingin menghapus "' + form.dataset.konfirmasiHapus + '"? Riwayat perhitungan fuzzy barang ini juga akan terhapus.';
      }
      modalHapus.showModal();
    });

    if (tombolBatal) tombolBatal.addEventListener("click", function () { formTarget = null; modalHapus.close(); });
    if (tombolSetuju) tombolSetuju.addEventListener("click", function () {
      var f = formTarget;
      formTarget = null;
      modalHapus.close();
      if (f) f.submit();
    });
    modalHapus.addEventListener("click", function (e) {
      if (e.target === modalHapus) { formTarget = null; modalHapus.close(); }
    });
  }
})();
