const chatHistory = [];
const form = document.querySelector("#chat-form");
if (form) {
  const panel = document.querySelector("#chat-panel");
  const messages = document.querySelector("#chat-messages");
  const input = document.querySelector("#chat-input");
  const toggle = document.querySelector("#chat-toggle");
  const addMessage = (text, type) => {
    const node = document.createElement("div");
    node.className = `message ${type}-message`;
    node.textContent = text;
    messages.append(node);
    messages.scrollTop = messages.scrollHeight;
    return node;
  };
  const openChat = () => { panel.hidden = false; input.focus(); };
  toggle.addEventListener("click", () => { panel.hidden ? openChat() : panel.hidden = true; });
  document.querySelector("#open-chat")?.addEventListener("click", openChat);
  document.querySelector("#chat-close").addEventListener("click", () => { panel.hidden = true; });
  document.querySelector("#chat-clear").addEventListener("click", () => {
    chatHistory.length = 0;
    messages.replaceChildren();
    addMessage("Hi there! Tell me what you're shopping for and I'll help you find a good fit.", "assistant");
  });
  document.querySelector(".suggestion-list").addEventListener("click", event => {
    if (event.target.tagName === "BUTTON") {
      input.value = event.target.textContent;
      form.requestSubmit();
    }
  });
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) return;
    addMessage(message, "user");
    input.value = "";
    const loading = addMessage("Finding a helpful answer…", "assistant");
    loading.classList.add("typing");
    const sendButton = form.querySelector("button");
    sendButton.disabled = true;
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history: chatHistory.slice(-5) })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "The assistant couldn't respond. Please try again.");
      loading.remove();
      addMessage(data.reply, "assistant");
      if (data.recommended_products?.length) {
        const labels = data.recommended_products.map(product => `${product.name} — ${new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(product.price)}`);
        addMessage(`Catalog matches:\n${labels.join("\n")}`, "assistant");
      }
      chatHistory.push({ role: "user", content: message }, { role: "assistant", content: data.reply });
      chatHistory.splice(0, Math.max(0, chatHistory.length - 10));
    } catch (error) {
      loading.remove();
      const failed = addMessage(error.message || "The assistant is unavailable right now.", "assistant");
      failed.classList.add("message-error");
    } finally {
      sendButton.disabled = false;
      input.focus();
    }
  });
}
