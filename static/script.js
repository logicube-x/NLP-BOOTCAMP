const chatScroll = document.getElementById("chatScroll");
const composer = document.getElementById("composer");
const userInput = document.getElementById("userInput");
const quickList = document.getElementById("quickList");

document.getElementById("sessionTime").textContent = new Date().toLocaleString(undefined, {
  hour: "2-digit", minute: "2-digit", day: "numeric", month: "short"
});

function scrollToBottom() {
  chatScroll.scrollTop = chatScroll.scrollHeight;
}

function addUserMessage(text) {
  const msg = document.createElement("div");
  msg.className = "msg user";
  msg.innerHTML = `<div class="bubble"></div>`;
  msg.querySelector(".bubble").textContent = text;
  chatScroll.appendChild(msg);
  scrollToBottom();
}

function addTypingIndicator() {
  const msg = document.createElement("div");
  msg.className = "msg bot";
  msg.id = "typingIndicator";
  msg.innerHTML = `<div class="bubble typing"><span></span><span></span><span></span></div>`;
  chatScroll.appendChild(msg);
  scrollToBottom();
}

function removeTypingIndicator() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
}

function addBotMessage(data) {
  const isVerified = data.intent !== "fallback" && data.intent !== "empty";
  const stampClass = isVerified ? "verified" : "fallback";
  const stampText = isVerified ? "verified" : "review";

  const msg = document.createElement("div");
  msg.className = "msg bot";
  msg.innerHTML = `
    <div>
      <div class="bubble"></div>
      <div class="msg-meta">
        <span class="stamp ${stampClass}">${stampText}</span>
        <span>match ${Math.round(data.confidence * 100)}%</span>
      </div>
    </div>
  `;
  msg.querySelector(".bubble").textContent = data.response;
  chatScroll.appendChild(msg);
  scrollToBottom();
}

async function sendMessage(text) {
  if (!text.trim()) return;
  addUserMessage(text);
  userInput.value = "";
  addTypingIndicator();

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text })
    });
    const data = await res.json();
    // small delay so the typing indicator feels natural, not instant/robotic
    await new Promise(r => setTimeout(r, 350));
    removeTypingIndicator();
    addBotMessage(data);
  } catch (err) {
    removeTypingIndicator();
    addBotMessage({ response: "Connection issue — please make sure the server is running.", intent: "fallback", confidence: 0 });
  }
}

composer.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(userInput.value);
});

quickList.addEventListener("click", (e) => {
  const item = e.target.closest(".ledger-item");
  if (item) sendMessage(item.dataset.question);
});
