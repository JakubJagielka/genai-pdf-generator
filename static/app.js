const chatMessages = document.getElementById("chatMessages");
const chatInput = document.getElementById("chatInput");
const sendBtn = document.getElementById("sendBtn");
const searchInput = document.getElementById("searchInput");
const searchResults = document.getElementById("searchResults");
const pdfList = document.getElementById("pdfList");
const pdfFrame = document.getElementById("pdfFrame");
const pdfPlaceholder = document.getElementById("pdfPlaceholder");

// --- Chat i generowanie PDF ---

async function sendMessage() {
    const prompt = chatInput.value.trim();
    if (!prompt) return;

    addMessage(prompt, "user");
    chatInput.value = "";
    setLoading(true);

    const loadingMsg = addMessage("Generuje Twojego PDFa", "bot loading");

    try {
        const res = await fetch("/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt }),
        });

        loadingMsg.remove();

        if (!res.ok) {
            const err = await res.json();
            addMessage(`Blad: ${err.detail || "Cos poszlo nie tak"}`, "bot error");
            return;
        }

        const data = await res.json();
        addMessage(`Gotowe! ${data.message}`, "bot success");
        showPDF(data.filename);
        loadPDFList();
    } catch (e) {
        loadingMsg.remove();
        addMessage(`Blad sieci: ${e.message}`, "bot error");
    } finally {
        setLoading(false);
    }
}

function addMessage(text, type) {
    const div = document.createElement("div");
    const classes = type.split(" ");
    div.classList.add("message");

    if (classes.includes("user")) {
        div.classList.add("user-message");
    } else {
        div.classList.add("bot-message");
        if (classes.includes("error")) div.classList.add("error");
        if (classes.includes("success")) div.classList.add("success");
        if (classes.includes("loading")) div.classList.add("loading-dots");
    }

    div.textContent = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return div;
}

function setLoading(loading) {
    sendBtn.disabled = loading;
    chatInput.disabled = loading;
}

function showPDF(filename) {
    pdfPlaceholder.style.display = "none";
    pdfFrame.style.display = "block";
    pdfFrame.src = `/output/${filename}`;
}

// --- Wyszukiwanie semantyczne ---

async function doSearch() {
    const query = searchInput.value.trim();
    if (!query) return;

    const searchBtn = document.getElementById("searchBtn");
    searchBtn.disabled = true;
    searchResults.innerHTML = '<div class="search-result-item"><div class="title">Szukam...</div></div>';

    try {
        const res = await fetch("/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query, top_k: 5 }),
        });

        if (!res.ok) {
            const err = await res.json();
            searchResults.innerHTML = `<div class="search-result-item"><div class="title">Blad: ${err.detail}</div></div>`;
            return;
        }

        const data = await res.json();

        if (!data.results || data.results.length === 0) {
            searchResults.innerHTML = '<div class="search-result-item"><div class="title">Brak wynikow</div></div>';
            return;
        }

        searchResults.innerHTML = data.results.map(r => `
            <div class="search-result-item" onclick="showPDF('${r.filename}')">
                <div class="title">${r.title}</div>
                <div class="score">Trafnosc: ${(r.score * 100).toFixed(1)}%</div>
                <div class="prompt">${r.prompt}</div>
            </div>
        `).join("");
    } catch (e) {
        searchResults.innerHTML = `<div class="search-result-item"><div class="title">Blad: ${e.message}</div></div>`;
    } finally {
        searchBtn.disabled = false;
    }
}

searchInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") doSearch();
});

// --- Lista PDFow ---

async function loadPDFList() {
    try {
        const res = await fetch("/pdfs");
        const pdfs = await res.json();

        if (pdfs.length === 0) {
            pdfList.innerHTML = '<div class="pdf-list-item"><div class="title">Brak PDFow</div></div>';
            return;
        }

        pdfList.innerHTML = pdfs.map(p => `
            <div class="pdf-list-item" onclick="showPDF('${p.filename}')">
                <div class="title">${p.filename}</div>
            </div>
        `).join("");
    } catch (e) {
        pdfList.innerHTML = '<div class="pdf-list-item"><div class="title">Nie udalo sie zaladowac</div></div>';
    }
}

// Zaladuj liste PDFow na starcie
loadPDFList();
