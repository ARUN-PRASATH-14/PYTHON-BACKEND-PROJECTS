window.openImageViewer = (src) => {
  const modal = document.getElementById("image-viewer-modal");
  const fullImg = document.getElementById("lightbox-full-img");
  const downloadBtn = document.getElementById("download-image-lightbox");
  if (modal && fullImg) {
    fullImg.src = src;
    if (downloadBtn) downloadBtn.href = src;
    modal.classList.add("active");
  }
};

// Convert base64 data URL to Blob URL and open in new tab
window.openFileInNewTab = (dataUrl) => {
  try {
    if (dataUrl.startsWith('data:')) {
      const [header, base64Data] = dataUrl.split(',');
      const mimeMatch = header.match(/data:([^;]+)/);
      const mime = mimeMatch ? mimeMatch[1] : 'application/octet-stream';
      const byteChars = atob(base64Data);
      const byteArrays = [];
      for (let offset = 0; offset < byteChars.length; offset += 512) {
        const slice = byteChars.slice(offset, offset + 512);
        const byteNumbers = new Array(slice.length);
        for (let i = 0; i < slice.length; i++) {
          byteNumbers[i] = slice.charCodeAt(i);
        }
        byteArrays.push(new Uint8Array(byteNumbers));
      }
      const blob = new Blob(byteArrays, { type: mime });
      const blobUrl = URL.createObjectURL(blob);
      window.open(blobUrl, '_blank');
    } else {
      window.open(dataUrl, '_blank');
    }
  } catch (e) {
    console.error('Error opening file:', e);
    window.open(dataUrl, '_blank');
  }
};


