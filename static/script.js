// Get references to HTML elements
const chatBox = document.getElementById("chat-box");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-btn");


// ------------------------------
// Add a message to the chat window
// ------------------------------
function addMessage(sender, message) {

    const messageDiv = document.createElement("div");

    messageDiv.className =
        sender === "user" ? "user-message" : "bot-message";

    if (sender === "user") {

        messageDiv.innerHTML = `
            <strong>You:</strong>
            <p>${message}</p>
        `;

    } else {

        messageDiv.innerHTML = `
            <strong>AI:</strong>
            <div class="markdown-body">
                ${marked.parse(message)}
            </div>
        `;

    }

    chatBox.appendChild(messageDiv);

    chatBox.scrollTop = chatBox.scrollHeight;
}

// ------------------------------
// Show "AI is typing..."
// ------------------------------
function showLoading() {

    const loadingDiv = document.createElement("div");

    loadingDiv.className = "loading";
    loadingDiv.id = "loading-message";

    loadingDiv.innerHTML = "🤖 AI is typing...";

    chatBox.appendChild(loadingDiv);

    chatBox.scrollTop = chatBox.scrollHeight;
}


// ------------------------------
// Remove loading indicator
// ------------------------------
function removeLoading() {

    const loadingDiv = document.getElementById("loading-message");

    if (loadingDiv) {
        loadingDiv.remove();
    }
}


// ------------------------------
// Send message to backend
// ------------------------------
async function sendMessage() {

    const message = messageInput.value.trim();

    if (message === "") {
        alert("Please enter a message.");
        return;
    }

    // Display user message
    addMessage("user", message);

    // Clear input box
    messageInput.value = "";

    // Show loading message
    showLoading();

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });

        removeLoading();

        // Read the response body
        const data = await response.json();

        // If backend returned an error
        if (!response.ok) {
            throw new Error(data.detail || "Server Error");
        }

        // Success
        addMessage("bot", data.reply);

    }
    catch (error) {

        removeLoading();

        addMessage("bot", `❌ ${error.message}`);

        console.error(error);
    }
}
// ------------------------------
// Button Click
// ------------------------------
sendButton.addEventListener("click", sendMessage);


// ------------------------------
// Press Enter to Send
// ------------------------------
messageInput.addEventListener("keypress", function (event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});