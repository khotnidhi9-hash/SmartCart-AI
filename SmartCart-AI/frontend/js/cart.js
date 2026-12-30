const CART_KEY = "smartcart-cart";
const money = value => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(value);
const escapeHtml = value => String(value).replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
const getCart = () => {
  try { return JSON.parse(localStorage.getItem(CART_KEY) || "[]"); } catch { return []; }
};
const setCart = cart => localStorage.setItem(CART_KEY, JSON.stringify(cart));

async function renderCart() {
  const content = document.querySelector("#cart-content");
  const cart = getCart();
  document.querySelector("#cart-count").textContent = cart.reduce((sum, item) => sum + item.quantity, 0);
  if (!cart.length) {
    content.innerHTML = '<div class="cart-empty"><p>Your cart is waiting for something good.</p><a class="button button-dark" href="/products.html">Explore products →</a></div>';
    return;
  }
  try {
    const response = await fetch("/api/products");
    if (!response.ok) throw new Error("Could not load product details.");
    const products = await response.json();
    const items = cart.map(item => ({ ...item, product: products.find(product => product.id === item.product_id) })).filter(item => item.product);
    const subtotal = items.reduce((sum, item) => sum + item.product.price * item.quantity, 0);
    content.innerHTML = `<div class="cart-items">${items.map(item => `<article class="cart-item"><img src="${escapeHtml(item.product.image_url)}" alt="${escapeHtml(item.product.name)}"><div><h3>${escapeHtml(item.product.name)}</h3><p>${money(item.product.price)}</p><div class="quantity-control"><button data-quantity="-1" data-id="${escapeHtml(item.product.id)}" aria-label="Decrease quantity">−</button><span>${item.quantity}</span><button data-quantity="1" data-id="${escapeHtml(item.product.id)}" aria-label="Increase quantity" ${item.quantity >= item.product.stock ? "disabled" : ""}>+</button></div></div><button class="remove-item" data-remove="${escapeHtml(item.product.id)}" aria-label="Remove ${escapeHtml(item.product.name)}">Remove</button></article>`).join("")}</div><aside class="order-summary"><h2>Order summary</h2><div class="summary-row"><span>Subtotal</span><b>${money(subtotal)}</b></div><div class="summary-row"><span>Shipping</span><span>Calculated at checkout</span></div><div class="summary-row total"><span>Total</span><b>${money(subtotal)}</b></div><button class="button button-dark" id="checkout-button" type="button">Continue shopping <span>→</span></button><p class="muted">Checkout isn't available in this demo.</p></aside>`;
  } catch (error) {
    content.innerHTML = `<p class="cart-empty">${escapeHtml(error.message)}</p>`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelector("#cart-content").addEventListener("click", event => {
    const id = event.target.dataset.id || event.target.dataset.remove;
    if (event.target.id === "checkout-button") {
      location.href = "/products.html";
      return;
    }
    if (!id) return;
    let cart = getCart();
    if (event.target.dataset.remove) cart = cart.filter(item => item.product_id !== id);
    else {
      const entry = cart.find(item => item.product_id === id);
      const delta = Number(event.target.dataset.quantity);
      if (!entry || ![-1, 1].includes(delta)) return;
      entry.quantity += delta;
      if (entry.quantity <= 0) cart = cart.filter(item => item.product_id !== id);
    }
    setCart(cart);
    renderCart();
  });
  renderCart();
});
