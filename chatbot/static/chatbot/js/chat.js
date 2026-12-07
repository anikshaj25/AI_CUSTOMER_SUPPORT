
const userInput = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");
const chatMessages = document.getElementById("chatMessages");
const newChatButton = document.getElementById("newChatButton");

// Store the current conversation ID
let sessionId = null;
let customerName = null;
let customerEmail = null;

// Display messages
function displayMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.classList.add("message");

    messageDiv.classList.add(
        sender === "user" ? "user-message" : "bot-message"
    );

    const contentDiv = document.createElement("div");

    contentDiv.classList.add("message-content");
    contentDiv.textContent = message;

    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Start a new chat
function startNewChat() {

    sessionId = null;
    customerName = null;
    customerEmail = null;

    chatMessages.innerHTML = "";

    displayMessage(
        "Hello! Welcome to AI Customer Support. How can I help you today?",
        "bot"
    );

    userInput.value = "";

    userInput.focus();

}



// Send message to Django
async function sendMessage() {

    const message = userInput.value.trim();

    if (message === "") {
        return;
    }

    // Ask for customer details when starting a new conversation
    if (!sessionId && !customerName) {

        customerName = prompt("Please enter your full name:");

        if (!customerName || !customerName.trim()) {
            customerName = null;
            return;
        }

        customerName = customerName.trim();

        customerEmail = prompt("Please enter your email address:");

        if (!customerEmail || !customerEmail.trim()) {
            customerName = null;
            customerEmail = null;
            return;
        }

        customerEmail = customerEmail.trim();
    }

    displayMessage(message, "user");

    userInput.value = "";
    sendButton.disabled = true;
    newChatButton.disabled = true;

    try {

        const csrfToken = document.querySelector(
            '[name=csrfmiddlewaretoken]'
        ).value;

        const response = await fetch("/chatbot/send-message/", {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },

            body: JSON.stringify({
                message: message,
                session_id: sessionId,
                customer_name: customerName,
                customer_email: customerEmail
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong");
        }

        // Save session ID for the next message
        sessionId = data.session_id;

        // Display Django response
        displayMessage(data.reply, "bot");
        // Refresh chat history
        await loadChatHistory();
    }

    catch (error) {

        console.error("Error:", error);

        displayMessage(
            "Sorry, something went wrong. Please try again.",
            "bot"
        );

    }

    finally {
        sendButton.disabled = false;
        newChatButton.disabled = false;
        userInput.focus();
    }
}


newChatButton.addEventListener("click", startNewChat);


// Send button
sendButton.addEventListener("click", sendMessage);


// Enter key
userInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});


// Load all previous conversations
async function loadChatHistory() {

    const chatHistory = document.getElementById("chatHistory");

    try {

        const response = await fetch("/chatbot/get-chat-history/");
        const data = await response.json();

        chatHistory.innerHTML = "";

        if (data.history.length === 0) {
            chatHistory.innerHTML =
                '<p class="empty-history">No previous chats</p>';
            return;
        }

        data.history.forEach(chat => {

            const historyItem = document.createElement("div");

            historyItem.classList.add("history-item");

            historyItem.textContent = chat.title;

            historyItem.title = chat.created_at;

            historyItem.addEventListener("click", function () {
                loadPreviousChat(chat.session_id);
            });

            chatHistory.appendChild(historyItem);

        });

    }

    catch (error) {

        console.error("Chat history error:", error);

        chatHistory.innerHTML =
            '<p class="empty-history">Unable to load chat history</p>';

    }
}

// Load a selected previous conversation
async function loadPreviousChat(chatId) {

    try {

        const response = await fetch(`/load-chat/${chatId}/`);

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load conversation");
        }

        // Set the selected conversation ID
        sessionId = data.session_id;

        // Clear current messages
        chatMessages.innerHTML = "";

        // Display all saved messages
        data.messages.forEach(message => {

            displayMessage(
                message.message,
                message.sender
            );

        });

    }

    catch (error) {

        console.error("Load chat error:", error);

        alert("Unable to load this conversation.");

    }

}


// Load history when page opens
loadChatHistory();