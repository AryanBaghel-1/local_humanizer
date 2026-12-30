const inputText = document.getElementById("inputText");
const outputText = document.getElementById("outputText");
const modelSelect = document.getElementById("modelSelect");
const styleSelect = document.getElementById("styleSelect");
const fileInput = document.getElementById("fileInput");
const humanizeBtn = document.getElementById("humanizeBtn");
const clearBtn = document.getElementById("clearBtn");
const copyBtn = document.getElementById("copyBtn");
const downloadTxtBtn = document.getElementById("downloadTxtBtn");
const downloadDocxBtn = document.getElementById("downloadDocxBtn");
const charCount = document.getElementById("charCount");
const wordCount = document.getElementById("wordCount");
const outputWordCount = document.getElementById("outputWordCount");
const statusMessage = document.getElementById("statusMessage");
const progressFill = document.getElementById("progressFill");
const progressText = document.getElementById("progressText");

function updateCounts() {
    const text = inputText.value || "";
    charCount.textContent = text.length;
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    wordCount.textContent = words;
}

function setStatus(message, isError = false) {
    statusMessage.textContent = message;
    statusMessage.classList.toggle("error", isError);
}

function setProgress(percent, text) {
    progressFill.style.width = `${percent}%`;
    progressText.textContent = text;
}

async function loadModels() {
    try {
        const response = await fetch("/api/models");
        const data = await response.json();
        const models = data.models || [];

        modelSelect.innerHTML = "";
        if (!models.length) {
            const option = document.createElement("option");
            option.value = "mistral:latest";
            option.textContent = "mistral:latest";
            modelSelect.appendChild(option);
            return;
        }

        models.forEach(model => {
            const option = document.createElement("option");
            option.value = model;
            option.textContent = model;
            modelSelect.appendChild(option);
        });

        if (!models.includes("mistral:latest")) {
            modelSelect.value = models[0];
        } else {
            modelSelect.value = "mistral:latest";
        }
    } catch (error) {
        setStatus("Could not load available Ollama models.", true);
    }
}

async function handleHumanize() {
    const text = inputText.value.trim();
    const model = modelSelect.value || "mistral:latest";
    const style = styleSelect.value || "natural";

    if (!text) {
        setStatus("Please add text or upload a file before processing.", true);
        return;
    }

    setStatus("Processing text...");
    setProgress(5, "Preparing chunks");

    try {
        const response = await fetch("/api/humanize", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, model, style }),
        });

        const payload = await response.json();
        if (!response.ok) {
            throw new Error(payload.detail || "The request failed.");
        }

        outputText.value = payload.result || "";
        outputWordCount.textContent = payload.metadata?.output_word_count || 0;
        setProgress(100, "Complete");
        setStatus("Rewrite completed successfully.");
    } catch (error) {
        setProgress(0, "Failed");
        setStatus(error.message || "Something went wrong during processing.", true);
    }
}

async function handleFileUpload(event) {
    const file = event.target.files?.[0];
    if (!file) {
        return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("model", modelSelect.value || "mistral:latest");
    formData.append("style", styleSelect.value || "natural");

    setStatus("Uploading and processing file...");
    setProgress(10, "Reading file");

    try {
        const response = await fetch("/api/humanize/file", {
            method: "POST",
            body: formData,
        });

        const payload = await response.json();
        if (!response.ok) {
            throw new Error(payload.detail || "The file could not be processed.");
        }

        inputText.value = payload.source_text || "";
        updateCounts();
        outputText.value = payload.result || "";
        outputWordCount.textContent = payload.metadata?.output_word_count || 0;
        setProgress(100, "File processed");
        setStatus("File processed successfully.");
    } catch (error) {
        setProgress(0, "Failed");
        setStatus(error.message || "Could not process the uploaded file.", true);
    }
}

async function copyOutput() {
    const value = outputText.value;
    if (!value) {
        setStatus("There is no output to copy yet.", true);
        return;
    }

    try {
        await navigator.clipboard.writeText(value);
        setStatus("Output copied to your clipboard.");
    } catch (error) {
        setStatus("Clipboard access is unavailable in this browser.", true);
    }
}

async function downloadOutput(extension) {
    const text = outputText.value;
    if (!text) {
        setStatus("There is no output to export yet.", true);
        return;
    }

    try {
        const response = await fetch(`/api/export/${extension}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
        });

        if (!response.ok) {
            const payload = await response.json();
            throw new Error(payload.detail || "The export failed.");
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        anchor.href = url;
        anchor.download = `humanized_output.${extension === "txt" ? "txt" : "docx"}`;
        anchor.click();
        URL.revokeObjectURL(url);
        setStatus(`Output downloaded as ${extension}.`);
    } catch (error) {
        setStatus(error.message || "The export could not be completed.", true);
    }
}

inputText.addEventListener("input", updateCounts);
clearBtn.addEventListener("click", () => {
    inputText.value = "";
    outputText.value = "";
    fileInput.value = "";
    updateCounts();
    outputWordCount.textContent = 0;
    setProgress(0, "Waiting for input");
    setStatus("Ready");
});
humanizeBtn.addEventListener("click", handleHumanize);
fileInput.addEventListener("change", handleFileUpload);
copyBtn.addEventListener("click", copyOutput);
downloadTxtBtn.addEventListener("click", () => downloadOutput("txt"));
downloadDocxBtn.addEventListener("click", () => downloadOutput("docx"));

updateCounts();
loadModels();
