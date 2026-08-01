const Auth = {
  setToken(token) {
    sessionStorage.setItem("nammachat_token", token);
  },

  getToken() {
    return sessionStorage.getItem("nammachat_token");
  },

  clearToken() {
    sessionStorage.removeItem("nammachat_token");
    sessionStorage.removeItem("nammachat_user");
  },

  setUser(user) {
    sessionStorage.setItem("nammachat_user", JSON.stringify(user));
  },

  getUser() {
    const data = sessionStorage.getItem("nammachat_user");
    return data ? JSON.parse(data) : null;
  },

  async fetchWithAuth(url, options = {}) {
    const token = this.getToken();
    if (!token) {
      window.location.href = "/login";
      return null;
    }

    const headers = options.headers || {};
    headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(url, { ...options, headers });
    if (res.status === 401) {
      this.clearToken();
      window.location.href = "/login";
      return null;
    }
    return res;
  },

  showError(elementId, message) {
    const el = document.getElementById(elementId);
    if (el) {
      el.textContent = message;
      el.style.display = "block";
      gsap.fromTo(el, { opacity: 0, y: -10 }, { opacity: 1, y: 0, duration: 0.3 });
    }
  }
};
