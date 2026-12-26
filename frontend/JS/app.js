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
        addMessage(data.response, "assistant", data.pending_action)
    } catch(error) {
        console.error("chat API error:", error)
        addMessage("I couldn't connect to the backend. Please check whether the server is running.", "assistant")
    }
}

function addMessage(content, sender, pendingAction = null) {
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

    if(sender === "assistant" && pendingAction) {
        const confirmationBox = document.createElement("div")
        confirmationBox.classList.add("confirmation-box")

        const details = document.createElement("p")
        
        const actionLabels = {
            terminate_process: "Terminate",
            suspend_process: "Suspend",
            resume_process: "Resume"
        }

        const actionLabel = actionLabels[pendingAction.action] || "Perform action"

        details.textContent = `${actionLabel} '${pendingAction.name}' (PID: ${pendingAction.pid})?`

        const confirmButton = document.createElement("button")
        confirmButton.textContent = "Confirm"
        confirmButton.classList.add("confirm-action-button")

        const cancelButton = document.createElement("button")
        cancelButton.textContent = "Cancel"
        cancelButton.classList.add("cancel-action-button")

        confirmButton.addEventListener('click', async () => {
            confirmButton.disabled = true
            cancelButton.disabled = true

            await confirmProcessAction(
                pendingAction.token,
                confirmButton,
                cancelButton
            )
        })

        cancelButton.addEventListener('click', async () => {
            confirmButton.disabled = true
            cancelButton.disabled = true

            try {
                const response = await fetch(
                    "http://127.0.0.1:8000/system/processes/cancel",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            token: pendingAction.token
                        })
                    }
                )

                if(!response.ok) {
                    throw new Error("could not cancel the request")
                }

                details.textContent = "Process operation request cancelled."
                confirmButton.remove()
                cancelButton.remove()
            } catch(error) {
                details.textContent = error.message
                confirmButton.disabled = false
                cancelButton.disabled = false
            }
        })

        confirmationBox.appendChild(details)
        confirmationBox.appendChild(confirmButton)
        confirmationBox.appendChild(cancelButton)

        messageElement.appendChild(confirmationBox)
    }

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

async function confirmProcessAction(
    token,
    confirmButton,
    cancelButton
) {
    try {
        const response = await fetch(
            "http://127.0.0.1:8000/system/processes/confirm",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({token})
            }
        )

        const data = await response.json()

        if(!response.ok) {
            throw new Error(data.detail || "Process operation failed.")
        }

        const actionLabels = {
            terminated: "terminated",
            suspended: "suspended",
            resumed: "resumed"
        }

        const resultLabel = actionLabels[data.status] || "updated"

        addMessage(
            `Process ${data.name} (PID: ${data.pid}) was ${resultLabel} successfully.`,
            "assistant"
        )

        confirmButton.closest(".confirmation-box").remove()
    } catch(error) {
        console.error("process action error:", error)

        const confirmationBox = confirmButton.closest(".confirmation-box")
        const details = confirmationBox.querySelector("p")

        details.textContent = `Operation failed: ${error.message}`

        confirmButton.remove()
        cancelButton.remove()
    }
}