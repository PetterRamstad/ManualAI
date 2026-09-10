import {
    deleteManual,
    getManualDownloadUrl,
    getManuals,
    uploadManual,
} from "./api.js";


const uploadForm = document.querySelector("#upload-form");
const titleInput = document.querySelector("#manual-title");
const fileInput = document.querySelector("#manual-file");
const uploadButton = document.querySelector("#upload-button");
const uploadStatus = document.querySelector("#upload-status");

const refreshButton = document.querySelector("#refresh-button");
const libraryStatus = document.querySelector("#library-status");
const manualList = document.querySelector("#manual-list");


async function loadManuals(statusMessage = "Loading manuals.") {
    setLibraryState(true);
    setLibraryStatus(statusMessage);

    try {
        const manuals = await getManuals();

        renderManuals(manuals);

        if (manuals.length === 0) {
            setLibraryStatus("No manuals uploaded yet.");
        } else {
            setLibraryStatus("");
        }
    } catch (error) {
        setLibraryStatus(getErrorMessage(error));
    } finally {
        setLibraryState(false);
    }
}


function renderManuals(manuals) {
    manualList.replaceChildren();

    for (const manual of manuals) {
        const manualElement = createManualElement(manual);

        manualList.append(manualElement);
    }
}


function createManualElement(manual) {
    const article = document.createElement("article");
    article.classList.add("manual-card");

    const information = document.createElement("div");
    information.classList.add("manual-information");

    const title = document.createElement("h3");
    title.textContent = manual.title || manual.original_filename;

    const filename = document.createElement("p");
    filename.textContent = manual.original_filename;

    const metadata = document.createElement("p");
    metadata.classList.add("manual-metadata");
    metadata.textContent = [
        formatFileSize(manual.file_size),
        formatDate(manual.created_at),
        manual.status,
    ].join(" · ");

    information.append(
        title,
        filename,
        metadata,
    );

    const actions = document.createElement("div");
    actions.classList.add("manual-actions");

    const downloadLink = document.createElement("a");
    downloadLink.href = getManualDownloadUrl(manual.id);
    downloadLink.textContent = "Download";
    downloadLink.classList.add("button-link");

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.textContent = "Delete";
    deleteButton.classList.add("delete-button");

    deleteButton.addEventListener("click", async () => {
        await handleDeleteManual(
            manual,
            deleteButton,
        );
    });

    actions.append(
        downloadLink,
        deleteButton,
    );

    article.append(
        information,
        actions,
    );

    return article;
}


async function handleUpload(event) {
    event.preventDefault();

    const file = fileInput.files[0];

    if (!file) {
        setUploadStatus("Select a PDF file.");
        return;
    }

    setUploadState(true);
    setUploadStatus("Uploading manual.");

    try {
        await uploadManual(
            file,
            titleInput.value.trim(),
        );

        uploadForm.reset();

        await loadManuals();

        setUploadStatus("Manual uploaded successfully.");
    } catch (error) {
        setUploadStatus(getErrorMessage(error));
    } finally {
        setUploadState(false);
    }
}


async function handleDeleteManual(
    manual,
    deleteButton,
) {
    const manualName =
        manual.title || manual.original_filename;

    const confirmed = window.confirm(
        `Delete "${manualName}"?`,
    );

    if (!confirmed) {
        return;
    }

    deleteButton.disabled = true;
    deleteButton.textContent = "Deleting...";

    try {
        await deleteManual(manual.id);

        await loadManuals();

        setLibraryStatus("Manual deleted successfully.");
    } catch (error) {
        setLibraryStatus(getErrorMessage(error));

        deleteButton.disabled = false;
        deleteButton.textContent = "Delete";
    }
}


function setUploadState(isUploading) {
    uploadButton.disabled = isUploading;
    fileInput.disabled = isUploading;
    titleInput.disabled = isUploading;

    uploadButton.textContent = isUploading
        ? "Uploading..."
        : "Upload Manual";
}


function setLibraryState(isLoading) {
    refreshButton.disabled = isLoading;

    refreshButton.textContent = isLoading
        ? "Loading..."
        : "Refresh";
}


function setUploadStatus(message) {
    uploadStatus.textContent = message;
}


function setLibraryStatus(message) {
    libraryStatus.textContent = message;
}


function formatFileSize(sizeInBytes) {
    if (sizeInBytes < 1024) {
        return `${sizeInBytes} B`;
    }

    const sizeInKilobytes = sizeInBytes / 1024;

    if (sizeInKilobytes < 1024) {
        return `${sizeInKilobytes.toFixed(1)} KB`;
    }

    const sizeInMegabytes = sizeInKilobytes / 1024;

    return `${sizeInMegabytes.toFixed(1)} MB`;
}


function formatDate(dateString) {
    const date = new Date(dateString);

    return date.toLocaleString();
}


function getErrorMessage(error) {
    if (error instanceof Error) {
        return error.message;
    }

    return "An unexpected error occurred.";
}


uploadForm.addEventListener("submit", handleUpload);

refreshButton.addEventListener("click", () => {
    loadManuals();
});

loadManuals();