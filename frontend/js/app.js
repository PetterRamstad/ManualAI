import {
    askManual,
    deleteManual,
    downloadManual,
    getHealth,
    getManualDownloadUrl,
    getManualProcessingStatus,
    getManuals,
    uploadManual,
} from "./api.js";

const uploadForm = document.querySelector("#upload-form");
const titleInput = document.querySelector("#manual-title");
const fileInput = document.querySelector("#manual-file");
const uploadButton = document.querySelector("#upload-button");
const uploadStatus = document.querySelector("#upload-status");

const refreshButton = document.querySelector("#refresh-button");
const manualList = document.querySelector("#manual-list");
const manualCount = document.querySelector("#manual-count");
const systemStatus = document.querySelector("#system-status");
const apiKeyInput = document.querySelector("#api-key");

const ragForm = document.querySelector("#rag-form");
const queryInput = document.querySelector("#rag-query");
const topKInput = document.querySelector("#top-k");
const candidateKInput = document.querySelector("#candidate-k");
const scoreThresholdInput = document.querySelector("#score-threshold");
const askButton = document.querySelector("#ask-button");
const ragStatus = document.querySelector("#rag-status");
const answerElement = document.querySelector("#rag-answer");
const sourcesElement = document.querySelector("#rag-sources");

async function refreshAll() {
    await Promise.all([loadHealth(), loadManuals()]);
}

async function loadHealth() {
    try {
        const health = await getHealth();
        const ready = health.ready === true;
        systemStatus.textContent = ready ? "System ready" : "System degraded";
        systemStatus.className = `pill ${ready ? "success" : "warning"}`;
    } catch (error) {
        systemStatus.textContent = "API unavailable";
        systemStatus.className = "pill danger";
    }
}

async function loadManuals() {
    try {
        const manuals = await getManuals();
        manualCount.textContent = String(manuals.length);
        renderManuals(manuals);
    } catch (error) {
        manualList.innerHTML = `<div class="error-box">${escapeHtml(getErrorMessage(error))}</div>`;
    }
}

function renderManuals(manuals) {
    manualList.replaceChildren();

    if (!manuals.length) {
        manualList.innerHTML = `<div class="empty-state">No manuals uploaded yet.</div>`;
        return;
    }

    manuals.forEach((manual) => {
        manualList.append(createManualCard(manual));
    });
}

function createManualCard(manual) {
    const article = document.createElement("article");
    article.className = "manual-card";

    const stateClass = manual.status === "completed"
        ? "success"
        : manual.status === "failed"
            ? "danger"
            : "warning";

    article.innerHTML = `
        <div class="manual-main">
            <div class="manual-title-row">
                <h4>${escapeHtml(manual.title || manual.original_filename)}</h4>
                <span class="pill ${stateClass}">${escapeHtml(manual.status)}</span>
            </div>
            <p>${escapeHtml(manual.original_filename)}</p>
            <span class="muted">${formatFileSize(manual.file_size)} · ${formatDate(manual.updated_at)}</span>
            <div class="progress-row" data-progress-for="${manual.id}">
                <span class="muted">Checking processing status…</span>
            </div>
        </div>
        <div class="manual-actions">
            <button class="button secondary download-button" type="button">Download</button>
            <button class="button danger-button" type="button">Delete</button>
        </div>
    `;

    article.querySelector(".danger-button").addEventListener("click", () => handleDelete(manual, article));
    article.querySelector(".download-button").addEventListener("click", () => {
        downloadManual(manual.id, manual.original_filename).catch((error) => {
            uploadStatus.textContent = getErrorMessage(error);
        });
    });
    updateProcessingStatus(manual.id, article.querySelector(`[data-progress-for="${manual.id}"]`));

    return article;
}

async function updateProcessingStatus(manualId, element) {
    try {
        const job = await getManualProcessingStatus(manualId);
        element.innerHTML = `<span class="muted">Processing job: ${escapeHtml(job.status)}</span>`;

        if (["pending", "queued", "processing"].includes(job.status)) {
            setTimeout(() => updateProcessingStatus(manualId, element), 2500);
        }
    } catch (_) {
        element.innerHTML = `<span class="muted">No processing status available.</span>`;
    }
}

