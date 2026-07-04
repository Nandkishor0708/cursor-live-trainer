(function () {
    let conversationId = null;
    let activeStreamAbort = null;

    const messagesEl = document.getElementById('chat-messages');
    const starterEl = document.getElementById('starter-questions');
    const form = document.getElementById('chat-form');
    const input = document.getElementById('message-input');
    const typingEl = document.getElementById('typing-indicator');
    const convListEl = document.getElementById('conversation-list');
    const newChatBtn = document.getElementById('new-chat-btn');
    const clearChatBtn = document.getElementById('clear-chat-btn');

    if (!form || !messagesEl) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const message = input.value.trim();
        if (!message) return;
        input.value = '';
        hideStarterQuestions();
        appendMessage('user', message);
        await sendMessage(message);
    });

    newChatBtn?.addEventListener('click', () => startNewChat());
    clearChatBtn?.addEventListener('click', () => clearAllConversations());

    convListEl?.addEventListener('click', async (e) => {
        const deleteBtn = e.target.closest('.delete-conversation-btn');
        if (deleteBtn) {
            e.preventDefault();
            e.stopPropagation();
            await deleteConversation(deleteBtn.dataset.id);
            return;
        }

        const row = e.target.closest('.conversation-row');
        if (row?.dataset.id) {
            await loadConversation(row.dataset.id);
        }
    });

    document.querySelectorAll('.starter-chip').forEach((chip) => {
        chip.addEventListener('click', () => {
            const question = chip.dataset.question;
            if (!question) return;
            input.value = question;
            form.dispatchEvent(new Event('submit'));
        });
    });

    loadConversations();
    updateStarterVisibility();

    function abortActiveStream() {
        if (activeStreamAbort) {
            activeStreamAbort.abort();
            activeStreamAbort = null;
        }
        typingEl?.classList.add('d-none');
    }

    function clearMessages() {
        messagesEl.querySelectorAll('.message').forEach((el) => el.remove());
    }

    async function startNewChat() {
        abortActiveStream();
        clearMessages();
        conversationId = null;
        updateStarterVisibility();

        try {
            const res = await fetch('/chat/conversations', { method: 'POST' });
            if (!res.ok) throw new Error('Failed to create conversation');
            const conv = await res.json();
            conversationId = conv.id;
        } catch (err) {
            conversationId = null;
        }

        await loadConversations();
        input?.focus();
    }

    async function clearAllConversations() {
        if (!confirm('Delete all conversations?')) return;
        abortActiveStream();
        await fetch('/chat/history', { method: 'DELETE' });
        conversationId = null;
        clearMessages();
        updateStarterVisibility();
        await loadConversations();
    }

    function hideStarterQuestions() {
        starterEl?.classList.add('d-none');
    }

    function updateStarterVisibility() {
        const hasMessages = messagesEl.querySelectorAll('.message').length > 0;
        if (hasMessages) {
            hideStarterQuestions();
        } else {
            starterEl?.classList.remove('d-none');
        }
    }

    async function sendMessage(message) {
        abortActiveStream();
        const abortController = new AbortController();
        activeStreamAbort = abortController;

        typingEl?.classList.remove('d-none');
        const assistantEl = appendMessage('assistant', '');
        const contentEl = assistantEl.querySelector('.message-content');
        let fullText = '';

        try {
            const res = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message,
                    conversation_id: conversationId,
                    stream: true,
                }),
                signal: abortController.signal,
            });

            if (!res.ok || !res.body) {
                throw new Error('Chat request failed');
            }

            const reader = res.body.getReader();
            const decoder = new TextDecoder();
            let buffer = '';
            let sources = [];
            let followUps = [];

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                buffer += decoder.decode(value, { stream: true });
                const parts = buffer.split('\n\n');
                buffer = parts.pop() || '';

                for (const part of parts) {
                    const lines = part.split('\n');
                    let event = 'message';
                    let data = '';
                    for (const line of lines) {
                        if (line.startsWith('event: ')) event = line.slice(7);
                        if (line.startsWith('data: ')) data = line.slice(6);
                    }
                    if (!data) continue;
                    const parsed = JSON.parse(data);

                    if (event === 'conversation_id') {
                        conversationId = parsed.conversation_id;
                    } else if (event === 'token') {
                        fullText += parsed.token;
                        contentEl.innerHTML = marked.parse(fullText);
                        highlightCode(contentEl);
                        messagesEl.scrollTop = messagesEl.scrollHeight;
                    } else if (event === 'sources') {
                        sources = parsed.sources || [];
                    } else if (event === 'follow_ups') {
                        followUps = parsed.questions || [];
                    } else if (event === 'done') {
                        addMessageExtras(assistantEl, sources, followUps, fullText);
                        await loadConversations();
                    }
                }
            }
        } catch (err) {
            if (err.name !== 'AbortError') {
                contentEl.textContent = 'Error: Failed to get response. Please try again.';
            }
        } finally {
            if (activeStreamAbort === abortController) {
                activeStreamAbort = null;
            }
            typingEl?.classList.add('d-none');
        }
    }

    function appendMessage(role, text) {
        const div = document.createElement('div');
        div.className = `message ${role}`;
        div.innerHTML = `<div class="message-content">${role === 'user' ? escapeHtml(text) : (text ? marked.parse(text) : '')}</div>`;
        messagesEl.appendChild(div);
        messagesEl.scrollTop = messagesEl.scrollHeight;
        return div;
    }

    function addMessageExtras(el, sources, followUps, text) {
        const extras = document.createElement('div');
        extras.className = 'message-extras';

        if (sources.length) {
            const srcDiv = document.createElement('div');
            srcDiv.className = 'sources';
            srcDiv.innerHTML = '<strong>Sources:</strong> ' + sources.map(s => {
                const location = s.section_heading
                    ? `${s.document_name} — ${s.section_heading}`
                    : s.document_name;
                return `<span class="badge bg-secondary source-badge">${escapeHtml(location)}</span>`;
            }).join('');
            extras.appendChild(srcDiv);
        }

        if (followUps.length) {
            const fuDiv = document.createElement('div');
            fuDiv.className = 'follow-ups';
            fuDiv.innerHTML = '<strong>Suggested:</strong> ';
            followUps.forEach(q => {
                const chip = document.createElement('span');
                chip.className = 'badge bg-info follow-up-chip';
                chip.textContent = q;
                chip.addEventListener('click', () => {
                    input.value = q;
                    form.dispatchEvent(new Event('submit'));
                });
                fuDiv.appendChild(chip);
            });
            extras.appendChild(fuDiv);
        }

        const actions = document.createElement('div');
        actions.className = 'message-actions';
        actions.innerHTML = `<button type="button" class="btn btn-sm btn-outline-secondary copy-btn"><i class="bi bi-clipboard"></i> Copy</button>`;
        actions.querySelector('.copy-btn').addEventListener('click', () => {
            navigator.clipboard.writeText(text);
        });
        extras.appendChild(actions);

        el.appendChild(extras);
        highlightCode(el);
    }

    async function loadConversations() {
        if (!convListEl) return;
        try {
            const res = await fetch('/chat/history');
            if (!res.ok) throw new Error('Failed to load conversations');
            const convs = await res.json();

            if (!convs.length) {
                convListEl.innerHTML = '<div class="text-muted small px-2 py-1">No conversations yet</div>';
                return;
            }

            convListEl.innerHTML = convs.map(c => `
                <div class="conversation-row ${c.id === conversationId ? 'active' : ''}" data-id="${c.id}">
                    <div class="conversation-item" title="${escapeHtml(c.title)}">${escapeHtml(c.title)}</div>
                    <button type="button" class="btn btn-sm btn-outline-danger delete-conversation-btn" title="Delete conversation" data-id="${c.id}" aria-label="Delete conversation">
                        <i class="bi bi-trash"></i>
                    </button>
                </div>
            `).join('');
        } catch (err) {
            convListEl.innerHTML = '<div class="text-danger small px-2 py-1">Could not load conversations</div>';
        }
    }

    async function deleteConversation(id) {
        if (!id || !confirm('Delete this conversation?')) return;

        abortActiveStream();
        const res = await fetch(`/chat/history?conversation_id=${encodeURIComponent(id)}`, {
            method: 'DELETE',
        });
        const body = await res.json();

        if (!res.ok || !body.success) {
            alert(body.message || 'Failed to delete conversation');
            return;
        }

        if (conversationId === id) {
            conversationId = null;
            clearMessages();
            updateStarterVisibility();
        }

        await loadConversations();
    }

    async function loadConversation(id) {
        if (conversationId === id && messagesEl.querySelectorAll('.message').length > 0) {
            return;
        }

        abortActiveStream();
        conversationId = id;

        const res = await fetch(`/chat/history?conversation_id=${encodeURIComponent(id)}`);
        if (!res.ok) {
            alert('Failed to load conversation');
            return;
        }

        const messages = await res.json();
        clearMessages();
        messages.forEach(m => {
            const el = appendMessage(m.role, m.content);
            if (m.role === 'assistant' && m.sources?.length) {
                addMessageExtras(el, m.sources, [], m.content);
            }
        });
        updateStarterVisibility();
        await loadConversations();
    }

    function escapeHtml(text) {
        const d = document.createElement('div');
        d.textContent = text;
        return d.innerHTML;
    }

    function highlightCode(el) {
        el.querySelectorAll('pre code').forEach(block => hljs.highlightElement(block));
    }
})();
