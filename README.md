# 🤖 AI Virtual Presentation System

> A futuristic, touchless presentation tool that turns your hand into a virtual laser pointer and pen. Control slides and draw annotations using only a webcam — no hardware needed.

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Backend Deep Dive (Java Spring Boot)](#-backend-deep-dive-java-spring-boot)
- [Frontend Deep Dive (React + AI)](#-frontend-deep-dive-react--ai)
- [Docker Setup](#-docker-setup)
- [API Endpoints](#-api-endpoints)
- [How to Run](#-how-to-run)
- [User Flow](#-user-flow)
- [Hand Gesture Guide](#-hand-gesture-guide)
- [Key Features](#-key-features)

---

## 🔍 Project Overview

This is a **Full-Stack Web Application** that combines computer vision (AI hand tracking) with a traditional web backend to create a touchless presentation experience.

**The Problem:** During presentations, you need a mouse or a physical laser pointer to navigate slides. This requires standing near a computer or holding a device.

**The Solution:** This app uses your **webcam** to track your hand in real-time. You can navigate slides, draw annotations, and interact — all without touching anything.

**Core Idea:** The browser captures your webcam feed → Google's MediaPipe AI detects your hand landmarks → Custom JavaScript logic interprets gestures (pinch = draw, pinky = next slide, etc.) → The result is rendered on a Canvas overlay on top of your slides.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER'S BROWSER                       │
│                                                             │
│  ┌──────────┐   ┌────────────────┐   ┌──────────────────┐  │
│  │  Webcam   │──▶│ MediaPipe Hands │──▶│ Gesture Engine   │  │
│  │  Feed     │   │ (21 landmarks) │   │ (Pinch/Point/Nav)│  │
│  └──────────┘   └────────────────┘   └───────┬──────────┘  │
│                                              │              │
│                                     ┌────────▼─────────┐   │
│                                     │ Canvas Overlay    │   │
│                                     │ (Draw + Cursor)   │   │
│                                     └────────┬─────────┘   │
│                                              │              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                React UI Layer                         │   │
│  │  Login ──▶ Signup ──▶ Upload ──▶ Presenter View       │   │
│  └──────────────────────────┬───────────────────────────┘   │
└─────────────────────────────┼───────────────────────────────┘
                              │ HTTP (REST API + JWT)
┌─────────────────────────────┼───────────────────────────────┐
│               SPRING BOOT BACKEND (Java 17)                 │
│                             │                               │
│  ┌──────────────────────────▼───────────────────────────┐   │
│  │                 Security Layer                        │   │
│  │  JwtAuthFilter ──▶ SecurityConfig ──▶ BCrypt          │   │
│  └──────────────────────────┬───────────────────────────┘   │
│                             │                               │
│  ┌──────────────────────────▼───────────────────────────┐   │
│  │               Controller Layer                        │   │
│  │  AuthController: /api/auth/signup, /api/auth/login    │   │
│  │  PresentationController: /api/upload, /api/current-state│  │
│  └──────────────────────────┬───────────────────────────┘   │
│                             │                               │
│  ┌──────────────────────────▼───────────────────────────┐   │
│  │           Data Layer (JPA + Hibernate)                │   │
│  │  User Entity ──▶ UserRepository ──▶ Database          │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                             │
│  Database: H2 (local dev) │ MySQL 8.0 (Docker)             │
│  Static Files: /slides/** served via WebConfig              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

### Frontend
| Technology | Purpose |
|------------|---------|
| **React 19** | UI component framework |
| **Vite 7** | Build tool and dev server |
| **TailwindCSS 3** | Utility-first CSS styling |
| **MediaPipe Hands** | Google's AI hand tracking library (detects 21 hand landmarks) |
| **Canvas API** | Drawing annotations and cursor overlay |
| **Axios** | HTTP client for API calls |
| **Lucide React** | Icon library for UI elements |

### Backend
| Technology | Purpose |
|------------|---------|
| **Java 17** | Programming language |
| **Spring Boot 3.2.1** | Web framework |
| **Spring Security** | Authentication & authorization |
| **Spring Data JPA** | Database abstraction (ORM) |
| **H2 Database** | In-memory database (local dev) |
| **MySQL 8.0** | Persistent database (Docker/production) |
| **JWT (jjwt 0.11.5)** | JSON Web Token authentication |
| **Lombok** | Reduces boilerplate code (getters, setters) |
| **BCrypt** | Password hashing algorithm |

### DevOps
| Technology | Purpose |
|------------|---------|
| **Docker** | Containerization |
| **Docker Compose** | Multi-container orchestration |
| **Nginx** | Production web server for frontend |
| **Maven** | Java dependency management & build tool |

---

## 📁 Project Structure

```
ai-presentation/
│
├── docker-compose.yml              # Orchestrates all 3 services
│
├── backend-java/                   # Spring Boot Backend
│   ├── Dockerfile                  # Multi-stage: Maven build → JRE runtime
│   ├── .dockerignore
│   ├── pom.xml                     # Maven dependencies
│   ├── slides/                     # Uploaded slide images (runtime)
│   └── src/main/
│       ├── resources/
│       │   ├── application.properties         # Default config (H2)
│       │   └── application-docker.properties  # Docker config (MySQL)
│       └── java/com/example/aipresenter/
│           ├── AiPresenterApplication.java    # Main entry point
│           ├── config/
│           │   └── WebConfig.java             # Static file serving (/slides/**)
│           ├── controller/
│           │   ├── AuthController.java        # Signup & Login endpoints
│           │   └── PresentationController.java # Upload & State endpoints
│           ├── dto/
│           │   ├── AuthRequest.java           # Login/Signup request body
│           │   └── AuthResponse.java          # Login response (token + username)
│           ├── model/
│           │   └── User.java                  # JPA Entity (id, username, password)
│           ├── repository/
│           │   └── UserRepository.java        # Database queries
│           └── security/
│               ├── SecurityConfig.java        # Security rules & filter chain
│               ├── JwtAuthFilter.java         # Intercepts requests, validates JWT
│               ├── JwtUtils.java              # Generate & validate JWT tokens
│               └── CustomUserDetailsService.java # Loads user from DB
│
└── frontend/                       # React Frontend
    ├── Dockerfile                  # Multi-stage: Vite build → Nginx
    ├── .dockerignore
    ├── nginx.conf                  # Nginx config for SPA routing
    ├── package.json
    ├── index.html                  # Entry HTML
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    └── src/
        ├── main.jsx                # React entry point
        ├── App.jsx                 # Root component (routing + auth state)
        ├── App.css
        ├── index.css               # Tailwind imports
        └── components/
            ├── Login.jsx           # Login form
            ├── Signup.jsx          # Registration form
            ├── Uploader.jsx        # Slide upload interface
            └── Presenter.jsx       # Main presentation view (AI + Canvas)
```

---

## ⚙️ Backend Deep Dive (Java Spring Boot)

### 1. Main Application (`AiPresenterApplication.java`)
The entry point. On startup, it creates a `slides/` directory to store uploaded presentation images.

### 2. Security Architecture

The backend uses **JWT (JSON Web Token)** authentication. Here's how the security flow works:

```
User Request
     │
     ▼
┌─────────────────┐     ┌──────────────────┐
│  JwtAuthFilter   │────▶│  JwtUtils        │
│  (Every Request) │     │  validateToken() │
│  Reads "Bearer"  │     │  getUsernameFromToken()│
│  header          │     └──────────────────┘
└────────┬────────┘
         │ Valid Token?
         ▼
┌─────────────────────┐
│ SecurityContextHolder│  ◄── Sets authenticated user
│ (Spring Security)    │
└─────────────────────┘
```

**Files explained:**

| File | What It Does |
|------|-------------|
| `SecurityConfig.java` | Defines which URLs are public (`/api/auth/**`, `/slides/**`) and which need a JWT token (everything else). Disables CSRF (not needed for API). Uses stateless sessions. |
| `JwtAuthFilter.java` | A filter that runs on **every HTTP request**. Extracts the JWT from the `Authorization: Bearer <token>` header, validates it, and sets the user in Spring Security's context. |
| `JwtUtils.java` | Utility class: `generateToken(username)` creates a JWT valid for 24 hours. `validateToken(token)` checks if a token is valid. `getUsernameFromToken(token)` extracts the username. |
| `CustomUserDetailsService.java` | Implements Spring Security's `UserDetailsService`. Loads user data from the database by username. |

**Password Storage:** Passwords are hashed using **BCrypt** before storing in the database. Plain-text passwords are never saved.

### 3. Controllers (REST API)

**AuthController** (`/api/auth`):
- `POST /api/auth/signup` — Creates a new user account. Checks if username exists, hashes password with BCrypt, saves to DB.
- `POST /api/auth/login` — Authenticates user credentials. If valid, generates and returns a JWT token.

**PresentationController** (`/api`):
- `POST /api/upload` — Accepts multiple image files (multipart). Clears existing slides directory and saves new files. Protected by JWT.
- `GET /api/current-state` — Returns list of slide filenames, sorted alphabetically. Protected by JWT.

### 4. Data Layer

**User Entity** — JPA entity mapped to `users` table:
```
users table:
├── id       (Long, auto-increment, primary key)
├── username (String, unique, not null)
└── password (String, not null, BCrypt hashed)
```

**UserRepository** — Spring Data JPA interface providing:
- `findByUsername(String)` — Find user by username
- `existsByUsername(String)` — Check if username is taken

### 5. Static File Serving (`WebConfig.java`)
Maps the URL path `/slides/**` to serve files from the local `slides/` directory. This is how the frontend loads slide images.

### 6. Database Profiles
- **Local Development:** H2 in-memory database (data lost on restart, no setup needed)
- **Docker:** MySQL 8.0 with persistent storage (data survives container restarts)

---

## 🎨 Frontend Deep Dive (React + AI)

### 1. App.jsx — Root Component

Manages the application state and navigation flow:

```
loading ──▶ login ──▶ signup (optional) ──▶ uploader ──▶ presenter
                  ◄────────────────────────────┘
```

**State:**
- `view` — Current screen (`loading`, `login`, `signup`, `uploader`, `presenter`)
- `token` — JWT token stored in `localStorage`
- `username` — Current logged-in user

**Key Logic:**
- On mount, checks if a token exists in `localStorage`
- If token exists, calls `/api/current-state` to check for existing slides
- If slides exist → goes to `presenter`, else → goes to `uploader`
- If token is invalid (403) → logs out automatically

### 2. Login.jsx — Authentication Form

Simple login form that:
- Sends `POST /api/auth/login` with `{ username, password }`
- On success, receives `{ token, username }` and stores in `localStorage`
- On failure, shows error message

### 3. Signup.jsx — Registration Form

Registration form that:
- Sends `POST /api/auth/signup` with `{ username, password }`
- On success, shows confirmation and auto-switches to login after 1.5 seconds
- Checks for duplicate usernames (backend returns "Username taken")

### 4. Uploader.jsx — Slide Upload Interface

File upload component that:
- Lets user select multiple image files (JPG, PNG)
- Shows file count after selection
- Sends files as `multipart/form-data` to `POST /api/upload` with JWT token
- On success, transitions to `presenter` view

### 5. Presenter.jsx — ⭐ The Core AI Component (343 lines)

This is the **heart of the application**. It combines a webcam feed, Google's MediaPipe hand tracking AI, and a Canvas drawing system.

#### How the AI Hand Tracking Works:

```
Webcam Feed (640x360)
      │
      ▼
MediaPipe Hands Model
(Runs in browser via WebAssembly)
      │
      ▼
21 Hand Landmarks Detected
Each landmark has (x, y, z) coordinates
Normalized to 0.0 → 1.0

Landmark Map:
  0 = Wrist
  4 = Thumb Tip
  8 = Index Finger Tip
  12 = Middle Finger Tip
  16 = Ring Finger Tip
  20 = Pinky Tip
  (and intermediate joints)
      │
      ▼
Custom Gesture Engine
```

#### Two Input Modes:

| Mode | Activation | How It Works |
|------|-----------|--------------|
| **Pen Mode** (Default) | Pinch thumb + index finger together | When pinch distance < 0.05, drawing starts. Uses hysteresis (0.08 threshold to stop) to prevent flickering. Cursor position = midpoint of thumb and index finger. |
| **Hand Mode** | Point with index finger only | Index finger up, all others down = draw. Cursor position = index fingertip. |

#### Navigation Gestures:

| Gesture | Action | Detection Logic |
|---------|--------|----------------|
| **Pinky only up** | Next slide | `pinkyUp && !indexUp && !middleUp && !ringUp` |
| **Thumbs up** | Previous slide | `thumb higher than index base && index curled && all others down` |
| **Open palm** | Undo last annotation | `all 4 fingers up && pinch distance > 0.12` |

**Cooldown:** 1.5 second cooldown between gesture detections to prevent accidental triggers.

#### Drawing Pipeline:

1. **Cursor Smoothing:** Raw hand position is smoothed using exponential moving average (`alpha = 0.15`) to reduce jitter
2. **Sensitivity Scaling:** Cursor position is scaled by 1.8x from center for wider reach
3. **Mirror:** X-axis is mirrored (`1 - x`) so movement feels natural (like a mirror)
4. **Strokes:** Each pinch/point creates a stroke (array of points). When released, stroke is committed to `annotations` array
5. **Rendering:** On each frame, all stored strokes are redrawn on the Canvas using red, 6px wide, rounded lines

#### UI Layout:
- **Header bar:** Mode toggle (Pen/Hand), Undo All button, gesture hints
- **Main stage:** Slide image + transparent Canvas overlay for annotations
- **Webcam preview:** Small mirrored video feed in bottom-right corner
- **Navigation arrows:** Manual next/prev buttons on left and right sides

---

## 🐳 Docker Setup

### Three Containers:

```
docker-compose up --build
      │
      ├── MySQL 8.0 (aipresenter-mysql)
      │     Port: 3307:3306
      │     Volume: mysql_data (persistent)
      │     Health check: mysqladmin ping
      │
      ├── Spring Boot Backend (aipresenter-backend)
      │     Port: 8000:8080
      │     Profile: docker (uses MySQL)
      │     Depends on: MySQL (healthy)
      │     Volume: ./slides mounted
      │
      └── React Frontend via Nginx (aipresenter-frontend)
            Port: 3000:80
            Multi-stage build: Vite → Nginx
            VITE_API_URL baked at build time
            Depends on: Backend
```

### Backend Dockerfile (Multi-stage):
1. **Stage 1 (Build):** Uses `maven:3.9-eclipse-temurin-17` image → copies `pom.xml` and source → runs `mvn clean package` to build JAR
2. **Stage 2 (Run):** Uses lightweight `eclipse-temurin:17-jre-alpine` → copies JAR → runs `java -jar app.jar`

### Frontend Dockerfile (Multi-stage):
1. **Stage 1 (Build):** Uses `node:22-alpine` → `npm install` → `npm run build` (Vite creates optimized static files in `dist/`)
2. **Stage 2 (Serve):** Uses `nginx:alpine` → copies `nginx.conf` and `dist/` → serves on port 80

---

## 📡 API Endpoints

| Method | Endpoint | Auth | Request Body | Response |
|--------|----------|------|-------------|----------|
| `POST` | `/api/auth/signup` | ❌ Public | `{ "username": "...", "password": "..." }` | `"User registered successfully"` or `"Username taken"` |
| `POST` | `/api/auth/login` | ❌ Public | `{ "username": "...", "password": "..." }` | `{ "token": "jwt...", "username": "..." }` |
| `POST` | `/api/upload` | ✅ JWT | `multipart/form-data` (files) | `{ "message": "Uploaded N slides", "slides": [...] }` |
| `GET` | `/api/current-state` | ✅ JWT | — | `{ "slide_index": 0, "total_slides": N, "slides": [...], "current_slide": "..." }` |
| `GET` | `/slides/{filename}` | ❌ Public | — | Image file (binary) |

---

## 🚀 How to Run

### Option 1: Docker (Recommended — No Prerequisites Except Docker)

```bash
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| MySQL | localhost:3307 (user: root, pass: root) |

### Option 2: Local Development

**Prerequisites:** Node.js 20+, Java 17+, Maven 3+

**Terminal 1 — Backend:**
```bash
cd backend-java
mvn spring-boot:run
```
Backend runs on http://localhost:8080

**Terminal 2 — Frontend:**
```bash
cd frontend
npm install
npm run dev
```
Frontend runs on http://localhost:5173

---

## 🔄 User Flow

```
1. SIGN UP
   User creates account (username + password)
        │
        ▼
2. LOG IN
   User enters credentials → receives JWT token
   Token stored in browser's localStorage
        │
        ▼
3. UPLOAD SLIDES
   User selects slide images (JPG/PNG)
   Files uploaded to backend → stored in /slides directory
        │
        ▼
4. PRESENT
   ┌─────────────────────────────────────────┐
   │ Webcam activates                        │
   │ MediaPipe AI loads hand tracking model  │
   │ Slides displayed with Canvas overlay    │
   │                                         │
   │ User can:                               │
   │  • Pinch to draw annotations            │
   │  • Raise pinky to go next               │
   │  • Thumbs up to go back                 │
   │  • Open palm to undo drawings           │
   │  • Click manual arrows for navigation   │
   │  • Click "Undo All" to clear            │
   │  • Toggle Pen/Hand mode                 │
   │  • Click Exit to return to uploader     │
   └─────────────────────────────────────────┘
        │
        ▼
5. SIGN OUT
   JWT removed from localStorage
   Redirected to login page
```

---

## ✋ Hand Gesture Guide

| Gesture | Visual | Action | Mode |
|---------|--------|--------|------|
| **Pinch** (Thumb + Index close) | 🤏 | Start drawing | Pen Mode |
| **Release Pinch** | ✋ | Stop drawing | Pen Mode |
| **Point** (Index only up) | ☝️ | Start drawing | Hand Mode |
| **Pinky Only Up** | 🤙 | Next slide | Both |
| **Thumbs Up** | 👍 | Previous slide | Both |
| **Open Palm** (All fingers open) | 🖐️ | Undo last stroke | Both |

---

## ⭐ Key Features

| Feature | Description |
|---------|-------------|
| **Zero-Latency AI** | All hand tracking runs **client-side** in the browser via WebAssembly. No video is sent to any server. |
| **Secure Access** | JWT-based authentication. Passwords hashed with BCrypt. |
| **Pinch-to-Draw** | Natural drawing by pinching thumb and index finger together. |
| **Gesture Navigation** | Switch slides with pinky (next) or thumbs up (previous). |
| **Undo System** | Open palm gesture erases last annotation. "Undo All" button clears everything. |
| **Two Input Modes** | Pen Mode (pinch to draw) vs Hand Mode (point to draw) for different preferences. |
| **Cursor Smoothing** | Exponential moving average filter eliminates hand jitter. |
| **Hysteresis** | Pinch detection uses different thresholds for start (0.05) vs stop (0.08) to prevent flickering. |
| **Gesture Cooldown** | 1.5 second cooldown prevents accidental repeated navigation. |
| **Fully Dockerized** | One command (`docker-compose up --build`) starts MySQL + Backend + Frontend. |
| **Persistent Data** | MySQL with Docker volume ensures users and data survive container restarts. |
| **Dual Database Support** | H2 for quick local dev, MySQL for Docker/production. |

---

## 📄 License

This project was built for educational and demonstration purposes.
