const SUGGESTIONS = ['Apply Gatepass', 'Check Status', 'Raise Complaint', 'QR Code Help', 'Hostel Rules'];

class ChatbotWidget {
  constructor() {
    this.open = false;
    this.el = {};
    this.storageKey = `chat_history_${(getRole?.() || 'guest').toLowerCase()}`;
    this.init();
  }

  init() {
    this.injectHTML();
    this.bindEvents();
    this.restoreHistory();
    if (!this.hasMessages()) {
      this.persistBotMessage(
        "Hi! I'm your Hostel Assistant.\n\nI can help with gatepasses, QR usage, complaint tracking, hostel rules, and role-based workflows."
      );
    }
  }

  injectHTML() {
    const div = document.createElement('div');
    div.innerHTML = `
      <button class="chatbot-fab" id="chatFab" aria-label="Open chat assistant">
        💬
        <span class="fab-badge" id="fabBadge">1</span>
      </button>

      <div class="chatbot-window" id="chatWindow">
        <div class="chat-header">
          <div class="chat-header-avatar">🤖</div>
          <div class="chat-header-info">
            <h4>Hostel Assistant</h4>
            <p>● Online</p>
          </div>
          <button class="chat-header-close" id="chatClose" aria-label="Close">✕</button>
        </div>

        <div class="chat-suggestions" id="chatSuggestions">
          ${SUGGESTIONS.map(s => `<span class="suggestion-chip" data-msg="${s}">${s}</span>`).join('')}
        </div>

        <div class="chat-messages" id="chatMessages"></div>

        <div class="chat-input-area">
          <textarea class="chat-input" id="chatInput" placeholder="Ask a hostel-related question..." rows="1"></textarea>
          <button class="chat-send" id="chatSend" aria-label="Send">➤</button>
        </div>
      </div>
    `;
    document.body.appendChild(div);

    this.el = {
      fab: document.getElementById('chatFab'),
      badge: document.getElementById('fabBadge'),
      window: document.getElementById('chatWindow'),
      close: document.getElementById('chatClose'),
      messages: document.getElementById('chatMessages'),
      input: document.getElementById('chatInput'),
      send: document.getElementById('chatSend'),
      suggestions: document.getElementById('chatSuggestions'),
    };
  }

  bindEvents() {
    this.el.fab.addEventListener('click', () => this.toggleWindow());
    this.el.close.addEventListener('click', () => this.closeWindow());
    this.el.send.addEventListener('click', () => this.sendMessage());

    this.el.input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this.sendMessage();
      }
    });

    this.el.input.addEventListener('input', () => {
      this.el.input.style.height = 'auto';
      this.el.input.style.height = Math.min(this.el.input.scrollHeight, 80) + 'px';
    });

    this.el.suggestions.addEventListener('click', e => {
      const chip = e.target.closest('.suggestion-chip');
      if (!chip) return;
      this.el.input.value = chip.dataset.msg;
      this.sendMessage();
    });
  }

  toggleWindow() {
    this.open ? this.closeWindow() : this.openWindow();
  }

  openWindow() {
    this.open = true;
    this.el.window.classList.add('open');
    this.el.fab.innerHTML = '✕';
    this.el.badge.style.display = 'none';
    setTimeout(() => this.el.input.focus(), 200);
  }

  closeWindow() {
    this.open = false;
    this.el.window.classList.remove('open');
    this.el.fab.innerHTML = '💬';
  }

  hasMessages() {
    return this.el.messages.children.length > 0;
  }

  addBotMessage(text, persist = false) {
    const div = document.createElement('div');
    div.className = 'chat-msg bot';
    div.innerHTML = `
      <div class="msg-avatar">🤖</div>
      <div class="msg-bubble">${this.formatText(text)}</div>
    `;
    this.el.messages.appendChild(div);
    this.scrollBottom();
    if (persist) this.saveMessage('bot', text);
  }

  addUserMessage(text, persist = false) {
    const div = document.createElement('div');
    div.className = 'chat-msg user';
    div.innerHTML = `
      <div class="msg-avatar">👤</div>
      <div class="msg-bubble">${this.escapeHtml(text)}</div>
    `;
    this.el.messages.appendChild(div);
    this.scrollBottom();
    if (persist) this.saveMessage('user', text);
  }

  persistBotMessage(text) {
    this.addBotMessage(text, true);
  }

  persistUserMessage(text) {
    this.addUserMessage(text, true);
  }

  showTyping() {
    const div = document.createElement('div');
    div.className = 'chat-msg bot';
    div.id = 'typingIndicator';
    div.innerHTML = `
      <div class="msg-avatar">🤖</div>
      <div class="chat-typing">
        <span class="typing-label">Bot is typing...</span>
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
      </div>
    `;
    this.el.messages.appendChild(div);
    this.scrollBottom();
  }

  removeTyping() {
    document.getElementById('typingIndicator')?.remove();
  }

  async sendMessage() {
    const text = this.el.input.value.trim();
    if (!text) return;

    this.el.input.value = '';
    this.el.input.style.height = 'auto';
    this.el.suggestions.style.display = 'none';
    this.persistUserMessage(text);

    if (!localStorage.getItem('access_token')) {
      this.persistBotMessage(
        'Please log in to use the Hostel Assistant fully. Once you sign in, I can help with gatepasses, complaints, QR support, and status tracking.'
      );
      this.el.input.focus();
      return;
    }

    this.showTyping();
    this.el.send.disabled = true;

    try {
      const res = await ChatbotAPI.send({
        message: text,
        role: getRole?.() || 'STUDENT',
      });
      this.removeTyping();
      this.persistBotMessage(res.data.reply);
    } catch (e) {
      this.removeTyping();
      if (e.response?.status === 401) {
        this.persistBotMessage(
          'Please log in again to continue using the Hostel Assistant.'
        );
      } else {
        this.persistBotMessage('Chat service is temporarily unavailable. Please try again later.');
      }
    } finally {
      this.el.send.disabled = false;
      this.el.input.focus();
    }
  }

  saveMessage(sender, text) {
    const existing = this.readHistory();
    existing.push({ sender, text });
    localStorage.setItem(this.storageKey, JSON.stringify(existing.slice(-20)));
  }

  readHistory() {
    try {
      return JSON.parse(localStorage.getItem(this.storageKey) || '[]');
    } catch (e) {
      return [];
    }
  }

  restoreHistory() {
    const history = this.readHistory();
    history.forEach(item => {
      if (item.sender === 'user') {
        this.addUserMessage(item.text, false);
      } else {
        this.addBotMessage(item.text, false);
      }
    });
  }

  scrollBottom() {
    this.el.messages.scrollTop = this.el.messages.scrollHeight;
  }

  formatText(text) {
    return this.escapeHtml(text)
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\n/g, '<br>');
  }

  escapeHtml(text) {
    const d = document.createElement('div');
    d.appendChild(document.createTextNode(text));
    return d.innerHTML;
  }
}

function initChatbot() {
  if (typeof ChatbotAPI !== 'undefined' && !window._chatbot) {
    window._chatbot = new ChatbotWidget();
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initChatbot);
} else {
  initChatbot();
}
