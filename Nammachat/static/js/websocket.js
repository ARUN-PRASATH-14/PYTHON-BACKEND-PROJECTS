class WebSocketClient {
  constructor() {
    this.ws = null;
    this.listeners = {};
    this.reconnectTimer = null;
    this.reconnectInterval = 3000;
  }

  connect() {
    const token = Auth.getToken();
    if (!token) return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws?token=${encodeURIComponent(token)}`;

    this.ws = new WebSocket(wsUrl);

    this.ws.onopen = () => {
      console.log("[WS] Real-Time Connection Established");
      if (this.reconnectTimer) {
        clearTimeout(this.reconnectTimer);
        this.reconnectTimer = null;
      }
      this.emit("ws_connected", {});
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        const eventType = data.event || data.type;
        if (eventType) {
          this.emit(eventType, data);
        }
      } catch (err) {
        console.error("[WS] Error parsing JSON message:", err);
      }
    };

    this.ws.onclose = (event) => {
      console.warn("[WS] Connection lost. Reconnecting in 3s...", event.code);
      this.emit("ws_disconnected", {});
      this.reconnectTimer = setTimeout(() => this.connect(), this.reconnectInterval);
    };

    this.ws.onerror = (err) => {
      console.error("[WS] Error:", err);
    };
  }

  on(event, callback) {
    if (!this.listeners[event]) {
      this.listeners[event] = [];
    }
    this.listeners[event].push(callback);
  }

  emit(event, data) {
    if (this.listeners[event]) {
      this.listeners[event].forEach((cb) => cb(data));
    }
  }

  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
      return true;
    }
    return false;
  }

  sendMessage(recipient, content, replyToId = null, attachment = null) {
    return this.send({
      event: "send_message",
      recipient,
      content,
      reply_to_id: replyToId,
      attachment
    });
  }

  sendTyping(recipient) {
    return this.send({
      event: "typing",
      recipient
    });
  }

  sendStopTyping(recipient) {
    return this.send({
      event: "stop_typing",
      recipient
    });
  }

  sendSeen(conversationId, recipient) {
    return this.send({
      event: "message_seen",
      conversation_id: conversationId,
      recipient
    });
  }
}

const wsClient = new WebSocketClient();
