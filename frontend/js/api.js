const MANUALS_API_URL = "/api/v1/manuals";


export async function getManuals() {
    const response = await fetch(MANUALS_API_URL);

    if (!response.ok) {
        throw new Error(
            await getErrorMessage(
                response,
                "Failed to retrieve manuals.",
            ),
        );
    }

    return response.json();
}


export async function uploadManual(file, title) {
    const formData = new FormData();

    formData.append("file", file);

    if (title) {
        formData.append("title", title);
    }

    const response = await fetch(MANUALS_API_URL, {
        method: "POST",
        body: formData,
    });

    if (!response.ok) {
        throw new Error(
            await getErrorMessage(
                response,
                "Failed to upload manual.",
            ),
        );
    }

    return response.json();
}


export function getManualDownloadUrl(manualId) {
    return `${MANUALS_API_URL}/${manualId}/download`;
}


export async function deleteManual(manualId) {
    const response = await fetch(
        `${MANUALS_API_URL}/${manualId}`,
        {
            method: "DELETE",
        },
    );

    if (!response.ok) {
        throw new Error(
            await getErrorMessage(
                response,
                "Failed to delete manual.",
            ),
        );
    }
}


async function getErrorMessage(response, fallbackMessage) {
    try {
        const responseData = await response.json();

        return responseData.detail ?? fallbackMessage;
    } catch {
        return fallbackMessage;
    }
}