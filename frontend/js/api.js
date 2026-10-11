function requestHeaders(options = {}) {
    const headers = new Headers(options.headers || {});
    const apiKey = sessionStorage.getItem("manualai-api-key");

    if (apiKey) {
        headers.set("X-API-Key", apiKey);
    }

    return headers;
}

async function request(path, options = {}) {
    const response = await fetch(`/api/v1${path}`, {
        ...options,
        headers: requestHeaders(options),
    });

    if (!response.ok) {
        let message = `Request failed (${response.status}).`;
        try {
            const body = await response.json();
            if (body.detail) {
                message = body.detail;
            }
        } catch (_) {
            // Keep the fallback message.
        }
        throw new Error(message);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}

export function getHealth() {
    return request("/health/ready");
}

export function getManuals() {
    return request("/manuals");
}

export function getManualProcessingStatus(manualId) {
    return request(`/manuals/${manualId}/processing`);
}

export function getManualDownloadUrl(manualId) {
    return `/api/v1/manuals/${manualId}/download`;
}

export function uploadManual(file, title) {
    const body = new FormData();
    body.append("file", file);

    if (title) {
        body.append("title", title);
    }

    return request("/manuals", {
        method: "POST",
        body,
    });
}

export function deleteManual(manualId) {
    return request(`/manuals/${manualId}`, {
        method: "DELETE",
    });
}

export function askManual(query, { topK, candidateK, scoreThreshold }) {
    return request("/rag/query", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            query,
            top_k: topK,
            candidate_k: candidateK,
            score_threshold: scoreThreshold,
        }),
    });
}


export async function downloadManual(manualId, filename) {
    const response = await fetch(getManualDownloadUrl(manualId), {
        headers: requestHeaders(),
    });

    if (!response.ok) {
        let message = `Download failed (${response.status}).`;
        try {
            const body = await response.json();
            if (body.detail) {
                message = body.detail;
            }
        } catch (_) {
            // Keep the fallback message.
        }
        throw new Error(message);
    }

    const objectUrl = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = objectUrl;
    link.download = filename || `manual-${manualId}.pdf`;
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
}
