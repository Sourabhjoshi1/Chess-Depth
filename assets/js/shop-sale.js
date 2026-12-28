// Shows normal prices again once the shop sale is over, even if the page was built during the sale.
(function () {
  var end = Date.parse(window.CD_SALE_END || "");
  function off() {
    document.querySelectorAll("[data-sale-on]").forEach(function (e) { e.hidden = true; });
    document.querySelectorAll("[data-sale-off]").forEach(function (e) { e.hidden = false; });
  }
  if (!end) return;
  var left = end - Date.now();
  if (left <= 0) off(); else if (left < 2e9) setTimeout(off, left);
})();
