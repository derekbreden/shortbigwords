// Hardcover direct-order availability and Stripe Payment Links.
// To open orders for a SKU, paste its https://buy.stripe.com/... URL
// and set inStock to true.
const SHOP_CATALOG = {
  "book-1": {
    inStock: false,
    paymentLink: "https://buy.stripe.com/00wdRa5Zw09A3KsfRCbV600",
    cta: "Buy Hardcover — $28",
  },
  "making-of": {
    inStock: false,
    paymentLink: "https://buy.stripe.com/14A8wQ4VsbSi0yg6h2bV601",
    cta: "Buy Hardcover — $28",
  },
  "pair": {
    inStock: false,
    paymentLink: "https://buy.stripe.com/28E4gA5Zw8G6a8QeNybV602",
    cta: "Buy Matched Pair — $48",
  },
};

function applyShopState(catalog) {
  let anyInStock = false;

  document.querySelectorAll("[data-sku]").forEach((card) => {
    const sku = card.getAttribute("data-sku");
    const item = catalog[sku];
    if (!item || !item.inStock || !/^https:\/\//.test(item.paymentLink)) return;

    anyInStock = true;

    const pill = card.querySelector(".buy-status-pill");
    if (pill) {
      pill.textContent = "In Stock";
      pill.classList.add("is-in-stock");
    }

    const oldBtn = card.querySelector("[data-buy-cta]");
    if (oldBtn) {
      const link = document.createElement("a");
      link.className = "btn btn-buy btn-full";
      link.href = item.paymentLink;
      link.rel = "noopener noreferrer";
      link.textContent = item.cta;
      oldBtn.replaceWith(link);
    }
  });

  if (anyInStock) {
    const lead = document.querySelector("[data-buy-status-copy]");
    if (lead) {
      lead.textContent = "In stock now—orders ship within 3–5 business days via tracked USPS Media Mail. Prefer to print your own?";
    }
    const footLead = document.querySelector("[data-buy-footnote-lead]");
    if (footLead) {
      footLead.textContent = "In stock now";
    }
  }
}

applyShopState(SHOP_CATALOG);
