// RAG Document Intelligence — frontend. Plain fetch() calls, no framework.
const $ = (id) => document.getElementById(id);

async function refreshStatus() {
  try {
    const res = await fetch("/health");
    const data = await res.json();
    const badge = $("mode-badge");
    badge.textContent = data.gemini_configured
      ? "Mode: generative (Gemini) — answers paraphrase the retrieved context"
      : "Mode: extractive (free, no key needed) — answers quote the document";
    if (data.document_loaded) {
      const info = $("doc-info");
      info.hidden = false;
      info.textContent = `Loaded: ${data.document} — ${data.pages} pages, ${data.chunks} chunks indexed.`;
    }
  } catch {
    $("mode-badge").textContent = "Could not reach the backend — is the server running?";
  }
}

$("upload-btn").addEventListener("click", async () => {
  const file = $("file-input").files[0];
  const status = $("upload-status");
  if (!file) { status.textContent = "Choose a PDF file first."; status.className = "status error"; return; }
  status.textContent = "Uploading and indexing… this takes a few seconds.";
  status.className = "status";
  $("upload-btn").disabled = true;
  try {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch("/api/upload", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed.");
    status.textContent = data.message;
    status.className = "status ok";
    await refreshStatus();
  } catch (err) {
    status.textContent = err.message;
    status.className = "status error";
  } finally { $("upload-btn").disabled = false; }
});

$("clear-btn").addEventListener("click", async () => {
  await fetch("/api/clear", { method: "POST" });
  $("doc-info").hidden = true;
  $("answer").hidden = true;
  $("no-answer").hidden = true;
  $("upload-status").textContent = "Document cleared. Upload a new PDF to continue.";
  $("upload-status").className = "status";
});

$("ask-btn").addEventListener("click", async () => {
  const question = $("question-input").value.trim();
  const status = $("ask-status");
  if (!question) { status.textContent = "Type a question first."; status.className = "status error"; return; }
  status.textContent = "Searching the document…";
  status.className = "status";
  $("ask-btn").disabled = true;
  $("answer").hidden = true;
  $("no-answer").hidden = true;
  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Could not answer that question.");
    status.textContent = "";
    if (!data.found) {
      const box = $("no-answer");
      box.hidden = false;
      box.textContent = data.answer;
      return;
    }
    $("answer").hidden = false;
    $("answer-text").textContent = data.answer;
    $("answer-mode").textContent = data.mode;
    const list = $("citations");
    list.innerHTML = "";
    data.citations.forEach((c) => {
      const li = document.createElement("li");
      const page = document.createElement("span");
      page.className = "page";
      page.textContent = `Page ${c.page} `;
      const score = document.createElement("span");
      score.className = "score";
      score.textContent = `(relevance ${c.score}) — `;
      const excerpt = document.createElement("span");
      excerpt.textContent = c.excerpt;
      li.append(page, score, excerpt);
      list.appendChild(li);
    });
  } catch (err) {
    status.textContent = err.message;
    status.className = "status error";
  } finally { $("ask-btn").disabled = false; }
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    $("question-input").value = chip.dataset.q;
    $("ask-btn").click();
  });
});

$("question-input").addEventListener("keydown", (e) => {
  if (e.key === "Enter") $("ask-btn").click();
});

refreshStatus();
