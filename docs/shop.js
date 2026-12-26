// Generated from shop.json by craft-shop sync. Do not edit by hand.
// Edit shop.json and re-run `craft-shop sync shop.json` to flip stock or links.
// craft-shop-stamp: 12798373595f10f5
const SHOP_CONFIG = {
  "ctaClass": "btn btn-buy btn-full",
  "statusPill": "In Stock",
  "statusCopy": "In stock now—orders ship within 3–5 business days via tracked USPS Media Mail. Prefer to print your own?",
  "footnoteLead": "In stock now"
};

const SHOP_CATALOG = {
  "book-1": {
    "inStock": true,
    "paymentLink": "https://buy.stripe.com/00wdRa5Zw09A3KsfRCbV600",
    "cta": "Buy Hardcover — $28"
  },
  "book-2": {
    "inStock": true,
    "paymentLink": "https://buy.stripe.com/14A8wQ3RobSi5SAbBmbV604",
    "cta": "Buy Hardcover — $28"
  },
  "making-of": {
    "inStock": true,
    "paymentLink": "https://buy.stripe.com/14A8wQ4VsbSi0yg6h2bV601",
    "cta": "Buy Hardcover — $28"
  },
  "pair": {
    "inStock": true,
    "paymentLink": "https://buy.stripe.com/28E4gA5Zw8G6a8QeNybV602",
    "cta": "Buy Matched Pair — $48"
  }
};

function applyShopState(catalog, config) {
  const cfg = config || {};
  let anyInStock = false;
  const setText = (el, fallback) => {
    if (!el) return;
    const text = el.getAttribute("data-in-stock-text") || fallback;
    if (text) el.textContent = text;
  };

  document.querySelectorAll("[data-sku]").forEach((card) => {
    const item = catalog[card.getAttribute("data-sku")];
    if (!item || !item.inStock || !/^https:\/\//.test(item.paymentLink || "")) return;
    anyInStock = true;

    const pill = card.querySelector(".buy-status-pill");
    if (pill) {
      setText(pill, item.statusPill || cfg.statusPill || "In Stock");
      pill.classList.add("is-in-stock");
    }
    setText(card.querySelector("[data-buy-status-note]"), item.statusNote || cfg.statusNote || "Ships in 3–5 business days");
    setText(card.querySelector("[data-buy-lulu-lead]"), item.luluLead || cfg.luluLead || "Prefer to print your own?");

    const oldBtn = card.querySelector("[data-buy-cta]");
    if (oldBtn) {
      const link = document.createElement("a");
      link.className = oldBtn.getAttribute("data-buy-cta-class") || item.ctaClass || cfg.ctaClass || "btn btn-buy btn-full";
      link.href = item.paymentLink;
      link.rel = "noopener noreferrer";
      link.textContent = oldBtn.getAttribute("data-in-stock-text") || item.cta;
      oldBtn.replaceWith(link);
    }
  });

  if (anyInStock) {
    document.querySelectorAll("[data-buy-status-copy]").forEach((el) => setText(el, cfg.statusCopy));
    document.querySelectorAll("[data-buy-footnote-lead]").forEach((el) => setText(el, cfg.footnoteLead || "In stock now"));
  }
}

applyShopState(SHOP_CATALOG, typeof SHOP_CONFIG !== "undefined" ? SHOP_CONFIG : {});
