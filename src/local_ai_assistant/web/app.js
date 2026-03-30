const form = document.getElementById("chatForm");
const promptInput = document.getElementById("prompt");
const messages = document.getElementById("messages");
const voiceBtn = document.getElementById("voiceBtn");

let mediaStream = null;
let mediaRecorder = null;
let speechRecognizer = null;
let isListening = false;
let isProcessing = false;
let isStopping = false;
let lastTranscriptAt = 0;

function addMessage(role, text) {
  const el = document.createElement("div");
  el.className = `msg ${role}`;
  el.textContent = text;
  messages.appendChild(el);
  messages.scrollTop = messages.scrollHeight;
}

async function sendMessage(text, mode) {
  if (!text || isProcessing) return;
  
  isProcessing = true;
  addMessage("user", text);
  addMessage("bot", "Обработка...");

  const placeholder = messages.lastElementChild;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, mode }),
    });

    const data = await res.json();
    if (!res.ok) {
      placeholder.textContent = `Ошибка: ${data.error || "unknown"}`;
      isProcessing = false;
      return;
    }

    const answer = data.answer || "Пустой ответ";
    const cached = data.cached ? " (кэш)" : "";
    placeholder.textContent = answer + cached;
    
    if ("speechSynthesis" in window) {
      const utter = new SpeechSynthesisUtterance(answer);
      utter.lang = "ru-RU";
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utter);
      
      utter.onend = () => {
        isProcessing = false;
      };
    } else {
      isProcessing = false;
    }
  } catch (err) {
    placeholder.textContent = `Ошибка сети: ${String(err)}`;
    isProcessing = false;
  }
}

async function postAudioChunk(base64Audio) {
  await fetch("/api/stream-audio", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ audio: base64Audio, action: "add" }),
  });
}

async function processOwner() {
  const res = await fetch("/api/stream-audio", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action: "process" }),
  });

  const data = await res.json();
  if (data.owner) {
    addMessage("bot", `Распознал: ${data.owner}`);
  }
}

function createRecognizer() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return null;

  const recog = new SR();
  recog.lang = "ru-RU";
  recog.continuous = true;
  recog.interimResults = true;

  recog.onresult = async (event) => {
    if (isProcessing) return;

    for (let i = event.resultIndex; i < event.results.length; i += 1) {
      const result = event.results[i];
      if (!result.isFinal) continue;

      const text = (result[0]?.transcript || "").trim();
      if (!text) continue;

      const now = Date.now();
      if (now - lastTranscriptAt < 1200) continue;
      lastTranscriptAt = now;

      try {
        await processOwner();
      } catch (err) {
        console.error("Owner detect error:", err);
      }

      const mode = document.querySelector("input[name='mode']:checked")?.value || "chat";
      await sendMessage(text, mode);
    }
  };

  recog.onerror = (event) => {
    console.error("STT error:", event.error);
    if (event.error === "not-allowed") {
      addMessage("bot", "Нет доступа к микрофону. Разреши доступ в браузере и нажми кнопку Голос.");
      stopListening();
      return;
    }
    if (event.error === "no-speech") {
      return;
    }
  };

  recog.onend = () => {
    if (isListening && !isStopping) {
      try {
        recog.start();
      } catch (_e) {
        setTimeout(() => {
          if (isListening && !isStopping) {
            try {
              recog.start();
            } catch (_ignored) {}
          }
        }, 300);
      }
    }
  };

  return recog;
}

async function startListening() {
  if (isListening) return;
  try {
    if (!mediaStream) {
      mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    }

    // Потоковая отправка аудио чанков для owner-id на сервере
    const mimeType = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
      ? "audio/webm;codecs=opus"
      : "audio/webm";

    mediaRecorder = new MediaRecorder(mediaStream, { mimeType });
    mediaRecorder.ondataavailable = async (ev) => {
      if (!ev.data || ev.data.size === 0) return;
      const reader = new FileReader();
      reader.onloadend = async () => {
        try {
          const base64 = String(reader.result || "").split(",")[1] || "";
          if (base64) {
            await postAudioChunk(base64);
          }
        } catch (err) {
          console.error("Audio chunk send error:", err);
        }
      };
      reader.readAsDataURL(ev.data);
    };

    speechRecognizer = createRecognizer();
    if (!speechRecognizer) {
      addMessage("bot", "Браузер не поддерживает SpeechRecognition. Открой в Chrome/Edge.");
      return;
    }

    isStopping = false;
    isListening = true;
    mediaRecorder.start(900);
    speechRecognizer.start();

    voiceBtn.setAttribute("data-listening", "true");
    voiceBtn.textContent = "🎤 СЛУШАЮ (живой режим)";
    addMessage("bot", "Слушаю. Говори вопрос естественно.");
  } catch (err) {
    addMessage("bot", `Микрофон недоступен: ${String(err)}`);
  }
}

async function stopListening() {
  if (!isListening) return;

  isStopping = true;
  isListening = false;

  if (speechRecognizer) {
    try {
      speechRecognizer.onend = null;
      speechRecognizer.stop();
    } catch (_e) {}
    speechRecognizer = null;
  }

  if (mediaRecorder && mediaRecorder.state !== "inactive") {
    try {
      mediaRecorder.stop();
    } catch (_e) {}
  }

  voiceBtn.removeAttribute("data-listening");
  voiceBtn.textContent = "🎤 Включить слушание";
}

voiceBtn.addEventListener("click", async (e) => {
  e.stopPropagation();

  if (isListening) {
    await stopListening();
  } else {
    await startListening();
  }
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = promptInput.value.trim();
  if (!text) return;

  const mode = document.querySelector("input[name='mode']:checked")?.value || "chat";
  promptInput.value = "";
  await sendMessage(text, mode);
});

fetch("/api/voice-profiles")
  .then((res) => res.json())
  .then((data) => {
    if (data.profiles && data.profiles.length > 0) {
      addMessage("bot", `👤 Профили: ${data.profiles.join(", ")}`);
    }
  })
  .catch(() => {});

addMessage("bot", "Живой режим готов.");

setTimeout(() => {
  startListening();
}, 500);
