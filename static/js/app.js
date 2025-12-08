// ====== GLOBAL STATE ======
let dialogState = {
    keluhan: "",
    answers: {},
    currentSymptomKey: null,
    done: false,
};

const chatWindow = document.getElementById("chat-window");
const keluhanInput = document.getElementById("keluhan-input");
const startBtn = document.getElementById("start-btn");
const quickReplies = document.getElementById("quick-replies");
const btnYes = document.getElementById("btn-yes");
const btnNo = document.getElementById("btn-no");
const rankingList = document.getElementById("ranking-list");
const finalSummary = document.getElementById("final-summary");

// ====== UTIL ======

function appendMessage(sender, text) {
    if (!chatWindow) return;

    const row = document.createElement("div");
    row.className = "msg-row " + (sender === "user" ? "user" : "system");

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";

    const meta = document.createElement("div");
    meta.className = "msg-meta";

    const author = document.createElement("span");
    author.className = "msg-author";
    author.textContent = sender === "user" ? "Kamu" : "Sistem";

    meta.appendChild(author);

    const body = document.createElement("div");
    body.className = "msg-body";
    body.textContent = text;

    bubble.appendChild(meta);
    bubble.appendChild(body);
    row.appendChild(bubble);
    chatWindow.appendChild(row);

    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function setLoading(isLoading) {
    if (isLoading) {
        startBtn.disabled = true;
        startBtn.textContent = "Memproses...";
        btnYes.disabled = true;
        btnNo.disabled = true;
    } else {
        if (!dialogState.done && dialogState.keluhan) {
            btnYes.disabled = false;
            btnNo.disabled = false;
        }
        startBtn.disabled = false;
        startBtn.textContent = "Mulai Konsultasi";
    }
}

function updateRanking(ranking) {
    if (!rankingList) return;

    if (!ranking || ranking.length === 0) {
        rankingList.innerHTML =
            '<p class="muted">Belum ada ranking yang cukup kuat.</p>';
        return;
    }

    rankingList.innerHTML = "";
    ranking.forEach((item, idx) => {
        const div = document.createElement("div");
        div.className = "rank-item";

        const main = document.createElement("div");
        main.className = "rank-main";
        main.textContent = `${item.id} | ${item.name}`;

        const score = document.createElement("div");
        score.className = "rank-score";
        score.textContent = `skor ≈ ${item.score.toFixed(3)}`;

        div.appendChild(main);
        div.appendChild(score);
        rankingList.appendChild(div);
    });
}

function updateFinalSummary(text) {
    if (!finalSummary) return;

    if (!text) {
        finalSummary.classList.add("muted");
        finalSummary.textContent =
            "Belum ada ringkasan. Jawab beberapa pertanyaan dari sistem terlebih dahulu.";
    } else {
        finalSummary.classList.remove("muted");
        finalSummary.textContent = text;
    }
}

function resetUI() {
    dialogState = {
        keluhan: "",
        answers: {},
        currentSymptomKey: null,
        done: false,
    };

    if (chatWindow) chatWindow.innerHTML = "";
    keluhanInput.value = "";
    keluhanInput.disabled = false;
    quickReplies.classList.add("hidden");
    updateRanking([]);
    updateFinalSummary(null);
}

// ====== START CONSULTATION ======

async function startConsultation() {
    const keluhan = (keluhanInput.value || "").trim();
    if (!keluhan) {
        keluhanInput.focus();
        return;
    }

    resetUI();

    dialogState.keluhan = keluhan;

    appendMessage("user", keluhan);
    appendMessage(
        "system",
        "Saya akan mencoba mengerucutkan kemungkinan penyakit berdasarkan keluhanmu."
    );

    setLoading(true);

    try {
        const resp = await fetch("/api/start", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ keluhan }),
        });

        const data = await resp.json();

        if (!resp.ok || data.error) {
            appendMessage(
                "system",
                "Terjadi kesalahan saat memproses keluhan. Coba lagi nanti."
            );
            console.error(data);
            return;
        }

        dialogState.answers = {};
        dialogState.currentSymptomKey = data.next_symptom_key || null;
        dialogState.done = data.done === true;

        updateRanking(data.ranking || []);
        updateFinalSummary(data.final_explanation || null);

        if (dialogState.done || !dialogState.currentSymptomKey) {
            appendMessage(
                "system",
                "Saya sudah cukup mendapat informasi untuk membuat kesimpulan sementara."
            );
            quickReplies.classList.add("hidden");
        } else {
            // Tampilkan pertanyaan pertama
            appendMessage("system", data.next_question);
            quickReplies.classList.remove("hidden");
            keluhanInput.disabled = true;
        }
    } catch (err) {
        console.error(err);
        appendMessage(
            "system",
            "Terjadi kesalahan jaringan saat menghubungi server."
        );
    } finally {
        setLoading(false);
    }
}

// ====== SEND ANSWER (IYA / TIDAK) ======

async function sendAnswer(value) {
    if (!dialogState.keluhan || !dialogState.currentSymptomKey || dialogState.done) {
        return;
    }

    const normalized = value === "iya" ? "iya" : "tidak";

    appendMessage("user", normalized === "iya" ? "Iya" : "Tidak");

    const last = {
        key: dialogState.currentSymptomKey,
        value: normalized,
    };

    setLoading(true);

    try {
        const resp = await fetch("/api/answer", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                keluhan: dialogState.keluhan,
                answers: dialogState.answers,
                last_answer: last,
            }),
        });

        const data = await resp.json();

        if (!resp.ok || data.error) {
            appendMessage(
                "system",
                "Terjadi kesalahan saat memproses jawabanmu. Coba lagi."
            );
            console.error(data);
            return;
        }

        dialogState.answers = data.answers || {};
        dialogState.currentSymptomKey = data.next_symptom_key || null;
        dialogState.done = data.done === true;

        updateRanking(data.ranking || []);
        updateFinalSummary(data.final_explanation || null);

        if (dialogState.done || !dialogState.currentSymptomKey) {
            appendMessage(
                "system",
                "Saya sudah cukup mendapat informasi untuk membuat kesimpulan sementara."
            );
            quickReplies.classList.add("hidden");
        } else {
            appendMessage("system", data.next_question);
            quickReplies.classList.remove("hidden");
        }
    } catch (err) {
        console.error(err);
        appendMessage(
            "system",
            "Terjadi kesalahan jaringan saat menghubungi server."
        );
    } finally {
        setLoading(false);
    }
}

// ====== EVENT BINDING ======

if (startBtn) {
    startBtn.addEventListener("click", () => {
        startConsultation();
    });
}

if (btnYes) {
    btnYes.addEventListener("click", () => {
        sendAnswer("iya");
    });
}

if (btnNo) {
    btnNo.addEventListener("click", () => {
        sendAnswer("tidak");
    });
}

// Enter + Ctrl+Enter behaviour di textarea
if (keluhanInput) {
    keluhanInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
            startConsultation();
        }
    });
}