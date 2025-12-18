document.addEventListener("DOMContentLoaded", () => {
  const chatToggle = document.getElementById("chat-toggle-btn");
  const chatContainer = document.getElementById("chat-container");
  const chatClose = document.getElementById("chat-close-btn");
  const chatSend = document.getElementById("chat-send-btn");
  const chatInput = document.getElementById("chat-input-text");
  const messagesDiv = document.getElementById("chat-messages");

  if (!chatToggle || !chatContainer) return;

  chatToggle.addEventListener("click", () => {
    chatContainer.classList.toggle("hidden");
  });

  chatClose.addEventListener("click", () => {
    chatContainer.classList.add("hidden");
  });

  chatSend.addEventListener("click", sendChatMessage);
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage();
    }
  });

  function appendMessage(text, role) {
    const div = document.createElement("div");
    div.classList.add("chat-message", role);
    div.textContent = text;
    messagesDiv.appendChild(div);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
  }

  async function sendChatMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    const appId = document.getElementById("application-id").value;
    if (!appId) return;

    const userId = getUserId();
    if (!userId) {
      appendMessage("You are not logged in.", "assistant");
      return;
    }

    appendMessage(text, "user");
    chatInput.value = "";

    const resp = await apiFetch("/assistant/message", {
      method: "POST",
      body: JSON.stringify({
        application_id: parseInt(appId, 10),
        // user_id: userId,
        message: text
      }),
    });
    if (!resp || !resp.ok) {
      appendMessage("Sorry, something went wrong.", "assistant");
      return;
    }
    const data = await resp.json();
    appendMessage(data.reply || "", "assistant");
  }
}
);
