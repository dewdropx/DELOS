const chatForm = document.getElementById("chat-form")
const messageInput = document.getElementById("message-input")
const messagesContainer = document.getElementById("messages")
const welcomeScreen = document.querySelector(".welcome-screen")

chatForm.addEventListener('submit', (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();
    if(!message) return

    addMessage(message, "user")

    messageInput.value = ""
    messageInput.style.height = "auto"
    welcomeScreen.style.display = "none"

    requestAssistantResponse(message)
})

async function requestAssistantResponse(message) {
    try {
        const response = await fetch("http://127.0.0.1:8000/chat/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        })

        if(!response.ok) {
            throw new Error(`server returned ${response.status}`)
        }

        const data = await response.json()

        addMessage(data.response, "assistant")
    } catch(error) {
        console.error("chat API error:", error)

        addMessage("I couldn't connect to the backend. Please check whether the server is running.", "assistant")
    }
}

function addMessage(content, sender) {
    const messageElement = document.createElement("div")
    messageElement.classList.add("message", sender)

    const label = document.createElement("span")
    label.classList.add("message-label")
    label.textContent = sender === "user" ? "You" : "DELOS"

    const messageContent = document.createElement("div")
    messageContent.classList.add("message-content")

    if(sender === "assistant") {
        messageContent.innerHTML = DOMPurify.sanitize(
            marked.parse(content)
        )
    } else {
        messageContent.textContent = content
    }

    messageElement.appendChild(label)
    messageElement.appendChild(messageContent)

    messagesContainer.appendChild(messageElement)

    const conversation = document.querySelector(".conversation")

    conversation.scrollTo({
        top: conversation.scrollHeight,
        behavior: "smooth"
    })
}

messageInput.addEventListener('keydown', (event) => {
    if(event.key === "Enter" && !event.shiftKey) {
        event.preventDefault()
        chatForm.requestSubmit()
    }
})

messageInput.addEventListener('input', () => {
    messageInput.style.height = "auto"
    messageInput.style.height = Math.min(messageInput.scrollHeight, 140) + "px"
})