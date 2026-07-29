const chatBox = document.getElementById("chat-box");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-btn");

const conversationList = document.getElementById("conversation-list");
const newChatButton = document.getElementById("new-chat-btn");

let currentConversationId =
    sessionStorage.getItem("conversation_id");

// ------------------------------
// Utilities
// ------------------------------

function scrollBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}

function clearChat() {
    chatBox.innerHTML = "";
}

function disableInput() {
    sendButton.disabled = true;
    messageInput.disabled = true;
}

function enableInput() {
    sendButton.disabled = false;
    messageInput.disabled = false;
}

function formatDate(dateString) {

    const date = new Date(dateString);

    return date.toLocaleString();
}

// ------------------------------
// Message Rendering
// ------------------------------

function addMessage(role, message, failed = false) {

    const div = document.createElement("div");

    div.className =
        role === "user"
            ? "user-message"
            : "bot-message";

    if (failed)
        div.classList.add("failed");

    if (role === "user") {

        div.innerHTML = `
            <strong>You</strong>
            <p>${message}</p>
        `;

    } else {

        div.innerHTML = `
            <strong>AI</strong>

            <div class="markdown-body">

                ${marked.parse(message)}

            </div>
        `;
    }

    chatBox.appendChild(div);

    scrollBottom();
}

// ------------------------------
// Loading
// ------------------------------

function showLoading() {

    const loading = document.createElement("div");

    loading.id = "loading-message";

    loading.className = "loading";

    loading.innerHTML = "🤖 AI is typing...";

    chatBox.appendChild(loading);

    scrollBottom();
}

function removeLoading() {

    const loading = document.getElementById("loading-message");

    if (loading)
        loading.remove();
}

// ------------------------------
// Conversation List
// ------------------------------

async function loadConversationList() {

    const response =
        await fetch("/conversations");

    const conversations =
        await response.json();

    conversationList.innerHTML = "";

    conversations.forEach(conversation => {

        const item =
            document.createElement("div");

        item.className = "conversation-item";

        if (
            conversation.id === currentConversationId
        ) {
            item.classList.add("active");
        }

        item.innerHTML = `

            <div class="conversation-title">

                ${conversation.title || "New Chat"}

            </div>

            <div class="conversation-date">

                ${formatDate(conversation.updated_at)}

            </div>

            <button
                class="delete-btn"
                data-id="${conversation.id}"
            >
                🗑
            </button>

        `;

        item.addEventListener("click", () => {

            loadConversation(
                conversation.id
            );

        });

        conversationList.appendChild(item);
    });

    bindDeleteButtons();
}

// ------------------------------
// Load Messages
// ------------------------------

async function loadConversation(id) {

    currentConversationId = id;

    sessionStorage.setItem(
        "conversation_id",
        id
    );

    clearChat();

    const response =
        await fetch(
            `/conversations/${id}/messages`
        );

    const messages =
        await response.json();

    messages.forEach(message => {

        addMessage(
            message.role,
            message.content,
            message.status === "failed"
        );

    });

    loadConversationList();
}

// ------------------------------
// Delete Chat
// ------------------------------

function bindDeleteButtons() {

    document
        .querySelectorAll(".delete-btn")
        .forEach(button => {

            button.onclick = async function (event) {

                event.stopPropagation();

                if (
                    !confirm("Delete conversation?")
                )
                    return;

                await fetch(
                    `/conversations/${this.dataset.id}`,
                    {
                        method: "DELETE"
                    }
                );

                if (
                    this.dataset.id === currentConversationId
                ) {

                    currentConversationId = null;

                    sessionStorage.removeItem(
                        "conversation_id"
                    );

                    clearChat();
                }

                loadConversationList();

            };

        });
}

// ------------------------------
// New Chat
// ------------------------------

newChatButton.onclick = function () {

    currentConversationId = null;

    sessionStorage.removeItem(
        "conversation_id"
    );

    clearChat();

    addMessage(
        "assistant",
        "Hello 👋<br><br>How can I help you today?"
    );

    loadConversationList();

};

// ------------------------------
// Send Message
// ------------------------------

async function sendMessage() {

    const message =
        messageInput.value.trim();

    if (!message)
        return;

    addMessage(
        "user",
        message
    );

    messageInput.value = "";

    disableInput();

    showLoading();

    try {

        const response =
            await fetch(
                "/chat",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        message,

                        conversation_id:
                            currentConversationId

                    })
                }
            );

        removeLoading();

        const data =
            await response.json();

        if (!response.ok)
            throw new Error(
                data.detail
            );

        currentConversationId =
            data.conversation_id;

        sessionStorage.setItem(
            "conversation_id",
            currentConversationId
        );

        addMessage(
            "assistant",
            data.reply
        );

        loadConversationList();

    }
    catch (error) {

        removeLoading();

        addMessage(
            "assistant",
            "❌ " + error.message,
            true
        );

    }

    enableInput();

}

// ------------------------------
// Events
// ------------------------------

sendButton.addEventListener(
    "click",
    sendMessage
);

messageInput.addEventListener(
    "keypress",
    function (event) {

        if (event.key === "Enter")
            sendMessage();

    }
);

// ------------------------------
// Startup
// ------------------------------

async function init() {

    await loadConversationList();

    if (currentConversationId) {

        await loadConversation(
            currentConversationId
        );

    }

}

init();