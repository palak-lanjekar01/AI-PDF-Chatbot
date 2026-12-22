
document.addEventListener("DOMContentLoaded", () => {

    const pdfFile = document.getElementById("pdfFile");
    const selectFileBtn = document.getElementById("selectFileBtn");
    const uploadBtn = document.getElementById("uploadBtn");
    const uploadArea = document.getElementById("uploadArea");

    const selectedFile = document.getElementById("selectedFile");
    const uploadStatus = document.getElementById("uploadStatus");
    const documentsList = document.getElementById("documentsList");

    let selectedPDF = null;

    // Select PDF
    if (selectFileBtn && pdfFile) {
        selectFileBtn.addEventListener("click", () => {
            pdfFile.click();
        });
    }

    // Handle selected file
    if (pdfFile) {
        pdfFile.addEventListener("change", () => {
            if (pdfFile.files.length > 0) {
                handleFile(pdfFile.files[0]);
            }
        });
    }

    function handleFile(file) {

        if (file.type !== "application/pdf" &&
            !file.name.toLowerCase().endsWith(".pdf")) {
            showStatus("Please select a PDF file.", "error");
            return;
        }

        if (file.size > 20 * 1024 * 1024) {
            showStatus("PDF size must be below 20 MB.", "error");
            return;
        }

        selectedPDF = file;

        selectedFile.textContent =
            "Selected: " + file.name;

        uploadBtn.hidden = false;
        uploadStatus.textContent = "";
    }

    // Upload PDF
    if (uploadBtn) {
        uploadBtn.addEventListener("click", uploadPDF);
    }

    async function uploadPDF() {

        if (!selectedPDF) {
            showStatus("Please select a PDF first.", "error");
            return;
        }

        const formData = new FormData();
        formData.append("file", selectedPDF);

        uploadBtn.disabled = true;
        uploadBtn.textContent = "Processing PDF...";

        showStatus(
            "Uploading and processing your PDF. Please wait...",
            "info"
        );

        try {

            const response = await fetch(
                "/api/documents/upload",
                {
                    method: "POST",
                    body: formData
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "PDF upload failed."
                );
            }

            showStatus(
                "PDF uploaded and indexed successfully!",
                "success"
            );

            selectedPDF = null;
            pdfFile.value = "";
            selectedFile.textContent = "";
            uploadBtn.hidden = true;

            await loadDocuments();
            await loadStats();

        } catch (error) {

            showStatus(error.message, "error");

        } finally {

            uploadBtn.disabled = false;
            uploadBtn.textContent = "Upload and Process";
        }
    }

    // Display upload messages
    function showStatus(message, type) {

        if (!uploadStatus) return;

        uploadStatus.textContent = message;
        uploadStatus.className = "upload-status " + type;
    }

    // Load documents
    async function loadDocuments() {

        if (!documentsList) return;

        try {

            const response = await fetch("/api/documents/");

            if (!response.ok) {
                throw new Error("Unable to load documents.");
            }

            const result = await response.json();

            documentsList.replaceChildren();

            if (result.documents.length === 0) {

                const empty = document.createElement("div");
                empty.className = "empty-state";

                const message = document.createElement("p");
                message.textContent = "No documents uploaded yet.";

                empty.appendChild(message);
                documentsList.appendChild(empty);

                return;
            }

            result.documents.forEach(doc => {

                const card = document.createElement("div");
                card.className = "document-card";

                // Store document details for filtering
                card.dataset.filename = doc.filename.toLowerCase();
                card.dataset.status = doc.status.toLowerCase();

                const info = document.createElement("div");

                const name = document.createElement("h5");
                name.textContent = doc.filename;

                const details = document.createElement("p");
                details.textContent =
                    doc.page_count + " pages • " + doc.status;

                info.appendChild(name);
                info.appendChild(details);

               
                // Create document actions
                const actions = document.createElement("div");
                actions.className = "document-actions";

                // Chat button
                const chatButton = document.createElement("button");
                chatButton.className = "primary-btn";
                chatButton.textContent = "Chat with PDF";

                chatButton.addEventListener("click", () => {
                    window.location.href = "/chat/" + doc.id;
                });

                // Preview PDF button
                const previewButton = document.createElement("button");
                previewButton.className = "secondary-btn";
                previewButton.textContent = "Preview";

                previewButton.addEventListener("click", () => {
                    window.open(
                        `/api/documents/${doc.id}/preview`,
                        "_blank"
                    );
                });

                // Download PDF button
                const downloadButton = document.createElement("button");
                downloadButton.className = "secondary-btn";
                downloadButton.textContent = "Download";

                downloadButton.addEventListener("click", () => {
                    const link = document.createElement("a");

                    link.href = `/api/documents/${doc.id}/download`;
                    link.download = doc.filename;

                    document.body.appendChild(link);
                    link.click();
                    link.remove();
                });

                // Delete button
                const deleteButton = document.createElement("button");
                deleteButton.className = "delete-btn";
                deleteButton.textContent = "Delete";

                deleteButton.addEventListener("click", async () => {

                    const confirmed = window.confirm(
                        `Are you sure you want to permanently delete "${doc.filename}" and its chat history?`
                    );

                    if (!confirmed) return;

                    deleteButton.disabled = true;
                    deleteButton.textContent = "Deleting...";

                    try {

                        const response = await fetch(
                            `/api/documents/${doc.id}`,
                            {
                                method: "DELETE"
                            }
                        );

                        const result = await response.json();

                        if (!response.ok) {
                            throw new Error(
                                result.detail || "Unable to delete document."
                            );
                        }

                        await loadDocuments();
                        await loadStats();

                    } catch (error) {

                        alert(error.message);

                        deleteButton.disabled = false;
                        deleteButton.textContent = "Delete";
                    }
                });

                actions.appendChild(chatButton);
                actions.appendChild(previewButton);
                actions.appendChild(downloadButton);
                actions.appendChild(deleteButton);

                card.appendChild(info);
                card.appendChild(actions);

                documentsList.appendChild(card);
            });

        } catch (error) {

            console.error("Document loading error:", error);
        }
    }
    // Load dashboard statistics
    async function loadStats() {

        try {

            const response = await fetch(
                "/api/documents/stats"
            );

            if (!response.ok) {
                throw new Error("Unable to load statistics.");
            }

            const stats = await response.json();

            const documentCount =
                document.getElementById("documentCount");

            const sessionCount =
                document.getElementById("sessionCount");

            const vectorCount =
                document.getElementById("vectorCount");

            if (documentCount) {
                documentCount.textContent = stats.document_count;
            }

            if (sessionCount) {
                sessionCount.textContent = stats.session_count;
            }

            if (vectorCount) {
                vectorCount.textContent = stats.vector_count;
            }

        } catch (error) {

            console.error("Statistics loading error:", error);
        }
    }

    // Drag and drop
    if (uploadArea) {

        uploadArea.addEventListener("dragover", event => {
            event.preventDefault();
            uploadArea.classList.add("drag-over");
        });

        uploadArea.addEventListener("dragleave", () => {
            uploadArea.classList.remove("drag-over");
        });

        uploadArea.addEventListener("drop", event => {

            event.preventDefault();
            uploadArea.classList.remove("drag-over");

            const files = event.dataTransfer.files;

            if (files.length > 0) {
                handleFile(files[0]);
            }
        });
    }

    // Document search and status filtering
    const documentSearch =
        document.getElementById("documentSearch");

    const documentStatusFilter =
        document.getElementById("documentStatusFilter");

    function filterDocuments() {

        const searchTerm = documentSearch
            ? documentSearch.value.trim().toLowerCase()
            : "";

        const selectedStatus = documentStatusFilter
            ? documentStatusFilter.value
            : "all";

        const cards = document.querySelectorAll(".document-card");

        cards.forEach(card => {

            const filename = card.dataset.filename || "";
            const status = card.dataset.status || "";

            const matchesSearch =
                filename.includes(searchTerm);

            const matchesStatus =
                selectedStatus === "all" ||
                status === selectedStatus;

            card.style.display =
                matchesSearch && matchesStatus
                    ? ""
                    : "none";
        });
    }

    if (documentSearch) {
        documentSearch.addEventListener(
            "input",
            filterDocuments
        );
    }

    if (documentStatusFilter) {
        documentStatusFilter.addEventListener(
            "change",
            filterDocuments
        );
    }

    // Initial dashboard loading
    loadDocuments();
    loadStats();

    // =====================================
    // AI PDF CHAT FUNCTIONALITY
    // =====================================

    const chatContainer = document.getElementById("chatContainer");
    const chatMessages = document.getElementById("chatMessages");
    const questionInput = document.getElementById("questionInput");
    const sendQuestionBtn = document.getElementById("sendQuestionBtn");

    if (chatContainer && chatMessages && questionInput && sendQuestionBtn) {

        const documentId = Number(chatContainer.dataset.documentId);
        let sessionId = null;

        // Create and display a chat message
        function addMessage(role, content, sources = []) {

            const message = document.createElement("div");

            message.className =
                role === "user"
                    ? "message user-message"
                    : "message assistant-message";

            const avatar = document.createElement("div");
            avatar.className = "message-avatar";

            const icon = document.createElement("i");

            icon.className =
                role === "user"
                    ? "fas fa-user"
                    : "fas fa-brain";

            avatar.appendChild(icon);

            const messageContent = document.createElement("div");
            messageContent.className = "message-content";

            const heading = document.createElement("strong");
            heading.textContent =
                role === "user" ? "You" : "PDFMind AI";

            const paragraph = document.createElement("div");
paragraph.className = "markdown-content";

if (role === "assistant" &&
    typeof marked !== "undefined" &&
    typeof DOMPurify !== "undefined") {

    paragraph.innerHTML = DOMPurify.sanitize(
        marked.parse(content)
    );

} else {
    paragraph.textContent = content;
}

            messageContent.appendChild(heading);
            messageContent.appendChild(paragraph);

            // Display source page references
            if (sources.length > 0) {

                const sourceContainer = document.createElement("div");
                sourceContainer.className = "message-sources";

                const sourceTitle = document.createElement("strong");
                sourceTitle.textContent = "Sources: ";
                sourceContainer.appendChild(sourceTitle);

                const uniquePages = [
                    ...new Set(sources.map(source => source.page))
                ];

                uniquePages.forEach(page => {

    const source = document.createElement("a");

    source.className = "source-badge";
    source.textContent = "Page " + page;

    source.href = `/api/documents/${chatContainer.dataset.documentId}/preview#page=${page}`;

    source.target = "_blank";
    source.rel = "noopener noreferrer";

    sourceContainer.appendChild(source);
});

                messageContent.appendChild(sourceContainer);
            }

            // Add Copy button for AI answers
if (role === "assistant") {

    const copyButton = document.createElement("button");

    copyButton.className = "copy-answer-btn";
    copyButton.innerHTML = '<i class="fas fa-copy"></i> Copy';

    copyButton.addEventListener("click", async () => {

        try {
            await navigator.clipboard.writeText(content);

            copyButton.innerHTML =
                '<i class="fas fa-check"></i> Copied!';

            setTimeout(() => {
                copyButton.innerHTML =
                    '<i class="fas fa-copy"></i> Copy';
            }, 2000);

        } catch (error) {
            alert("Unable to copy answer.");
        }

    });

    messageContent.appendChild(copyButton);
}

message.appendChild(avatar);
message.appendChild(messageContent);

            chatMessages.appendChild(message);

            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        // Show temporary loading message
        function showLoading() {

            const loading = document.createElement("div");
            loading.id = "chatLoading";
            loading.className = "message assistant-message";

            const paragraph = document.createElement("p");
            paragraph.textContent = "PDFMind AI is thinking...";

            loading.appendChild(paragraph);
            chatMessages.appendChild(loading);

            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        function removeLoading() {

            const loading = document.getElementById("chatLoading");

            if (loading) {
                loading.remove();
            }
        }

        // Send question to FastAPI
        
async function sendQuestion() {

    const question = questionInput.value.trim();

    // Validate question
    if (!question) {
        questionInput.focus();
        return;
    }

    // Validate document ID
    if (!Number.isInteger(documentId) || documentId <= 0) {
        addMessage("assistant", "Invalid document ID. Please reopen your document.");
        return;
    }

    // Display user's question
    addMessage("user", question);

    questionInput.value = "";
    questionInput.disabled = true;
    sendQuestionBtn.disabled = true;

    showLoading();

    try {

        const response = await fetch("/api/chat/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                document_id: documentId,
                question: question,
                session_id: sessionId
            })
        });

        // Safely parse server response
        let result;

        try {
            result = await response.json();
        } catch {
            throw new Error("The server returned an invalid response.");
        }

        // Handle HTTP errors
        if (!response.ok) {
            const detail = result.detail;

            throw new Error(
                typeof detail === "string"
                    ? detail
                    : "Unable to generate an answer. Please try again."
            );
        }

        // Validate successful response
        if (typeof result.answer !== "string" || !result.answer.trim()) {
            throw new Error("The AI returned an empty answer. Please try again.");
        }

        // Save session ID
        sessionId = result.session_id;

        // Display AI response and sources
        addMessage(
            "assistant",
            result.answer,
            Array.isArray(result.sources) ? result.sources : []
        );

    } catch (error) {

        console.error("Chat Error:", error);

        let errorMessage = error.message;

        if (error instanceof TypeError) {
            errorMessage =
                "Unable to connect to the server. Please check whether the backend is running.";
        }

        addMessage(
            "assistant",
            "⚠️ " + (errorMessage || "Something went wrong. Please try again.")
        );

    } finally {

        // Always remove loading indicator
        removeLoading();

        // Restore input controls
        questionInput.disabled = false;
        sendQuestionBtn.disabled = false;

        questionInput.focus();
    }
}

        // Load previous chat history
        
        // Load and display previous chat sessions
        async function loadChatHistory() {

            try {

                const response = await fetch(
                    `/api/chat/documents/${documentId}/sessions`
                );

                if (!response.ok) {
                    throw new Error("Unable to load chat history.");
                }

                const result = await response.json();

                const historyList =
                    document.getElementById("chatHistoryList");

                if (!historyList) return;

                historyList.replaceChildren();

                if (!result.sessions || result.sessions.length === 0) {

                    const empty = document.createElement("p");
                    empty.textContent = "No previous conversations yet.";
                    empty.className = "history-empty";

                    historyList.appendChild(empty);
                    return;
                }

                // Display each session
                result.sessions.forEach((session, index) => {

                    const button = document.createElement("button");

                    button.className = "history-item";
                    button.textContent =
                        session.title || "New Conversation";

                    button.addEventListener("click", () => {

                        // Restore selected session
                        sessionId = session.session_id;

                        // Remove previous messages
                        chatMessages.replaceChildren();

                        // Load selected conversation
                        session.messages.forEach(message => {

                            addMessage(
                                message.role,
                                message.content
                            );

                        });

                        // Highlight selected session
                        document.querySelectorAll(".history-item")
                            .forEach(item => {
                                item.classList.remove("active");
                            });

                        button.classList.add("active");

                    });

                    historyList.appendChild(button);

                    // Automatically select latest session
                    if (index === 0) {
                        button.click();
                    }

                });

            } catch (error) {

                console.error("Chat history error:", error);

            }
        }


        // Load saved conversation when chat page opens
        loadChatHistory();

        sendQuestionBtn.addEventListener("click", sendQuestion);

        // Enter sends; Shift + Enter creates a new line
        questionInput.addEventListener("keydown", event => {

            if (event.key === "Enter" && !event.shiftKey) {

                event.preventDefault();
                sendQuestion();
            }
        });
    }

});
