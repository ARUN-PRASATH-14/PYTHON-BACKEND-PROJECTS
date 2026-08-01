const EmojiHandler = {
  init(inputElement, triggerBtn, popoverContainer) {
    if (!triggerBtn || !popoverContainer) return;

    // Toggle popover
    triggerBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      popoverContainer.classList.toggle("active");
    });

    document.addEventListener("click", (e) => {
      if (!popoverContainer.contains(e.target) && e.target !== triggerBtn) {
        popoverContainer.classList.remove("active");
      }
    });

    // Populate standard unicode emojis categorized
    const emojis = [
      "😀", "😃", "😄", "😁", "😆", "😅", "😂", "🤣", "😊", "😇",
      "🙂", "🙃", "😉", "😌", "😍", "🥰", "😘", "😗", "😙", "😚",
      "😋", "😛", "😝", "😜", "🤪", "🤨", "🧐", "🤓", "😎", "🤩",
      "🥳", "😏", "😒", "😞", "😔", "😟", "😕", "🙁", "☹️", "😣",
      "😖", "😫", "😩", "🥺", "😢", "😭", "😤", "😠", "😡", "🤬",
      "🤯", "😳", "🥵", "🥶", "😱", "😨", "😰", "😥", "😓", "🤗",
      "🤔", "🤭", "🤫", "🤥", "😶", "😐", "😑", "😬", "🙄", "😯",
      "😦", "😧", "😮", "😲", "🥱", "😴", "🤤", "😪", "😵", "🤐",
      "🥴", "🤢", "🤮", "🤧", "😷", "🤒", "🤕", "🤑", "🤠", "😈",
      "👿", "👹", "👺", "🤡", "💩", "👻", "💀", "☠️", "👽", "👾",
      "🤖", "🎃", "😺", "😸", "😹", "😻", "😼", "😽", "🙀", "😿",
      "😾", "👋", "🤚", "🖐️", "✋", "🖖", "👌", "🤏", "✌️", "🤞",
      "🤟", "🤘", "🤙", "👈", "👉", "👆", "🖕", "👇", "☝️", "👍",
      "👎", "✊", "👊", "🤛", "🤜", "👏", "🙌", "👐", "🤲", "🤝",
      "🙏", "✍️", "💅", "🤳", "💪", "🦾", "🦿", "🦵", "🦶", "👂",
      "🦻", "👃", "🧠", "🦷", "🦴", "👀", "👁️", "👅", "👄", "💋",
      "🩸", "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎",
      "💔", "❣️", "💕", "💞", "💓", "💗", "💖", "💘", "💝", "🔥",
      "✨", "🌟", "💫", "💥", "💢", "💦", "💧", "💤", "🎉", "🎊"
    ];

    let gridHtml = `<div style="padding: 12px; max-width: 320px; max-height: 280px; overflow-y: auto; display: grid; grid-template-columns: repeat(8, 1fr); gap: 6px; background: #1E293B; border: 1px solid #334155; border-radius: 12px;">`;
    emojis.forEach((emoji) => {
      gridHtml += `<button type="button" class="emoji-select-btn" style="font-size: 1.3rem; background: transparent; border: none; cursor: pointer; padding: 4px; border-radius: 6px; transition: background 0.15s;" data-emoji="${emoji}">${emoji}</button>`;
    });
    gridHtml += `</div>`;

    popoverContainer.innerHTML = gridHtml;

    popoverContainer.querySelectorAll(".emoji-select-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const emoji = btn.getAttribute("data-emoji");
        if (inputElement) {
          inputElement.value += emoji;
          inputElement.focus();
        }
        popoverContainer.classList.remove("active");
      });
    });
  }
};
