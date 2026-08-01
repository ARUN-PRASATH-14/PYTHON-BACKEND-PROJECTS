<p align="center">

# 💬 NammaChat

### Modern Open-Source Real-Time Messaging Platform

**Secure • Fast • Real-Time • Open Source**

🌐 **Live Demo:** https://nammachat-rose.vercel.app

</p>

---

# 🚀 Overview

NammaChat is a modern real-time messaging platform built with **FastAPI**, **MongoDB Atlas**, **WebSockets**, and **Vanilla JavaScript**. It enables registered users to communicate instantly with secure authentication, real-time messaging, media sharing, and a responsive user interface.

The project follows a production-inspired architecture with modular backend design, JWT authentication, asynchronous APIs, and persistent cloud storage.

---

# ✨ What We Have Implemented

### 🔐 Authentication & Security

- User Registration & Login
- JWT Authentication
- BCrypt Password Hashing
- Protected API Routes
- Secure WebSocket Authentication
- Input Validation
- XSS Protection

---

### 💬 Real-Time Messaging

- One-to-One Messaging
- Native WebSocket Communication
- Live Message Delivery
- Conversation History
- Read Receipts
- Message Delivery Status
- In-Chat Keyword Search

---

### 👤 User Features

- Search Registered Users
- Editable User Profile
- Custom Status
- Online / Offline Presence
- Last Seen

---

### 📎 File Sharing

- Image Upload
- PDF Upload
- Drag & Drop Upload
- File Preview
- Download Files
- Blob URL PDF Viewer

---

### 🖼 User Experience

- Modern Glassmorphism UI
- Responsive Design
- GSAP Animations
- Emoji Support
- Image Lightbox Viewer
- Browser Notifications
- Toast Notifications

---

# 🏗 Technical Highlights

- ⚡ Native WebSockets for real-time communication
- 🔄 Async FastAPI backend
- ☁ MongoDB Atlas cloud database
- 🔐 JWT-based authentication
- 🔑 BCrypt password hashing
- 📦 Modular backend architecture
- 📂 Deterministic conversation IDs
- 🔔 Browser notification system
- 🎵 Web Audio API notification sounds

---

# 🛠 Tech Stack

### Frontend

- HTML5
- CSS3
- JavaScript (ES6)
- GSAP
- Web Audio API

### Backend

- FastAPI
- Uvicorn
- Native WebSockets
- Python AsyncIO
- JWT
- Passlib (BCrypt)
- Pydantic

### Database

- MongoDB Atlas
- Motor (Async MongoDB Driver)

### Deployment

- Vercel
- Render

---

# 📂 Architecture

```text
Client (Browser)
        │
        ▼
HTML • CSS • JavaScript
        │
 REST API + WebSockets
        │
        ▼
FastAPI Backend
   │             │
   ▼             ▼
MongoDB Atlas   WebSocket Manager
```

---

# 📌 Current Features

✅ Secure Authentication

✅ One-to-One Messaging

✅ Real-Time Chat

✅ User Search

✅ Online / Offline Status

✅ Last Seen

✅ Image Sharing

✅ PDF Sharing

✅ Drag & Drop Upload

✅ Read Receipts

✅ Delivery Status

✅ Emoji Support

✅ Browser Notifications

---

# 🚀 Future Roadmap

- Group Chats
- Voice Messages
- Video Sharing
- Message Reactions
- Pinned Messages
- End-to-End Encryption (E2EE)
- WebRTC Audio & Video Calling
- Push Notifications
- Mobile Application

---

# ⚙ Installation

```bash
git clone https://github.com/ARUN-PRASATH-14/NammaChat.git

cd NammaChat

pip install -r requirements.txt

uvicorn main:app --reload
```

---

# 🤝 Contributing

Contributions, feature requests, and bug reports are always welcome.

Feel free to fork the repository and submit a Pull Request.

---

# 👨‍💻 Author

**Arun Prasath C**

Computer Science Engineering Student

Backend Development • Python • AI/ML • Modern Software Engineering

💻 GitHub

https://github.com/ARUN-PRASATH-14

💼 LinkedIn

https://www.linkedin.com/in/arun-prasath-c

---

<p align="center">

⭐ If you like NammaChat, consider giving this repository a Star!

Made with ❤️ using FastAPI, MongoDB & WebSockets.

</p>
