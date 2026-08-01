<p align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=6C63FF&height=250&section=header&text=NammaChat&fontSize=60&fontColor=ffffff&animation=fadeIn&fontAlignY=38"/>

</p>

<h1 align="center">💬 NammaChat</h1>

<p align="center">

### Modern Open-Source Real-Time Messaging Platform

Built with **FastAPI • MongoDB Atlas • WebSockets • Vanilla JavaScript**

</p>

<p align="center">

<img src="https://readme-typing-svg.demolab.com?font=Poppins&weight=600&size=22&duration=3000&pause=1000&center=true&vCenter=true&width=900&lines=Real-Time+Messaging;FastAPI+%2B+MongoDB+Atlas;Native+WebSockets;Modern+Glassmorphism+UI;Open+Source+Project"/>

</p>

<p align="center">

<a href="https://nammachat-rose.vercel.app">
<img src="https://img.shields.io/badge/🌐_Live_Demo-Visit-6C63FF?style=for-the-badge"/>
</a>

<img src="https://img.shields.io/badge/FastAPI-Async_API-009688?style=for-the-badge"/>

<img src="https://img.shields.io/badge/MongoDB-Atlas-47A248?style=for-the-badge"/>

<img src="https://img.shields.io/badge/WebSockets-Real_Time-orange?style=for-the-badge"/>

<img src="https://img.shields.io/badge/Open_Source-❤-red?style=for-the-badge"/>

<img src="https://img.shields.io/badge/Status-Active_Development-success?style=for-the-badge"/>

</p>

---

# 🚀 Overview

NammaChat is a production-inspired real-time messaging platform designed to demonstrate modern backend architecture, asynchronous communication, secure authentication, and responsive web application development.

The platform combines **FastAPI**, **MongoDB Atlas**, **Native WebSockets**, and **Vanilla JavaScript** to deliver instant messaging, secure file sharing, and a modern communication experience.

---

# ✨ Core Features

## 💬 Real-Time Communication

- Native WebSocket communication
- One-to-one messaging
- Instant message synchronization
- Conversation history
- Read receipts
- Delivery status
- In-chat keyword search
- Automatic reconnection handling

---

## 🔐 Authentication & Security

- JWT Authentication
- BCrypt Password Hashing
- Protected API Endpoints
- Authenticated WebSocket Handshake
- Input Validation
- XSS Protection
- Secure Session Management

---

## 📁 Media Sharing

Supports

- 🖼 Images
- 📄 PDF Documents
- 📝 Text Files
- 💻 Source Code Files
- 📦 ZIP Archives

Features

- Drag & Drop Upload
- File Preview
- Blob URL PDF Viewer
- Image Download
- Responsive File Cards

---

## 👤 User Experience

- Search Registered Users
- Editable User Profiles
- Custom Status
- Online / Offline Presence
- Last Seen
- Emoji Support
- Glassmorphism Design
- Responsive Layout
- GSAP Animations

---

## 🔔 Smart Notifications

- Browser Notifications
- Toast Notifications
- Web Audio Notification Sound
- Background Notification Support

---

# 🏗 Technical Highlights

### ⚡ Real-Time Engine

- Native WebSockets
- Async FastAPI
- Event-driven messaging
- Automatic reconnection strategy

### ☁ Cloud Database

- MongoDB Atlas
- Async Motor Driver
- Persistent Conversations
- User Profiles
- Message Storage

### 🔄 Conversation Architecture

Deterministic Conversation IDs ensure both users always share the same conversation regardless of who initiates the chat.

Example

```
john + arun

↓

arun_john
```

Both users always load the same conversation document.

---

### 📎 File Processing

- Base64 Upload Handling
- Blob URL Generation
- Browser-native PDF Rendering
- Image Lightbox Preview

---

### 🛡 Security

- JWT Tokens (HS256)
- BCrypt Password Encryption
- Authenticated WebSockets
- HTML Escaping
- Pydantic Validation
- Regex Username Validation

---

# 🛠 Technology Stack

| Layer | Technology |
|--------|------------|
| Backend | FastAPI |
| Runtime | Python 3.12 |
| Database | MongoDB Atlas |
| Database Driver | Motor |
| Authentication | JWT |
| Password Security | BCrypt |
| Validation | Pydantic |
| Real-Time Engine | Native WebSockets |
| Frontend | HTML5 |
| Styling | CSS3 |
| Client Logic | JavaScript ES6 |
| Animations | GSAP 3 |
| Notifications | Web Audio API |
| Deployment | Vercel |

---

# 📂 Architecture

```text
                  Browser

                      │

          HTML • CSS • JavaScript

                      │

        REST API + Native WebSockets

                      │

                FastAPI Backend

          ┌───────────┴───────────┐

          │                       │

          ▼                       ▼

   MongoDB Atlas          WebSocket Manager

          │

          ▼

 Persistent Conversations
```

---

# ✅ Implemented

- User Authentication
- JWT Authorization
- Real-Time Messaging
- Message Delivery
- Read Receipts
- User Search
- Online Status
- Last Seen
- Profile Management
- Image Sharing
- PDF Sharing
- File Upload
- Drag & Drop
- Emoji Support
- Browser Notifications
- Responsive UI

---

# 🚀 Roadmap

- [ ] End-to-End Encryption (AES-GCM)
- [ ] Group Chats
- [ ] Public Channels
- [ ] Voice Notes
- [ ] WebRTC Audio Calling
- [ ] WebRTC Video Calling
- [ ] Message Reactions
- [ ] Starred Messages
- [ ] Pinned Messages
- [ ] Progressive Web App
- [ ] Mobile Application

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

Contributions are welcome.

You can contribute by:

- Fixing bugs
- Improving performance
- Adding new features
- Improving documentation
- Opening Pull Requests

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

⭐ If you like NammaChat, consider giving this repository a Star.

Made with ❤️ using FastAPI, MongoDB Atlas & Native WebSockets.

</p>

<p align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=6C63FF&height=120&section=footer"/>

</p>
