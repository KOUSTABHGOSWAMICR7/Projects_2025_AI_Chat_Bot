const chatbox = document.getElementById('chatbox');
const form = document.getElementById('chat-form');
const input = document.getElementById('user-input');
const sendButton = form.querySelector('button');
let waiting = false;

function addMessage(text, sender) {
    const message = document.createElement('p');
    message.className = `message ${sender}`;
    message.textContent = text; // plain text, so a message can never run code
    chatbox.append(message);
    chatbox.scrollTop = chatbox.scrollHeight;
    return message;
}

async function ask(text) {
    if (waiting) return;
    waiting = true;
    sendButton.disabled = true;
    addMessage(text, 'user');
    const answer = addMessage('…', 'bot');

    try {
        const response = await fetch('/get_response', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        const data = await response.json();
        answer.textContent = data.response || data.error;
    } catch (error) {
        answer.textContent = 'I could not reach the server. Check that it is running, then try again.';
    }

    chatbox.scrollTop = chatbox.scrollHeight;
    waiting = false;
    sendButton.disabled = false;
}

// A form also sends when you press Enter.
form.addEventListener('submit', function(event) {
    event.preventDefault();
    const text = input.value.trim();
    if (!text || waiting) return;
    input.value = '';
    ask(text);
});

document.getElementById('suggestions').addEventListener('click', function(event) {
    if (event.target.matches('button')) {
        ask(event.target.textContent);
    }
});
