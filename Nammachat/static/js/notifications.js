const NotificationManager = {
  audioCtx: null,

  init() {
    // Unlock AudioContext on first user interaction (Mobile & Desktop browser security policy)
    const unlockAudio = () => {
      if (!this.audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) {
          this.audioCtx = new AudioContext();
          if (this.audioCtx.state === 'suspended') {
            this.audioCtx.resume();
          }
        }
      } else if (this.audioCtx.state === 'suspended') {
        this.audioCtx.resume();
      }
      document.removeEventListener('click', unlockAudio);
      document.removeEventListener('keydown', unlockAudio);
      document.removeEventListener('touchstart', unlockAudio);
    };

    document.addEventListener('click', unlockAudio);
    document.addEventListener('keydown', unlockAudio);
    document.addEventListener('touchstart', unlockAudio);

    // Request Web Notification permission
    if ("Notification" in window && Notification.permission === "default") {
      Notification.requestPermission();
    }
  },

  playChime() {
    try {
      if (!this.audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) this.audioCtx = new AudioContext();
      }
      if (!this.audioCtx) return;

      if (this.audioCtx.state === 'suspended') {
        this.audioCtx.resume();
      }

      const now = this.audioCtx.currentTime;

      // Tone 1: High crisp note (E6 - 1318.5 Hz)
      const osc1 = this.audioCtx.createOscillator();
      const gain1 = this.audioCtx.createGain();
      osc1.type = 'sine';
      osc1.frequency.setValueAtTime(1318.51, now);
      gain1.gain.setValueAtTime(0.15, now);
      gain1.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
      osc1.connect(gain1);
      gain1.connect(this.audioCtx.destination);
      osc1.start(now);
      osc1.stop(now + 0.15);

      // Tone 2: Warm resolving note (B6 - 1975.5 Hz)
      const osc2 = this.audioCtx.createOscillator();
      const gain2 = this.audioCtx.createGain();
      osc2.type = 'sine';
      osc2.frequency.setValueAtTime(1975.53, now + 0.08);
      gain2.gain.setValueAtTime(0.2, now + 0.08);
      gain2.gain.exponentialRampToValueAtTime(0.001, now + 0.35);
      osc2.connect(gain2);
      gain2.connect(this.audioCtx.destination);
      osc2.start(now + 0.08);
      osc2.stop(now + 0.35);

    } catch (e) {
      console.warn("Audio chime playback blocked or unsupported:", e);
    }
  },

  showToast(senderName, messageText, avatarUrl, onClickCallback) {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const toast = document.createElement("div");
    toast.className = "toast toast-custom-notification";
    toast.innerHTML = `
      <div class="toast-avatar">
        <img src="${avatarUrl || '/static/images/default-avatar.svg'}" alt="${senderName}">
      </div>
      <div class="toast-content">
        <div class="toast-sender">${senderName}</div>
        <div class="toast-msg">${messageText || 'Sent an attachment'}</div>
      </div>
      <button class="toast-close" title="Dismiss"><i class="fas fa-times"></i></button>
    `;

    toast.style.cursor = "pointer";
    toast.addEventListener("click", (e) => {
      if (!e.target.closest(".toast-close")) {
        if (onClickCallback) onClickCallback();
      }
      toast.remove();
    });

    const closeBtn = toast.querySelector(".toast-close");
    if (closeBtn) {
      closeBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        toast.remove();
      });
    }

    container.appendChild(toast);

    // Auto remove toast after 4 seconds
    setTimeout(() => {
      if (toast.parentNode) {
        toast.style.opacity = "0";
        toast.style.transform = "translateY(-10px)";
        setTimeout(() => toast.remove(), 300);
      }
    }, 4000);
  },

  notifyNewMessage(msg, onClickCallback) {
    // 1. Play synthesized sound chime
    this.playChime();

    // 2. Show glassmorphic toast notification
    const sender = msg.sender || "New Message";
    const content = msg.content || (msg.attachment ? "📎 Attachment" : "New message");
    const avatar = msg.sender_profile_pic || "/static/images/default-avatar.svg";

    this.showToast(sender, content, avatar, onClickCallback);

    // 3. Trigger Web Push / Browser Notification if in background
    if (document.hidden && "Notification" in window && Notification.permission === "granted") {
      try {
        const notif = new Notification(`Nammachat - Message from ${sender}`, {
          body: content,
          icon: avatar,
          tag: msg.id || "nammachat-msg"
        });
        notif.onclick = () => {
          window.focus();
          if (onClickCallback) onClickCallback();
          notif.close();
        };
      } catch (e) {
        console.warn("Desktop notification error:", e);
      }
    }
  }
};
