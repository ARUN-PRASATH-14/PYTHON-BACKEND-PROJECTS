<div align="center">

# 💬 Nammachat — Premium 1-to-1 Real-Time Web Messenger

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248.svg?style=for-the-badge&logo=mongodb&logoColor=white)](https://mongodb.com)
[![WebSockets](https://img.shields.io/badge/WebSockets-Realtime-41B883.svg?style=for-the-badge&logo=websockets&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
[![Vercel](https://img.shields.io/badge/Vercel-Production-000000.svg?style=for-the-badge&logo=vercel&logoColor=white)](https://nammachat-rose.vercel.app)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

*“Ungaloda Own Messaging App — Fast, Secure, and Built for Seamless Connections.”*

🌐 **Live Demo:** [https://nammachat-rose.vercel.app](https://nammachat-rose.vercel.app)

---

</div>

## 🌟 Key Features & Highlights

### ⚡ 1-to-1 Real-Time Direct Messaging
- **Sub-100ms Latency:** Instant bidirectional messaging powered by native WebSockets (`/ws`).
- **Resilient Fallback:** Seamless background polling fallback for serverless hosting environments (Vercel).
- **Read Receipts & Delivery Status:** Double checkmarks (`✓✓`) indicating message delivery and read status.

### 🔍 In-Chat Message Search
- **Keyword Filtering:** Search bar in the chat header allowing instant filtering and highlighting of messages in conversation history without page reloads.

### 📁 File & Media Sharing
- **Multi-Format Uploads:** Drag-and-drop or click to share Images, PDFs, Code Files, and Documents up to 10MB.
- **Native PDF & Document Viewer:** Converts base64 streams to browser **Blob URLs** (`blob:...`) for instant viewing in a new tab.

### 🖼️ Aspect-Ratio Image Lightbox
- **Uncropped Chat Bubbles:** `object-fit: contain` styling ensures photos, screenshots, and code snippets fit inside chat bubbles without cropping or zooming.
- **Fullscreen Lightbox Modal:** Tap any image to view in high definition with a direct download button.

### 🔔 Synthesized Audio Chimes & Toast Alerts
- **Web Audio API Sound Engine:** Plays a pleasant dual-tone chime (1318Hz & 1975Hz) on new message arrival without external MP3 dependencies.
- **Mobile-Responsive Toast Alerts:** Glassmorphic floating toast notification centered on mobile screens and top-right on desktop.
- **Web Push Notifications:** Native browser desktop notifications when the app tab is in the background (`document.hidden`).

### ⚙️ User Profile & Custom Status
- **Editable Profiles:** Update bio, custom status, and avatar image.
- **Session Tokens:** Automatic JWT token updates when changing profile details.

---

## 🎨 UI & Aesthetic Design

- **Dark Glassmorphism Palette:** Curated HSL color system (`#0F172A` Slate Dark, `#7C3AED` Purple Accent).
- **GSAP Animations:** Micro-animations for message pop-ins, toast slide-ins, and modal transitions.
- **Mobile First & Dynamic Viewport:** `100dvh` viewport support preventing address bar overflow on mobile iOS/Android browsers.

---

## 🛠️ Technology Stack

| Layer | Technology Used |
| :--- | :--- |
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) (Async Python 3.12) |
| **Real-Time Layer** | Native WebSockets & Asyncio Event Loops |
| **Database** | MongoDB Atlas (Motor Async Driver) |
| **Authentication** | Passlib (BCrypt Password Hashing) & PyJWT Tokens |
| **Frontend Core** | HTML5, Vanilla CSS3 (Custom Design System), ES6+ JavaScript |
| **Animations** | GSAP 3.12 (GreenSock Animation Platform) |
| **Icons & Typography** | FontAwesome 6.4 & Google Fonts (Outfit, Inter, Manrope) |
| **Deployment** | Vercel Serverless Production |

---

## 📁 Repository Structure

```
Nammachat/
├── api/
│   └── index.py               # Vercel Serverless Entry Point
├── app/
│   ├── auth/                  # JWT Token Generation & BCrypt Hashing
│   ├── database/              # MongoDB Async Motor Connection
│   ├── models/                # Pydantic & Mongo Schemas (User, Message, File)
│   ├── routes/                # API Endpoints (Auth, Chat, Users, Files)
│   ├── services/              # Business Logic (ChatService, AuthService)
│   ├── utils/                 # Security Validators & Helper Utilities
│   └── main.py                # FastAPI Application Factory & Routes
├── static/
│   ├── css/
│   │   ├── auth.css           # Login & Registration Styling
│   │   ├── chat.css           # Responsive Chat Layout & Glassmorphism
│   │   └── style.css          # Design System Variables & Toasts
│   ├── js/
│   │   ├── auth.js            # Authentication API Client & Storage
│   │   ├── websocket.js       # WebSocket Connection & Reconnection Manager
│   │   ├── emoji.js           # Emoji Picker Component
│   │   ├── files.js           # Drag-and-Drop File Upload Client
│   │   ├── notifications.js   # Synthesized Web Audio & Toast System
│   │   └── chat.js            # Chat UI State & Event Handlers
│   └── images/                # Default Avatars & Static Assets
├── templates/
│   ├── index.html             # Landing Page
│   ├── login.html             # Login Page
│   ├── register.html          # Registration Page
│   └── chat.html              # Main Chat Interface
├── requirements.txt           # Python Dependencies
├── vercel.json                # Vercel Production Build Rules
└── test_core.py               # Automated Verification Unit Tests
```

---

## 🚀 Quickstart Local Installation

### Prerequisites
- **Python:** 3.10 or higher
- **MongoDB:** Local instance or MongoDB Atlas Connection URI

### 1. Clone Repository
```bash
git clone https://github.com/ARUN-PRASATH-14/PYTHON-BACKEND-PROJECTS.git
cd PYTHON-BACKEND-PROJECTS/Nammachat
```

### 2. Create Virtual Environment & Install Dependencies
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment Setup
Create a `.env` file in the `Nammachat/` directory:
```env
MONGODB_URL=mongodb+srv://<username>:<password>@cluster.mongodb.net/nammachat?retryWrites=true&w=majority
SECRET_KEY=your_super_secret_jwt_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

### 4. Run Development Server
```bash
python -m uvicorn app.main:app --reload --port 8000
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser!

---

## 🧪 Automated Testing

Run the automated test suite to verify JWT authentication, password hashing, file validation, and conversation ID generation:

```bash
python test_core.py
```

Expected output:
```text
[OK] Conversation ID deterministic test PASSED
[OK] File security validation test PASSED
[OK] Password hashing test PASSED
[OK] JWT token verification test PASSED

ALL VERIFICATION TESTS COMPLETED SUCCESSFULLY!
```

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for details.

---

<div align="center">

Crafted with ❤️ for **Nammachat** — *Ungaloda Own Messaging App*

</div>
