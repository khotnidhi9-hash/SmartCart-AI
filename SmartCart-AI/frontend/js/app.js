const CART_KEY = "smartcart-cart";
const WISHLIST_KEY = "smartcart-wishlist";
const money = value => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(value);
const readStore = key => {
  try { return JSON.parse(localStorage.getItem(key) || "[]"); } catch { return []; }
};
const writeStore = (key, value) => localStorage.setItem(key, JSON.stringify(value));
const escapeHtml = value => String(value).replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);

function updateCartCount() {
  const count = readStore(CART_KEY).reduce((total, item) => total + item.quantity, 0);
  document.querySelectorAll("#cart-count").forEach(node => { node.textContent = count; });
}

async function initializeShop() {
  const grid = document.querySelector("#product-grid");
  if (!grid) return;
  const search = document.querySelector("#search-input");
  const categorySelect = document.querySelector("#category-filter");
  const priceSelect = document.querySelector("#price-filter");
  const empty = document.querySelector("#product-empty");
  const wishlistMode = location.hash === "#wishlist";
  let allProducts = [];
  try {
    const [productResponse, categoryResponse] = await Promise.all([fetch("/api/products"), fetch("/api/categories")]);
    if (!productResponse.ok || !categoryResponse.ok) throw new Error("The product catalog is unavailable.");
    allProducts = await productResponse.json();
    const categories = await categoryResponse.json();
    categories.forEach(category => {
      const option = document.createElement("option");
      option.value = category;
      option.textContent = category;
      categorySelect.append(option);
    });
  } catch (error) {
    grid.innerHTML = `<p class="empty-state">${escapeHtml(error.message || "Unable to load products.")}</p>`;
    return;
  }

  function render() {
    const query = search.value.trim().toLowerCase();
    const category = categorySelect.value;
    const [min, max] = priceSelect.value ? priceSelect.value.split("-").map(Number) : [0, Infinity];
    const wishlist = readStore(WISHLIST_KEY);
    const products = allProducts.filter(product => {
      const text = `${product.name} ${product.category} ${product.description}`.toLowerCase();
      return (!wishlistMode || wishlist.includes(product.id)) && (!query || text.includes(query)) && (!category || product.category === category) && product.price >= min && product.price <= max;
    });
    empty.hidden = products.length > 0;
    grid.innerHTML = products.map(product => {
      const saved = wishlist.includes(product.id);
      return `<article class="product-card">
        <div class="product-image-wrap"><img class="product-image" src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}" loading="lazy"><span class="product-category">${escapeHtml(product.category)}</span><button class="wishlist-button ${saved ? "is-saved" : ""}" data-wishlist="${escapeHtml(product.id)}" aria-label="${saved ? "Remove from" : "Add to"} wishlist">${saved ? "♥" : "♡"}</button></div>
        <div class="product-info"><div class="product-meta"><span>★ ${escapeHtml(product.rating.toFixed(1))}</span><span>${product.stock > 0 ? "In stock" : "Out of stock"}</span></div><button class="product-name detail-button" data-detail="${escapeHtml(product.id)}">${escapeHtml(product.name)}</button><div class="product-price">${money(product.price)}</div><div class="product-actions"><button class="small-button" data-detail="${escapeHtml(product.id)}">Details</button><button class="small-button primary" data-add="${escapeHtml(product.id)}" ${product.stock < 1 ? "disabled" : ""}>${product.stock ? "Add to cart" : "Sold out"}</button></div></div>
      </article>`;
    }).join("");
  }

  [search, categorySelect, priceSelect].forEach(control => control.addEventListener("input", render));
  grid.addEventListener("click", event => {
    const target = event.target.closest("button");
    if (!target) return;
    const product = allProducts.find(item => item.id === (target.dataset.add || target.dataset.detail || target.dataset.wishlist));
    if (!product) return;
    if (target.dataset.add) {
      const cart = readStore(CART_KEY);
      const found = cart.find(item => item.product_id === product.id);
      if (found) found.quantity = Math.min(found.quantity + 1, product.stock);
      else cart.push({ product_id: product.id, quantity: 1 });
      writeStore(CART_KEY, cart);
      updateCartCount();
      target.textContent = "Added ✓";
      setTimeout(() => { if (target.isConnected) target.textContent = "Add to cart"; }, 900);
    } else if (target.dataset.wishlist) {
      const wishlist = readStore(WISHLIST_KEY);
      writeStore(WISHLIST_KEY, wishlist.includes(product.id) ? wishlist.filter(id => id !== product.id) : [...wishlist, product.id]);
      render();
    } else {
      showProductDetails(product);
    }
  });
  const dialog = document.querySelector("#product-dialog");
  dialog.querySelector(".dialog-close").addEventListener("click", () => dialog.close());
  updateCartCount();
  render();
  if (wishlistMode) {
    search.placeholder = "Search your wishlist...";
  }
}

function showProductDetails(product) {
  const detail = document.querySelector("#product-detail");
  const specifications = Object.entries(product.specifications).map(([key, value]) => `<li><b>${escapeHtml(key)}:</b> ${escapeHtml(value)}</li>`).join("");
  detail.innerHTML = `<div class="detail-layout"><img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}"><div><span class="product-category">${escapeHtml(product.category)}</span><h2>${escapeHtml(product.name)}</h2><p>${escapeHtml(product.description)}</p><p>★ ${escapeHtml(product.rating.toFixed(1))} &nbsp; · &nbsp; ${product.stock > 0 ? "In stock" : "Out of stock"}</p><b>${money(product.price)}</b><ul>${specifications}</ul><button class="button button-dark" id="detail-add" ${product.stock < 1 ? "disabled" : ""}>Add to cart</button></div></div>`;
  document.querySelector("#product-dialog").showModal();
  detail.querySelector("#detail-add").addEventListener("click", () => {
    const cart = readStore(CART_KEY);
    const found = cart.find(item => item.product_id === product.id);
    if (found) found.quantity = Math.min(found.quantity + 1, product.stock);
    else cart.push({ product_id: product.id, quantity: 1 });
    writeStore(CART_KEY, cart);
    updateCartCount();
    document.querySelector("#product-dialog").close();
  });
}

document.addEventListener("DOMContentLoaded", initializeShop);
document.addEventListener("keydown", event => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    document.querySelector("#search-input")?.focus();
  }
});
