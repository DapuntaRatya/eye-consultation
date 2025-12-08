document.addEventListener("DOMContentLoaded", () => {
  const chatLog = document.getElementById("chat-log");
  const chatWindow = document.querySelector(".chat-window");
  const keluhanInput = document.getElementById("keluhan-input");
  const startBtn = document.getElementById("start-btn");
  const resetBtn = document.getElementById("reset-btn");
  const yesBtn = document.getElementById("btn-yes");
  const noBtn = document.getElementById("btn-no");
  const answerControls = document.getElementById("answer-controls");
  const summaryList = document.getElementById("summary-list");
  const finalText = document.getElementById("final-text");

  let keluhanText = "";
  let answers = {};
  let lastSymptomKey = null;
  let dialogDone = false;
  let busy = false;

  function scrollChatToBottom() {
    if (chatWindow) {
      chatWindow.scrollTop = chatWindow.scrollHeight;
    }
  }

  function appendBubble(role, text) {
    const row = document.createElement("div");
    row.className = `msg-row ${role}`;

    const bubble = document.createElement("div");
    bubble.className = `msg-bubble ${role}`;

    const label = document.createElement("div");
    label.className = "msg-label";
    label.textContent = role === "user" ? "KAMU" : "SISTEM";

    const body = document.createElement("div");
    body.className = "msg-text";
    body.textContent = text;

    bubble.appendChild(label);
    bubble.appendChild(body);
    row.appendChild(bubble);
    chatLog.appendChild(row);
    scrollChatToBottom();
  }

  function setSummary(ranking) {
    summaryList.innerHTML = "";
    if (!ranking || ranking.length === 0) {
      const p = document.createElement("p");
      p.className = "summary-placeholder";
      p.textContent =
        "Belum ada data yang cukup untuk membuat perkiraan.";
      summaryList.appendChild(p);
      return;
    }

    ranking.forEach((item) => {
      const row = document.createElement("div");
      row.className = "summary-row";

      const left = document.createElement("div");
      left.className = "summary-main";
      left.textContent = `${item.id} | ${item.name}`;

      const right = document.createElement("div");
      right.className = "summary-score";
      right.textContent = `skor ≈ ${item.score.toFixed(3)}`;

      row.appendChild(left);
      row.appendChild(right);
      summaryList.appendChild(row);
    });
  }

  function setFinalText(text) {
    finalText.textContent =
      text ||
      "Belum ada ringkasan. Sistem akan menampilkan penjelasan di sini setelah dialog cukup.";
  }

  function showAnswerControls(show) {
    if (!answerControls) return;
    if (show) {
      answerControls.classList.remove("hidden");
    } else {
      answerControls.classList.add("hidden");
    }
  }

  function setBusy(isBusy) {
    busy = isBusy;
    startBtn.disabled = isBusy || dialogDone;
    yesBtn.disabled = isBusy || !lastSymptomKey || dialogDone;
    noBtn.disabled = isBusy || !lastSymptomKey || dialogDone;
  }

  // =============== MULAI KONSULTASI =================
  async function startConsult() {
    if (busy) return;
    const keluhan = keluhanInput.value.trim();
    if (!keluhan) {
      keluhanInput.focus();
      return;
    }

    // reset state untuk sesi baru
    keluhanText = keluhan;
    answers = {};
    lastSymptomKey = null;
    dialogDone = false;

    chatLog.innerHTML = "";
    setSummary([]);
    setFinalText("Sistem sedang menganalisis keluhanmu...");
    showAnswerControls(false);

    appendBubble("user", keluhan);
    appendBubble(
      "system",
      "Saya akan mencoba mengerucutkan kemungkinan penyakit berdasarkan keluhanmu."
    );

    setBusy(true);

    try {
      const res = await fetch("/api/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ keluhan }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        appendBubble(
          "system",
          err.error || "Terjadi kesalahan pada server."
        );
        setBusy(false);
        return;
      }

      const data = await res.json();

      setSummary(data.ranking);
      if (data.final_explanation) {
        setFinalText(data.final_explanation);
      } else {
        setFinalText(
          "Dialog masih berlangsung. Sistem akan memperbarui ringkasan setelah cukup informasi."
        );
      }

      if (data.next_question) {
        lastSymptomKey = data.next_symptom_key;
        appendBubble("system", data.next_question);
        showAnswerControls(true);
      } else {
        dialogDone = true;
        showAnswerControls(false);
        appendBubble(
          "system",
          "Saya sudah cukup mendapat informasi untuk membuat kesimpulan sementara."
        );
      }

      // setelah mulai sesi, keluhan dikunci sampai user reset
      keluhanInput.disabled = true;
    } catch (e) {
      console.error(e);
      appendBubble(
        "system",
        "Gagal terhubung ke server. Coba lagi beberapa saat lagi."
      );
    } finally {
      setBusy(false);
    }
  }

  // =============== KIRIM JAWABAN IYA/TIDAK =================
  async function sendAnswer(value) {
    if (busy || dialogDone || !lastSymptomKey) return;

    const norm = value === "iya" ? "iya" : "tidak";
    appendBubble("user", norm === "iya" ? "Iya" : "Tidak");

    setBusy(true);

    try {
      const res = await fetch("/api/answer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          keluhan: keluhanText,
          answers: answers,
          last_answer: {
            key: lastSymptomKey,
            value: norm,
          },
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        appendBubble(
          "system",
          err.error || "Terjadi kesalahan pada server."
        );
        setBusy(false);
        return;
      }

      const data = await res.json();

      answers = data.answers || answers;
      setSummary(data.ranking);

      if (data.final_explanation) {
        setFinalText(data.final_explanation);
      }

      if (data.done || !data.next_question) {
        dialogDone = true;
        lastSymptomKey = null;
        showAnswerControls(false);
        appendBubble(
          "system",
          "Saya sudah cukup mendapat informasi untuk membuat kesimpulan sementara."
        );
      } else {
        lastSymptomKey = data.next_symptom_key;
        appendBubble("system", data.next_question);
        showAnswerControls(true);
      }
    } catch (e) {
      console.error(e);
      appendBubble(
        "system",
        "Gagal terhubung ke server. Coba lagi beberapa saat lagi."
      );
    } finally {
      setBusy(false);
    }
  }

  // =============== RESET SESSION (tanpa reload) =================
  function resetSession() {
    keluhanText = "";
    answers = {};
    lastSymptomKey = null;
    dialogDone = false;

    chatLog.innerHTML = "";
    setSummary([]);
    setFinalText(
      "Belum ada ringkasan. Sistem akan menampilkan penjelasan di sini setelah dialog cukup."
    );

    keluhanInput.value = "";
    keluhanInput.disabled = false;

    showAnswerControls(false);
    setBusy(false);

    appendBubble(
      "system",
      "Sesi telah di-reset. Silakan ceritakan keluhan matamu untuk mulai konsultasi baru."
    );
  }

  // =============== EVENT HANDLERS =================
  startBtn.addEventListener("click", startConsult);

  keluhanInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      startConsult();
    }
  });

  yesBtn.addEventListener("click", () => sendAnswer("iya"));
  noBtn.addEventListener("click", () => sendAnswer("tidak"));
  resetBtn.addEventListener("click", resetSession);
});