async function handleDelete(manual, article) {
    const name = manual.title || manual.original_filename;
    if (!window.confirm(`Delete "${name}"?`)) {
        return;
    }

    try {
        await deleteManual(manual.id);
        article.remove();
        await loadManuals();
    } catch (error) {
        alert(getErrorMessage(error));
    }
}

async function handleUpload(event) {
    event.preventDefault();

    const file = fileInput.files[0];
    if (!file) {
        uploadStatus.textContent = "Select a PDF first.";
        return;
    }

    uploadButton.disabled = true;
    uploadButton.textContent = "Uploading…";
    uploadStatus.textContent = "Uploading and queueing processing…";

    try {
        await uploadManual(file, titleInput.value.trim());
        uploadForm.reset();
        uploadStatus.textContent = "Uploaded successfully.";
        await loadManuals();
    } catch (error) {
        uploadStatus.textContent = getErrorMessage(error);
    } finally {
        uploadButton.disabled = false;
        uploadButton.textContent = "Upload & process";
    }
}

async function handleRag(event) {
    event.preventDefault();

    const query = queryInput.value.trim();
    if (!query) {
        return;
    }

    const topK = Number(topKInput.value);
    const candidateK = Number(candidateKInput.value);
    const scoreThreshold = Number(scoreThresholdInput.value);

    if (candidateK < topK) {
        ragStatus.textContent = "Candidate K must be greater than or equal to Top K.";
        return;
    }

    askButton.disabled = true;
    askButton.textContent = "Thinking…";
    ragStatus.textContent = "Retrieving evidence and generating answer…";
    answerElement.textContent = "Generating…";
    answerElement.className = "answer-empty";
    sourcesElement.replaceChildren();

    try {
        const result = await askManual(query, {
            topK,
            candidateK,
            scoreThreshold,
        });

        answerElement.textContent = result.answer;
        answerElement.className = "answer-text";
        ragStatus.textContent = `Retrieved ${result.citations.length} source(s).`;
        renderSources(result.citations);
    } catch (error) {
        answerElement.textContent = "The request failed.";
        answerElement.className = "answer-empty";
        ragStatus.textContent = getErrorMessage(error);
    } finally {
        askButton.disabled = false;
        askButton.textContent = "Ask ManualAI";
    }
}

function renderSources(citations) {
    sourcesElement.replaceChildren();

    if (!citations.length) {
        sourcesElement.innerHTML = `<div class="muted">No evidence was retrieved.</div>`;
        return;
    }

    citations.forEach((citation) => {
        const item = document.createElement("article");
        item.className = "source-card";
        item.innerHTML = `
            <div class="source-meta">
                <span>Rank ${citation.rank}</span>
                <span>Score ${Number(citation.retrieval_score).toFixed(3)}</span>
                <span>Pages ${citation.page_numbers?.join(", ") || "?"}</span>
            </div>
            <div class="source-preview">${escapeHtml(citation.source || "Manual source")} · Chunk #${citation.chunk_id}</div>
        `;
        sourcesElement.append(item);
    });
}

function formatFileSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function formatDate(value) {
    return new Date(value).toLocaleString();
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

function getErrorMessage(error) {
    return error instanceof Error ? error.message : "Unexpected error.";
}

apiKeyInput.value = sessionStorage.getItem("manualai-api-key") || "";
apiKeyInput.addEventListener("input", () => {
    const value = apiKeyInput.value.trim();
    if (value) {
        sessionStorage.setItem("manualai-api-key", value);
    } else {
        sessionStorage.removeItem("manualai-api-key");
    }
});

uploadForm.addEventListener("submit", handleUpload);
refreshButton.addEventListener("click", refreshAll);
ragForm.addEventListener("submit", handleRag);

refreshAll();