document.addEventListener("DOMContentLoaded", async () => {
  // Authentication Guard
  const currentUserObj = Auth.getUser();
  if (!currentUserObj || !Auth.getToken()) {
    window.location.href = "/login";
    return;
  }

  let currentUser = currentUserObj;

  // Initialize Audio & Push Notifications System
  if (typeof NotificationManager !== "undefined") {
    NotificationManager.init();
  }

  // App State
  let activeChatPartner = null;
  let activeConversationId = null;
  let replyingToMessage = null;
  let typingTimeout = null;
  let editingMessageId = null;
  let deletingMessageId = null;
  const fileUrlMap = {};  // msgId -> data URL for file attachments

  // UI Elements
  const myAvatarEl = document.getElementById("my-avatar");
  const myUsernameEl = document.getElementById("my-username");
  const myBioEl = document.getElementById("my-bio");

  const searchInputEl = document.getElementById("search-input");
  const searchResultsEl = document.getElementById("search-results");
  const conversationsListEl = document.getElementById("conversations-list");

  const emptyChatView = document.getElementById("empty-chat-view");
  const activeChatView = document.getElementById("active-chat-view");

  const headerAvatarEl = document.getElementById("header-avatar");
  const headerNameEl = document.getElementById("header-name");
  const headerStatusEl = document.getElementById("header-status");
  const headerBadgeEl = document.getElementById("header-badge");
  const typingIndicatorEl = document.getElementById("typing-indicator");

  const messagesContainer = document.getElementById("messages-container");
  const messageInput = document.getElementById("message-input");
  const sendBtn = document.getElementById("send-btn");
  const attachmentPreviewArea = document.getElementById("attachment-preview");

  // Profile Settings Elements & Handlers
  const profileModal = document.getElementById("profile-modal");
  const editProfileBtn = document.getElementById("edit-profile-btn");
  const closeProfileModalBtn = document.getElementById("close-profile-modal");
  const profileForm = document.getElementById("profile-form");

  editProfileBtn?.addEventListener("click", () => {
    const editUsernameInput = document.getElementById("edit-username");
    const editBioInput = document.getElementById("edit-bio");
    const editStatusInput = document.getElementById("edit-status");

    if (editUsernameInput) editUsernameInput.value = currentUser.username || "";
    if (editBioInput) editBioInput.value = currentUser.bio || "";
    if (editStatusInput) editStatusInput.value = currentUser.custom_status || "";

    profileModal?.classList.add("active");
  });

  closeProfileModalBtn?.addEventListener("click", () => {
    profileModal?.classList.remove("active");
  });

  profileModal?.addEventListener("click", (e) => {
    if (e.target === profileModal) {
      profileModal.classList.remove("active");
    }
  });

  profileForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const newUsername = document.getElementById("edit-username")?.value.trim();
    const newBio = document.getElementById("edit-bio")?.value.trim();
    const newStatus = document.getElementById("edit-status")?.value.trim();

    if (!newUsername) return;

    try {
      const res = await Auth.fetchWithAuth("/api/auth/profile", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: newUsername,
          bio: newBio,
          custom_status: newStatus
        })
      });

      if (res && res.ok) {
        const data = await res.json();
        const updatedUser = data.user || data;
        currentUser = updatedUser;
        Auth.setCurrentUser(updatedUser);
        renderMyProfile();
        profileModal?.classList.remove("active");
        if (typeof NotificationManager !== "undefined") {
          NotificationManager.showToast("Success", "Profile updated successfully!", updatedUser.profile_pic);
        }
      } else {
        const err = await res.json();
        alert(err.detail || "Failed to update profile");
      }
    } catch (err) {
      console.error("Profile save error:", err);
    }
  });

  // Render Logged-in User Profile Header
  function renderMyProfile() {
    if (myAvatarEl) myAvatarEl.src = currentUser.profile_pic || "/static/images/default-avatar.svg";
    if (myUsernameEl) myUsernameEl.textContent = currentUser.username;
    if (myBioEl) myBioEl.textContent = currentUser.bio || "Hey there! I am using Nammachat.";
  }
  renderMyProfile();

  // Fullscreen Image Lightbox Handlers
  const imageViewerModal = document.getElementById("image-viewer-modal");
  const closeImageViewerBtn = document.getElementById("close-image-viewer");

  window.openImageViewer = (src) => {
    const fullImg = document.getElementById("lightbox-full-img");
    const downloadBtn = document.getElementById("download-image-lightbox");
    if (imageViewerModal && fullImg) {
      fullImg.src = src;
      if (downloadBtn) downloadBtn.href = src;
      imageViewerModal.classList.add("active");
    }
  };

  closeImageViewerBtn?.addEventListener("click", () => {
    imageViewerModal?.classList.remove("active");
  });

  imageViewerModal?.addEventListener("click", (e) => {
    if (e.target === imageViewerModal) {
      imageViewerModal.classList.remove("active");
    }
  });

  // Initialize WebSockets
  wsClient.connect();

  // Load Initial Data
  await loadConversations();

  // ----------------------------------------------------
  // Emoji & File Attachment Elements
  // ----------------------------------------------------
  const emojiBtn = document.getElementById("emoji-btn");
  const emojiPopover = document.getElementById("emoji-popover");
  const attachBtn = document.getElementById("attach-btn");
  const fileInput = document.getElementById("file-input");
  const dragOverlay = document.getElementById("drag-overlay");

  if (emojiBtn && emojiPopover && messageInput) {
    EmojiHandler.init(messageInput, emojiBtn, emojiPopover);
  }

  attachBtn?.addEventListener("click", () => {
    fileInput?.click();
  });

  fileInput?.addEventListener("change", (e) => {
    if (e.target.files && e.target.files.length > 0) {
      FileHandler.uploadFile(e.target.files[0], (attachment) => {
        attachmentPreviewArea.innerHTML = `
          <div style="background: var(--bg-card); padding:8px 12px; border-radius:8px; display:flex; align-items:center; justify-content:space-between; margin-bottom:8px; border-left:3px solid var(--accent-purple);">
            <div><small style="color:var(--accent-purple);">Attachment Ready</small><br><span>📎 ${escapeHtml(attachment.original_name)} (${attachment.file_size_formatted})</span></div>
            <button type="button" id="clear-attach-btn" style="background:transparent; border:none; color:var(--text-muted); cursor:pointer;"><i class="fas fa-times"></i></button>
          </div>`;
        document.getElementById("clear-attach-btn")?.addEventListener("click", () => {
          FileHandler.clearAttachment();
          attachmentPreviewArea.innerHTML = "";
        });
      });
    }
  });

  if (dragOverlay) {
    FileHandler.initDragAndDrop(document.body, dragOverlay, (attachment) => {
      attachmentPreviewArea.innerHTML = `
        <div style="background: var(--bg-card); padding:8px 12px; border-radius:8px; display:flex; align-items:center; justify-content:space-between; margin-bottom:8px; border-left:3px solid var(--accent-purple);">
          <div><small style="color:var(--accent-purple);">Attachment Ready</small><br><span>📎 ${escapeHtml(attachment.original_name)} (${attachment.file_size_formatted})</span></div>
          <button type="button" id="clear-attach-btn" style="background:transparent; border:none; color:var(--text-muted); cursor:pointer;"><i class="fas fa-times"></i></button>
        </div>`;
      document.getElementById("clear-attach-btn")?.addEventListener("click", () => {
        FileHandler.clearAttachment();
        attachmentPreviewArea.innerHTML = "";
      });
    });
  }

  // Profile Settings Event Handlers
  editProfileBtn?.addEventListener("click", () => {
    document.getElementById("edit-username").value = currentUser.username;
    document.getElementById("edit-bio").value = currentUser.bio || "";
    document.getElementById("edit-status").value = currentUser.status || "";
    profileModal?.classList.add("active");
  });

  closeProfileModalBtn?.addEventListener("click", () => {
    profileModal?.classList.remove("active");
  });

  profileForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const newBio = document.getElementById("edit-bio").value.trim();
    const newStatus = document.getElementById("edit-status").value.trim();

    const res = await Auth.fetchWithAuth("/api/auth/profile", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bio: newBio, status: newStatus })
    });

    if (res && res.ok) {
      const data = await res.json();
      const updatedUser = data.user;
      currentUser = updatedUser;
      Auth.setUser(updatedUser);

      // If backend issued a new token (username changed), update it
      if (data.access_token) {
        Auth.setToken(data.access_token);
      }

      renderMyProfile();
      profileModal?.classList.remove("active");
      alert(data.message || "Profile updated successfully!");
    } else {
      const errData = await res.json().catch(() => ({}));
      alert(errData.detail || "Failed to update profile.");
    }
  });

  // ----------------------------------------------------
  // Load Conversations List
  // ----------------------------------------------------
  async function loadConversations() {
    const res = await Auth.fetchWithAuth("/api/chat/conversations");
    if (!res || !res.ok) return;
    const conversations = await res.json();

    conversationsListEl.innerHTML = "";
    if (conversations.length === 0) {
      conversationsListEl.innerHTML = `
        <div style="text-align:center; padding: 40px 20px; color: var(--text-muted);">
          <i class="fas fa-user-friends" style="font-size: 2.5rem; margin-bottom: 12px; opacity:0.5;"></i>
          <p>No active conversations yet.</p>
          <small>Use the search bar above to find friends!</small>
        </div>`;
      return;
    }

    conversations.forEach((conv) => {
      const other = conv.other_user;
      const isSelected = activeConversationId === conv.conversation_id;
      const div = document.createElement("div");
      div.className = `conv-item ${isSelected ? 'active' : ''}`;
      div.dataset.convId = conv.conversation_id;
      div.dataset.username = other.username;

      const timeStr = conv.last_message_timestamp
        ? new Date(conv.last_message_timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        : "";

      const badgeHtml = conv.unread_count > 0 ? `<span class="unread-count">${conv.unread_count}</span>` : "";

      div.innerHTML = `
        <div class="avatar-wrapper">
          <img class="avatar-img" src="${other.profile_pic || '/static/images/default-avatar.svg'}" alt="${other.username}">
          <span class="status-badge ${other.is_online ? 'status-online' : 'status-offline'}"></span>
        </div>
        <div class="conv-info">
          <div class="conv-top">
            <span class="conv-name">${other.username}</span>
            <span class="conv-time">${timeStr}</span>
          </div>
          <div class="conv-bottom">
            <span class="conv-preview">${escapeHtml(conv.last_message || 'No messages yet')}</span>
            ${badgeHtml}
          </div>
        </div>
      `;

      div.addEventListener("click", () => selectChatPartner(other));
      conversationsListEl.appendChild(div);
    });
  }

  // Select Chat Partner
  async function selectChatPartner(userObj) {
    activeChatPartner = userObj.username;
    
    // Deterministic Conversation ID
    const sorted = [currentUser.username, userObj.username].sort();
    activeConversationId = `${sorted[0]}_${sorted[1]}`;

    // Switch view
    emptyChatView.style.display = "none";
    activeChatView.style.display = "flex";

    // Header Updates
    headerAvatarEl.src = userObj.profile_pic || "/static/images/default-avatar.svg";
    headerNameEl.textContent = userObj.username;
    headerStatusEl.textContent = userObj.is_online ? "Online" : `Last seen ${new Date(userObj.last_seen || Date.now()).toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'})}`;
    headerBadgeEl.className = `status-badge ${userObj.is_online ? 'status-online' : 'status-offline'}`;
    typingIndicatorEl.style.display = "none";

    // Clear Previous Messages immediately to prevent conversation bleed
    messagesContainer.innerHTML = "";

    // Highlight active sidebar item
    document.querySelectorAll(".conv-item").forEach(item => {
      item.classList.toggle("active", item.dataset.convId === activeConversationId);
    });

    // Clear Search results
    searchResultsEl.innerHTML = "";
    searchResultsEl.style.display = "none";
    conversationsListEl.style.display = "block";

    // Handle Mobile drawer slide
    const chatSidebar = document.querySelector(".chat-sidebar");
    if (window.innerWidth <= 768 && chatSidebar) {
      chatSidebar.classList.add("mobile-hidden");
    }

    // Load Messages for current channel
    await loadMessages();

    // Send Seen notification
    wsClient.sendSeen(activeConversationId, activeChatPartner);
    await Auth.fetchWithAuth(`/api/chat/messages/${activeConversationId}/seen`, { method: "POST" });
    loadConversations();
  }

  // Mobile Back Button (Return to chats list)
  const mobileBackBtn = document.getElementById("mobile-back-btn");
  mobileBackBtn?.addEventListener("click", () => {
    const chatSidebar = document.querySelector(".chat-sidebar");
    if (chatSidebar) {
      chatSidebar.classList.remove("mobile-hidden");
    }
    emptyChatView.style.display = "flex";
    activeChatView.style.display = "none";
    activeChatPartner = null;
    activeConversationId = null;
  });

  // Load Messages from API (Race condition protected)
  async function loadMessages() {
    if (!activeConversationId) return;
    const targetConvId = activeConversationId;
    const res = await Auth.fetchWithAuth(`/api/chat/messages/${targetConvId}?limit=150`);
    if (!res || !res.ok) return;

    // Prevent race condition if user switched chat while request was in-flight
    if (activeConversationId !== targetConvId) return;

    const messages = await res.json();
    messagesContainer.innerHTML = "";

    messages.forEach((msg) => {
      renderSingleMessage(msg);
    });

    scrollToBottom();
  }

  function renderSingleMessage(msg) {
    // Avoid duplicate message rendering
    if (messagesContainer.querySelector(`[data-msg-id="${msg.id}"]`)) {
      return;
    }

    const isSent = msg.sender === currentUser.username;
    const msgId = msg.id;

    const wrapper = document.createElement("div");
    wrapper.className = `message-wrapper ${isSent ? 'sent' : 'received'}`;
    wrapper.dataset.msgId = msgId;

    let replyHtml = "";
    if (msg.reply_to) {
      replyHtml = `
        <div class="reply-snippet">
          <strong>@${msg.reply_to.sender}:</strong> ${escapeHtml(msg.reply_to.content)}
        </div>`;
    }

    let attachmentHtml = "";
    if (msg.attachment) {
      const att = msg.attachment;
      const token = Auth.getToken();
      const targetUrl = (att.file_url && att.file_url.startsWith("data:"))
        ? att.file_url
        : `/api/files/download/${att.file_id}?token=${encodeURIComponent(token)}`;

      if (att.file_type === "image") {
        fileUrlMap[msgId] = att.file_url;
        attachmentHtml = `
          <img src="${att.file_url}" class="attachment-img-preview img-open-btn" alt="Image" data-file-url-id="${msgId}">`;
      } else {
        const isDataUrl = targetUrl.startsWith('data:');
        if (isDataUrl) {
          fileUrlMap[msgId] = targetUrl;  // Store data URL in JS map
          attachmentHtml = `
            <div class="attachment-card file-open-btn" style="cursor:pointer;" data-file-url-id="${msgId}">
              <i class="fas fa-file-alt" style="font-size: 1.4rem; color: var(--accent-purple);"></i>
              <div>
                <div style="font-weight:600; font-size:0.85rem;">${escapeHtml(att.original_name)}</div>
                <div style="font-size:0.75rem; opacity:0.8;">${att.file_size_formatted}</div>
              </div>
              <i class="fas fa-external-link-alt" style="margin-left:auto;"></i>
            </div>`;
        } else {
          attachmentHtml = `
            <a href="${targetUrl}" target="_blank" class="attachment-card">
              <i class="fas fa-file-alt" style="font-size: 1.4rem; color: var(--accent-purple);"></i>
              <div>
                <div style="font-weight:600; font-size:0.85rem;">${escapeHtml(att.original_name)}</div>
                <div style="font-size:0.75rem; opacity:0.8;">${att.file_size_formatted}</div>
              </div>
              <i class="fas fa-download" style="margin-left:auto;"></i>
            </a>`;
        }
      }
    }

    const timeFormatted = new Date(msg.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    const statusIcon = isSent
      ? `<i class="fas ${msg.seen ? 'fa-check-double' : 'fa-check'}" style="color:${msg.seen ? '#60A5FA' : 'rgba(255,255,255,0.7)'}"></i>`
      : "";

    wrapper.innerHTML = `
      <div class="message-bubble">
        ${replyHtml}
        ${attachmentHtml}
        <div class="msg-content-text">${escapeHtml(msg.content)}</div>
        <div class="message-meta">
          <span>${timeFormatted}</span>
          ${msg.is_edited ? '<span>(edited)</span>' : ''}
          ${statusIcon}
        </div>
      </div>
      <div class="msg-actions">
        <button class="action-icon reply-btn" title="Reply"><i class="fas fa-reply"></i></button>
        ${isSent ? `<button class="action-icon edit-btn" title="Edit"><i class="fas fa-pencil-alt"></i></button>` : ''}
        ${isSent ? `<button class="action-icon delete-btn" title="Delete"><i class="fas fa-trash"></i></button>` : ''}
      </div>
    `;

    // Action Event Handlers
    const replyBtn = wrapper.querySelector(".reply-btn");
    if (replyBtn) {
      replyBtn.addEventListener("click", () => {
        replyingToMessage = { id: msgId, sender: msg.sender, content: msg.content };
        attachmentPreviewArea.innerHTML = `
          <div style="background: var(--bg-card); padding:8px 12px; border-radius:8px; display:flex; align-items:center; justify-content:space-between; margin-bottom:8px; border-left:3px solid var(--accent-purple);">
            <div><small style="color:var(--accent-purple);">Replying to @${msg.sender}</small><br><span>${escapeHtml(msg.content)}</span></div>
            <button type="button" id="cancel-reply" style="background:transparent; border:none; color:var(--text-muted); cursor:pointer;"><i class="fas fa-times"></i></button>
          </div>`;
        document.getElementById("cancel-reply")?.addEventListener("click", () => {
          replyingToMessage = null;
          attachmentPreviewArea.innerHTML = "";
        });
        messageInput.focus();
      });
    }

    const editBtn = wrapper.querySelector(".edit-btn");
    if (editBtn) {
      editBtn.addEventListener("click", () => {
        editingMessageId = msgId;
        const editMsgInput = document.getElementById("edit-msg-content");
        const editMsgModal = document.getElementById("edit-msg-modal");
        if (editMsgInput && editMsgModal) {
          editMsgInput.value = msg.content;
          editMsgModal.classList.add("active");
          editMsgInput.focus();
        }
      });
    }

    const deleteBtn = wrapper.querySelector(".delete-btn");
    if (deleteBtn) {
      deleteBtn.addEventListener("click", () => {
        deletingMessageId = msgId;
        const deleteMsgModal = document.getElementById("delete-msg-modal");
        if (deleteMsgModal) {
          deleteMsgModal.classList.add("active");
        }
      });
    }

    // Image preview click handler (opens full lightbox)
    const imgOpenBtn = wrapper.querySelector(".img-open-btn");
    if (imgOpenBtn) {
      imgOpenBtn.addEventListener("click", () => {
        const urlId = imgOpenBtn.dataset.fileUrlId;
        const imgUrl = fileUrlMap[urlId] || imgOpenBtn.src;
        openImageViewer(imgUrl);
      });
    }

    // File open button click handler (for base64 data URL files like PDFs)
    const fileOpenBtn = wrapper.querySelector(".file-open-btn");
    if (fileOpenBtn) {
      fileOpenBtn.addEventListener("click", () => {
        const urlId = fileOpenBtn.dataset.fileUrlId;
        const dataUrl = fileUrlMap[urlId];
        if (dataUrl) {
          openFileInNewTab(dataUrl);
        }
      });
    }

    messagesContainer.appendChild(wrapper);

    // GSAP Pop Animation
    gsap.fromTo(wrapper, { scale: 0.95, opacity: 0, y: 10 }, { scale: 1, opacity: 1, y: 0, duration: 0.2 });
  }

  function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  function escapeHtml(text) {
    if (!text) return "";
    return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  // Send Message Logic
  async function sendMessage(overrideAttachment = null) {
    const text = messageInput.value.trim();
    const attachment = overrideAttachment || FileHandler.selectedAttachment;

    if (!text && !attachment) return;
    if (!activeChatPartner) return;

    const replyId = replyingToMessage ? replyingToMessage.id : null;

    // Reset Input UI immediately (0ms user latency)
    messageInput.value = "";
    FileHandler.clearAttachment();
    replyingToMessage = null;
    attachmentPreviewArea.innerHTML = "";
    wsClient.sendStopTyping(activeChatPartner);

    // Try sending via WebSocket
    const sentViaWs = wsClient.sendMessage(activeChatPartner, text, replyId, attachment);

    // REST API fallback for instant delivery on Vercel
    if (!sentViaWs) {
      try {
        const res = await Auth.fetchWithAuth("/api/chat/messages/send", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            receiver: activeChatPartner,
            content: text,
            reply_to_id: replyId,
            attachment: attachment
          })
        });
        if (res && res.ok) {
          const msg = await res.json();
          renderSingleMessage(msg);
          scrollToBottom();
          loadConversations();
        }
      } catch (err) {
        console.error("Error sending message via fallback:", err);
      }
    }
  }

  // Fast 600ms Background Sync for Vercel Responsiveness
  setInterval(() => {
    if (activeConversationId) {
      loadMessagesSilently();
    }
    loadConversations();
  }, 600);

  async function loadMessagesSilently() {
    if (!activeConversationId) return;
    const targetConvId = activeConversationId;
    const res = await Auth.fetchWithAuth(`/api/chat/messages/${targetConvId}?limit=150`);
    if (!res || !res.ok) return;

    // Prevent race condition if user switched chat
    if (activeConversationId !== targetConvId) return;

    const messages = await res.json();
    const existingEls = Array.from(messagesContainer.querySelectorAll(".message-wrapper"));
    const existingMsgIds = new Set(existingEls.map(el => el.dataset.msgId));
    let hasNew = false;

    messages.forEach((msg) => {
      if (!existingMsgIds.has(msg.id)) {
        renderSingleMessage(msg);
        hasNew = true;
        if (msg.sender !== currentUser.username && typeof NotificationManager !== "undefined") {
          NotificationManager.notifyNewMessage(msg);
        }
      }
    });

    if (hasNew) {
      scrollToBottom();
    }
  }

  sendBtn.addEventListener("click", () => sendMessage());
  messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Typing Events
  messageInput.addEventListener("input", () => {
    if (!activeChatPartner) return;
    wsClient.sendTyping(activeChatPartner);

    if (typingTimeout) clearTimeout(typingTimeout);
    typingTimeout = setTimeout(() => {
      wsClient.sendStopTyping(activeChatPartner);
    }, 2000);
  });

  // In-Chat Search Handlers
  chatSearchBtn?.addEventListener("click", () => {
    inChatSearchBox.style.display = "block";
    inChatSearchInput.focus();
  });

  closeChatSearchBtn?.addEventListener("click", () => {
    inChatSearchBox.style.display = "none";
    inChatSearchInput.value = "";
    loadMessages();
  });

  inChatSearchInput?.addEventListener("input", () => {
    const query = inChatSearchInput.value.trim().toLowerCase();
    const msgEls = messagesContainer.querySelectorAll(".message-wrapper");
    msgEls.forEach(el => {
      const text = el.querySelector(".msg-content-text")?.textContent.toLowerCase() || "";
      if (!query || text.includes(query)) {
        el.style.display = "flex";
        el.style.opacity = "1";
      } else {
        el.style.display = "none";
      }
    });
  });

  // WebSocket Event Listeners
  wsClient.on("receive_message", (data) => {
    const msg = data.message;
    if (msg.sender !== currentUser.username && typeof NotificationManager !== "undefined") {
      NotificationManager.notifyNewMessage(msg, () => {
        if (msg.sender !== activeChatPartner) {
          selectChatPartner({ username: msg.sender });
        }
      });
    }

    if (msg.sender === activeChatPartner || msg.receiver === activeChatPartner) {
      renderSingleMessage(msg);
      scrollToBottom();
      wsClient.sendSeen(activeConversationId, activeChatPartner);
    }
    loadConversations();
  });

  wsClient.on("message_sent_ack", (data) => {
    const msg = data.message;
    if (msg.sender === activeChatPartner || msg.receiver === activeChatPartner) {
      renderSingleMessage(msg);
      scrollToBottom();
    }
    loadConversations();
  });

  // Search User Input Event
  let searchTimeout = null;
  searchInputEl.addEventListener("input", () => {
    const query = searchInputEl.value.trim();
    if (!query) {
      searchResultsEl.style.display = "none";
      conversationsListEl.style.display = "block";
      return;
    }

    if (searchTimeout) clearTimeout(searchTimeout);
    searchTimeout = setTimeout(async () => {
      const res = await Auth.fetchWithAuth(`/api/users/search?q=${encodeURIComponent(query)}`);
      if (!res || !res.ok) return;
      const users = await res.json();

      searchResultsEl.innerHTML = "";
      searchResultsEl.style.display = "block";
      conversationsListEl.style.display = "none";

      if (users.length === 0) {
        searchResultsEl.innerHTML = `<div style="padding:16px; color:var(--text-muted); text-align:center;">No users found</div>`;
        return;
      }

      users.forEach((user) => {
        const div = document.createElement("div");
        div.className = "conv-item";
        div.innerHTML = `
          <div class="avatar-wrapper">
            <img class="avatar-img" src="${user.profile_pic || '/static/images/default-avatar.svg'}" alt="${user.username}">
            <span class="status-badge ${user.is_online ? 'status-online' : 'status-offline'}"></span>
          </div>
          <div class="conv-info">
            <span class="conv-name">${user.username}</span>
            <span class="conv-preview">${escapeHtml(user.bio || 'Available')}</span>
          </div>
        `;
        div.addEventListener("click", () => selectChatPartner(user));
        searchResultsEl.appendChild(div);
      });
    }, 300);
  });

  // Edit Message Form Handlers
  const editMsgModal = document.getElementById("edit-msg-modal");
  const editMsgForm = document.getElementById("edit-msg-form");
  const closeEditMsgModal = document.getElementById("close-edit-msg-modal");
  const cancelEditMsgBtn = document.getElementById("cancel-edit-msg-btn");

  const closeEditModal = () => {
    editMsgModal?.classList.remove("active");
    editingMessageId = null;
  };
  closeEditMsgModal?.addEventListener("click", closeEditModal);
  cancelEditMsgBtn?.addEventListener("click", closeEditModal);

  editMsgForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!editingMessageId) return;
    const newText = document.getElementById("edit-msg-content").value.trim();
    if (!newText) return;

    const res = await Auth.fetchWithAuth(`/api/chat/messages/${editingMessageId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content: newText })
    });

    if (res && res.ok) {
      closeEditModal();
      loadMessages();
    }
  });

  // Delete Message Handlers
  const deleteMsgModal = document.getElementById("delete-msg-modal");
  const confirmDeleteMsgBtn = document.getElementById("confirm-delete-msg-btn");
  const closeDeleteMsgModal = document.getElementById("close-delete-msg-modal");
  const cancelDeleteMsgBtn = document.getElementById("cancel-delete-msg-btn");

  const closeDeleteModal = () => {
    deleteMsgModal?.classList.remove("active");
    deletingMessageId = null;
  };
  closeDeleteMsgModal?.addEventListener("click", closeDeleteModal);
  cancelDeleteModal?.addEventListener("click", closeDeleteModal);

  confirmDeleteMsgBtn?.addEventListener("click", async () => {
    if (!deletingMessageId) return;
    const res = await Auth.fetchWithAuth(`/api/chat/messages/${deletingMessageId}`, { method: "DELETE" });
    if (res && res.ok) {
      closeDeleteModal();
      loadMessages();
    }
  });

  // Logout Handler
  document.getElementById("logout-btn")?.addEventListener("click", async () => {
    await Auth.fetchWithAuth("/api/auth/logout", { method: "POST" });
    Auth.clearToken();
    window.location.href = "/login";
  });
});
