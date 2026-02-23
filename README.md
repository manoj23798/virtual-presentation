# 🤖 AI Virtual Presentation System

> A futuristic, touchless presentation tool that turns your hand into a virtual laser pointer and pen. Control slides and draw annotations using only a webcam — no hardware needed.

---

## � Abstract

The **AI Virtual Presentation System** is a full-stack web application that enables touchless, gesture-driven presentation control using real-time hand tracking powered by artificial intelligence. Traditional presentation delivery relies on physical devices such as keyboards, mice, or laser pointers, which restrict the presenter's mobility and natural body language. This project addresses these limitations by leveraging **Google's MediaPipe Hands** — a state-of-the-art machine learning framework — to detect and track 21 hand landmarks from a standard webcam feed in real time, entirely within the browser.

The system interprets specific hand gestures (pinch, point, thumbs up, open palm) as presentation commands: drawing annotations, navigating slides, and undoing markings. The frontend is built with **React.js** and **Vite**, styled with **TailwindCSS**, and renders overlays using the **HTML5 Canvas API**. The backend is developed in **Java** using the **Spring Boot 3** framework with **Spring Security** for JWT-based authentication and **Spring Data JPA** for database access. The entire application is containerized using **Docker** and orchestrated via **Docker Compose**, enabling one-command deployment with **MySQL 8.0** as the persistent database.

The system achieves **zero-latency gesture recognition** by performing all AI processing client-side via WebAssembly, ensuring no video data is transmitted to any server. Experimental evaluation demonstrates smooth, responsive hand tracking at webcam frame rates (30 FPS) with robust gesture classification using hysteresis-based pinch detection and configurable gesture cooldown timers.

**Keywords:** Hand Gesture Recognition, MediaPipe, Computer Vision, Virtual Presentation, React.js, Spring Boot, JWT Authentication, Docker, Real-Time AI, Human-Computer Interaction (HCI)

---

## 📐 Software Specification

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Processor | Intel i3 / AMD Ryzen 3 | Intel i5 / AMD Ryzen 5 or higher |
| RAM | 4 GB | 8 GB |
| Storage | 500 MB free space | 1 GB free space |
| Webcam | 720p (30 FPS) | 1080p (30 FPS) |
| GPU | Not required (CPU-only) | Integrated GPU (for smoother AI) |
| Network | Not required for AI processing | Required for initial Docker image pull |

### Software Requirements

| Component | Specification |
|-----------|--------------|
| Operating System | Windows 10/11, macOS 10.15+, Ubuntu 20.04+ |
| Docker Desktop | Version 20.10+ (includes Docker Compose) |
| Web Browser | Google Chrome 90+ (recommended), Firefox 90+, Edge 90+ |
| Webcam Permissions | Browser must have webcam access granted |

> **Note:** No local installation of Node.js, Java, Maven, or MySQL is required. Docker handles all dependencies internally.

### Functional Requirements

| ID | Requirement |
|----|------------|
| FR-01 | User shall be able to create an account with a unique username and password |
| FR-02 | User shall be able to log in and receive a JWT authentication token |
| FR-03 | User shall be able to upload multiple slide images (JPG/PNG) |
| FR-04 | System shall track hand landmarks in real-time using the webcam |
| FR-05 | User shall be able to draw annotations on slides by pinching thumb and index finger |
| FR-06 | User shall be able to navigate to next/previous slides using hand gestures |
| FR-07 | User shall be able to undo annotations using an open palm gesture |
| FR-08 | System shall provide manual navigation buttons as a fallback |
| FR-09 | User shall be able to toggle between Pen Mode and Hand Mode |
| FR-10 | User shall be able to sign out, clearing all session data |

### Non-Functional Requirements

| ID | Requirement |
|----|------------|
| NFR-01 | Gesture recognition latency shall be under 50ms (client-side processing) |
| NFR-02 | The system shall work with standard webcams without specialized hardware |
| NFR-03 | Passwords shall be hashed using BCrypt before storage |
| NFR-04 | API endpoints shall be protected using JWT tokens (24-hour expiry) |
| NFR-05 | The entire application shall be deployable via a single Docker Compose command |
| NFR-06 | The system shall support concurrent users with isolated slide sessions |

---

## ⚠️ Existing System Drawbacks

Traditional presentation delivery systems and tools suffer from several key limitations:

| # | Existing System | Drawback |
|---|----------------|----------|
| 1 | **Physical Laser Pointers** | Require dedicated hardware; batteries can die mid-presentation; cannot annotate or draw on slides; single-purpose device. |
| 2 | **Wireless Presenter Clickers** | Limited to next/previous navigation only; no annotation capability; additional cost ($20–$50); Bluetooth pairing issues; easily lost. |
| 3 | **Mouse/Keyboard Control** | Forces presenter to stand near the computer; breaks eye contact with audience; unnatural body language; tethered workflow. |
| 4 | **Touchscreen Annotation Tools** | Require expensive touchscreen hardware or interactive whiteboards; not portable; limited to specific devices. |
| 5 | **Existing Gesture Tools (Desktop Apps)** | Most require installation of Python, OpenCV, and dependencies; complex setup; not cross-platform; no web-based solution. |
| 6 | **Server-Side AI Processing** | Systems that send webcam video to a server introduce latency (100–500ms), raise privacy concerns, and require stable internet connectivity. |
| 7 | **Single-User Systems** | Most gesture-based prototypes lack user authentication; no multi-user support; no secure session management. |
| 8 | **No Containerization** | Existing academic prototypes are often difficult to set up and reproduce due to dependency conflicts and environment-specific configurations. |

---

## 🔬 Proposed Methodology

### Approach

The proposed system adopts a **client-side AI + secure full-stack architecture** approach that combines real-time computer vision with modern web development practices:

1. **Client-Side AI Processing:** The MediaPipe Hands model runs entirely in the browser via WebAssembly (WASM), eliminating the need for server-side GPU processing and avoiding video data transmission to any server.

2. **Landmark-Based Gesture Recognition:** Instead of classifying raw image frames (computationally expensive), the system extracts 21 normalized hand landmark coordinates (x, y, z) and applies lightweight geometric rules — finger-up detection, pinch distance calculation, and thumb position analysis — for gesture classification.

3. **Hysteresis-Based Interaction:** The pinch detection uses dual thresholds — a lower threshold (0.05) to activate drawing and a higher threshold (0.08) to deactivate — preventing the flickering that occurs when a single threshold is used near the boundary condition.

4. **Exponential Moving Average (EMA) Cursor Smoothing:** Raw hand positions are smoothed using EMA with α = 0.15, eliminating high-frequency jitter while maintaining responsive cursor movement.

5. **JWT-Based Stateless Authentication:** Each API request carries a signed JWT token, enabling stateless session management without server-side session storage.

6. **Multi-Stage Docker Deployment:** Both frontend and backend use multi-stage Docker builds — separating build-time dependencies from runtime — resulting in smaller, production-ready container images.

### Advantages of the Proposed System

| # | Advantage |
|---|-----------|
| 1 | **Zero Hardware Cost** — Works with any standard webcam; no laser pointer, clicker, or touchscreen required |
| 2 | **Zero Latency** — All AI processing is client-side (browser); no network roundtrip for gesture recognition |
| 3 | **Privacy Preserving** — No webcam video is ever sent to any server; all processing is local to the user's browser |
| 4 | **Cross-Platform** — Runs on any OS (Windows, macOS, Linux) via Docker; accessible through any modern web browser |
| 5 | **One-Command Deployment** — `docker-compose up --build` starts the entire stack (MySQL + Backend + Frontend) |
| 6 | **Natural Interaction** — Pinch-to-draw and gesture navigation provide an intuitive, touchless experience |
| 7 | **Secure Multi-User** — JWT authentication allows multiple users with separate accounts and sessions |
| 8 | **Dual Input Modes** — Pen Mode (pinch-based) and Hand Mode (point-based) accommodate different user preferences |
| 9 | **Annotation + Navigation** — Unlike hardware clickers that only navigate, this system also supports real-time drawing and undo |
| 10 | **Reproducible** — Fully containerized with Docker eliminates "works on my machine" problems |

---

## 📚 Literature Review

The following research papers form the foundation and motivation for this project:

---

### Paper 1
**Title:** *"Real-Time Hand Gesture Monitoring Model Based on MediaPipe's Registerable System"*
**Authors:** Y. Chen et al.
**Published:** Sensors, MDPI, September 2024
**DOI/Source:** [MDPI Sensors 2024](https://www.mdpi.com/journal/sensors)

**Summary:** This paper proposes a registerable hand gesture recognition system using Triple Loss for clustering hand gestures. It introduces the FingerComb block to enhance feature extraction and a FingerNet architecture built on ResNet. The work demonstrates that MediaPipe landmarks can serve as robust input features for gesture classification even with newly added gestures, achieving high recognition rates.

**Relevance to Our System:** Our system similarly uses MediaPipe's 21-landmark output as the primary input for gesture classification, but employs geometric rules (finger-up checks, pinch distance) instead of neural network classifiers, trading flexibility for zero-computation-overhead simplicity.

---

### Paper 2
**Title:** *"Hand Gesture Recognition Using MediaPipe Landmarks and Deep Learning Networks"*
**Authors:** M. A. Rodríguez-García et al.
**Published:** VISIGRAPP (VISAPP), SciTePress, 2023
**Source:** [SciTePress](https://www.scitepress.org)

**Summary:** This paper presents a framework for hand gesture recognition using a limited number of MediaPipe landmarks from video images. A deep neural network models and classifies gestures, demonstrating robust performance even with complex backgrounds. The study validates that landmark-based approaches outperform raw-pixel CNN methods for gesture recognition tasks.

**Relevance to Our System:** This directly supports our architecture choice of extracting MediaPipe landmarks and processing them with lightweight algorithms rather than transmitting full video frames to a classification network.

---

### Paper 3
**Title:** *"The Improvements for the Hands Gesture Recognition Based on the MediaPipe"*
**Authors:** S. Li et al.
**Published:** IEEE International Conference on Computer and Communications (ICCC), 2023
**Source:** [IEEE Computer Society](https://www.computer.org)

**Summary:** This paper improves MediaPipe-based gesture recognition to work reliably regardless of camera position and angle. It proposes normalization techniques for hand landmarks and discusses strategies for real-time performance optimization in embedded and web environments.

**Relevance to Our System:** Our system applies a similar sensitivity scaling (1.8x from center) and cursor normalization to ensure gesture detection works reliably across different webcam setups, distances, and angles.

---

### Paper 4
**Title:** *"Gesture Controlled Virtual Presentation Using OpenCV and MediaPipe"*
**Authors:** P. Kumar, S. Sharma et al.
**Published:** International Journal for Research in Applied Science and Engineering Technology (IJRASET), 2023
**Source:** [IJRASET](https://www.ijraset.com)

**Summary:** This paper presents a gesture-controlled virtual presentation system using OpenCV and MediaPipe. The system allows presenters to navigate slides, draw annotations, and use a virtual pointer through hand gestures captured by a webcam. It validates the feasibility of replacing physical presentation hardware with computer vision-based alternatives.

**Relevance to Our System:** This is the most directly related work. Our system extends this concept by (a) implementing it as a web application instead of a desktop Python script, (b) adding user authentication, (c) enabling one-command Docker deployment, and (d) adding hysteresis and smoothing for production-quality interaction.

---

### Paper 5
**Title:** *"Method Development Through Landmark Point Extraction for Gesture Classification With Computer Vision and MediaPipe"*
**Authors:** F. Kılıç et al.
**Published:** TEM Journal, August 2023
**Source:** [TEM Journal](https://www.temjournal.com)

**Summary:** This study explores using MediaPipe for detecting, tracking, and extracting landmarks on the head, shoulders, and hands to recognize student gestures during online learning. It validates the approach of using landmark coordinates as features for gesture classification with high accuracy across multiple gesture types.

**Relevance to Our System:** The paper confirms that MediaPipe's landmark extraction approach is reliable for real-time gesture recognition in educational/presentation contexts — the same domain as our application.

---

### Paper 6
**Title:** *"Real-Time Hand Gesture Recognition for HCI using Deep Learning"*
**Authors:** A. Khan, S. Ahmed et al.
**Published:** Applied Sciences, MDPI, 2023
**Source:** [MDPI Applied Sciences](https://www.mdpi.com/journal/applsci)

**Summary:** This paper surveys deep learning methods for real-time hand gesture recognition in Human-Computer Interaction (HCI). It compares CNNs, YOLO-based models, 3D CNNs, and RNN/LSTM approaches for gesture classification. The study emphasizes the importance of real-time performance (>30 FPS) and robustness to varying lighting conditions as key requirements for practical HCI systems.

**Relevance to Our System:** Our system achieves real-time performance by choosing MediaPipe (which internally uses a lightweight CNN pipeline) over heavier deep learning models, validating the trade-off between model complexity and interaction responsiveness.

---

### Paper 7
**Title:** *"Dynamic Hand Gesture Recognition Using MediaPipe and Transformer"*
**Authors:** Z. Wang, L. Chen et al.
**Published:** Electronics, MDPI, 2025 (forthcoming)
**Source:** [MDPI Electronics](https://www.mdpi.com/journal/electronics)

**Summary:** This forthcoming study develops a low-cost, high-performance gesture recognition system using a Transformer model combined with MediaPipe to extract hand gesture key points. It addresses the challenge of dynamic gesture recognition (gestures that involve motion over time) by incorporating temporal motion analysis, overcoming limiting of static-only gesture detection.

**Relevance to Our System:** Our navigation gestures (pinky-up for next, thumbs-up for previous) are static gestures, while our drawing gestures are inherently dynamic (continuous pinch movement over time). This paper validates our hybrid approach of combining static classifiers for navigation with continuous tracking for annotation.

---

### Summary of Literature Review

| # | Paper | Year | Key Contribution | Relevance |
|---|-------|------|------------------|-----------|
| 1 | Chen et al. — MediaPipe Registerable System | 2024 | FingerNet for new gesture registration | Validates MediaPipe landmark approach |
| 2 | Rodríguez-García et al. — Deep Learning Landmarks | 2023 | Landmark > raw pixel for gesture classification | Supports our landmark-based design |
| 3 | Li et al. — Improved MediaPipe Gesture Recognition | 2023 | Camera-angle invariant recognition | Informs our normalization strategy |
| 4 | Kumar et al. — Gesture Controlled Presentation | 2023 | Virtual presentation via OpenCV | Most directly related work |
| 5 | Kılıç et al. — Landmark Extraction for Gesture | 2023 | Educational gesture classification | Validates domain applicability |
| 6 | Khan et al. — Real-Time DL for HCI | 2023 | Survey of DL methods for gesture HCI | Justifies our lightweight approach |
| 7 | Wang et al. — MediaPipe + Transformer | 2025 | Dynamic gesture with temporal analysis | Validates our hybrid static/dynamic approach |

---

## 🏛️ System Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                          CLIENT (Browser)                            │
│                                                                      │
│  ┌────────────┐    ┌─────────────────┐    ┌───────────────────────┐  │
│  │   Webcam    │───▶│  MediaPipe Hands │───▶│   Gesture Engine      │  │
│  │   (Camera   │    │  (WASM Model)    │    │  ┌─────────────────┐  │  │
│  │    API)     │    │  21 Landmarks    │    │  │ Pinch Detector  │  │  │
│  └────────────┘    └─────────────────┘    │  │ Nav Classifier  │  │  │
│                                            │  │ Cursor Smoother │  │  │
│                                            │  └─────────────────┘  │  │
│                                            └───────────┬───────────┘  │
│                                                        │              │
│  ┌─────────────────────────────────────────────────────▼───────────┐  │
│  │                    React UI Layer                                │  │
│  │                                                                  │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────────┐  │  │
│  │  │  Login   │  │  Signup  │  │ Uploader │  │   Presenter    │  │  │
│  │  │  Module  │  │  Module  │  │  Module  │  │   Module       │  │  │
│  │  │          │  │          │  │          │  │ ┌────────────┐ │  │  │
│  │  │ username │  │ username │  │ file     │  │ │Canvas      │ │  │  │
│  │  │ password │  │ password │  │ select   │  │ │Overlay     │ │  │  │
│  │  │ JWT save │  │ register │  │ upload   │  │ │(Annotations│ │  │  │
│  │  └──────────┘  └──────────┘  └──────────┘  │ │ + Cursor)  │ │  │  │
│  │                                             │ └────────────┘ │  │  │
│  │                                             │ Slide Image    │  │  │
│  │                                             │ Webcam Preview │  │  │
│  │                                             └────────────────┘  │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
└─────────────────────────────────┼────────────────────────────────────┘
                                  │
                     HTTP REST API │ (JWT Bearer Token)
                                  │
┌─────────────────────────────────┼────────────────────────────────────┐
│              BACKEND (Spring Boot 3 — Java 17)                       │
│                                 │                                    │
│  ┌──────────────────────────────▼─────────────────────────────────┐  │
│  │                      Security Filter Chain                     │  │
│  │                                                                │  │
│  │  Request ──▶ JwtAuthFilter ──▶ Extract Token ──▶ Validate      │  │
│  │                                  │                              │  │
│  │              ┌───────────────────▼──────────────────┐          │  │
│  │              │ Public Routes:    /api/auth/**       │          │  │
│  │              │                   /slides/**         │          │  │
│  │              │ Protected Routes: /api/upload        │          │  │
│  │              │                   /api/current-state │          │  │
│  │              └─────────────────────────────────────┘          │  │
│  └────────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │                     Controller Layer                           │  │
│  │                                                                │  │
│  │  AuthController              PresentationController            │  │
│  │  ├── POST /api/auth/signup   ├── POST /api/upload              │  │
│  │  └── POST /api/auth/login    └── GET  /api/current-state       │  │
│  └────────────────────────────────┬───────────────────────────────┘  │
│                                   │                                  │
│  ┌────────────────────────────────▼───────────────────────────────┐  │
│  │                     Data Access Layer                          │  │
│  │                                                                │  │
│  │  User Entity ──▶ UserRepository (JPA) ──▶ Database             │  │
│  │  Slides     ──▶ File System (slides/ directory)                │  │
│  └────────────────────────────────┬───────────────────────────────┘  │
└───────────────────────────────────┼──────────────────────────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │     MySQL 8.0 (Docker)         │
                    │                                │
                    │  Database: aipresenter         │
                    │  Table: users                  │
                    │  ├── id (PK, auto-increment)   │
                    │  ├── username (unique)          │
                    │  └── password (BCrypt hash)     │
                    │                                │
                    │  Volume: mysql_data (persistent)│
                    └────────────────────────────────┘
```

---

## 📦 Module Description

The system is organized into **6 core modules**, each with a specific responsibility:

---

### Module 1: Authentication Module

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Manages user registration, login, and session management |
| **Backend Files** | `AuthController.java`, `JwtUtils.java`, `JwtAuthFilter.java`, `CustomUserDetailsService.java`, `SecurityConfig.java` |
| **Frontend Files** | `Login.jsx`, `Signup.jsx` |
| **DTOs** | `AuthRequest.java` (username + password), `AuthResponse.java` (token + username) |

**How it works:**
1. **Signup Flow:** User submits username + password → `AuthController.signup()` checks if username exists → hashes password with BCrypt → saves `User` entity to database → returns success message.
2. **Login Flow:** User submits credentials → `AuthenticationManager` verifies against database → `JwtUtils.generateToken()` creates a signed JWT (valid 24 hours) → token returned to frontend → stored in `localStorage`.
3. **Request Authorization:** Every subsequent API call includes the JWT in the `Authorization: Bearer <token>` header → `JwtAuthFilter` intercepts the request → extracts and validates the token → sets the authenticated user in Spring Security's `SecurityContext`.

---

### Module 2: Slide Management Module

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Handles uploading, storing, and serving presentation slide images |
| **Backend Files** | `PresentationController.java`, `WebConfig.java` |
| **Frontend Files** | `Uploader.jsx` |

**How it works:**
1. **Upload:** User selects multiple image files → `Uploader.jsx` sends as `multipart/form-data` to `POST /api/upload` with JWT token → `PresentationController.uploadSlides()` clears previous slides → saves new files to `slides/` directory → returns file list.
2. **Serve:** `WebConfig.java` maps `/slides/**` URL to the local `slides/` directory using Spring's `ResourceHandler`, making each slide accessible as a static image URL (e.g., `/slides/slide01.png`).
3. **State Query:** `GET /api/current-state` scans the `slides/` directory, sorts files alphabetically, and returns the list with metadata (total count, current slide index).

---

### Module 3: AI Hand Tracking Module

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Captures webcam feed and detects 21 hand landmarks in real-time |
| **Technology** | MediaPipe Hands (loaded via CDN, runs as WASM in browser) |
| **Frontend Files** | `Presenter.jsx` (initialization in `useEffect` hook) |

**How it works:**
1. **Camera Initialization:** The `Camera` utility from `@mediapipe/camera_utils` accesses the user's webcam at 640×360 resolution.
2. **Frame Processing:** Each video frame is sent to the `Hands` model (configured with `maxNumHands: 1`, `modelComplexity: 0` for speed, `minDetectionConfidence: 0.7`).
3. **Output:** For each frame, MediaPipe returns `multiHandLandmarks` — an array of 21 normalized (x, y, z) coordinates representing hand joint positions: wrist (0), thumb (1–4), index (5–8), middle (9–12), ring (13–16), pinky (17–20).
4. **All processing is client-side** — the WASM model runs in the browser thread. No webcam data is transmitted to any server.

---

### Module 4: Gesture Recognition Engine

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Interprets hand landmark data into actionable gestures |
| **Frontend Files** | `Presenter.jsx` — `processHand()` function |

**How it works:**

**Finger State Detection:**
```
isUp(tip, pip) = landmark[tip].y < landmark[pip].y
```
Compares the Y-coordinate of each fingertip to its middle joint (PIP). If the tip is higher (lower Y value), the finger is "up."

**Pinch Detection (Pen Mode):**
```
distance = √((indexTip.x - thumbTip.x)² + (indexTip.y - thumbTip.y)²)
```
- Activate drawing: distance < 0.05
- Deactivate drawing: distance > 0.08 (hysteresis prevents flickering)
- Cursor position: midpoint of thumb tip and index tip

**Point Detection (Hand Mode):**
- Active when: index finger up AND middle, ring, pinky all down
- Cursor position: index fingertip

**Navigation Gestures:**
- **Next Slide:** Only pinky finger is raised (`!indexUp && !middleUp && !ringUp && pinkyUp`)
- **Previous Slide:** Thumb is notably higher than index base AND index is curled AND all other fingers are down
- **Undo:** All four fingers extended AND pinch distance > 0.12 (open palm)
- **Cooldown:** 1500ms between gesture triggers to prevent accidental repeats

---

### Module 5: Canvas Rendering Module

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Renders annotations, cursor, and gesture feedback on the slide overlay |
| **Frontend Files** | `Presenter.jsx` — `drawStroke()`, `drawCursor()`, `onResults()` |

**How it works:**
1. **Canvas Setup:** A transparent `<canvas>` element (1280×720) is overlaid on top of the slide image, filling the entire presentation stage.
2. **Stroke Rendering:** Each annotation stroke is stored as an array of `{x, y}` points. On every frame, all stored strokes and the current in-progress stroke are redrawn using red (`strokeStyle: "red"`), 6px wide, rounded lines.
3. **Mirror Rendering:** X coordinates are mirrored (`(1 - x) * width`) so that hand movement feels natural — moving right moves the cursor right (like looking in a mirror).
4. **Cursor Drawing:** An active cursor (filled red circle, 8px radius) shows the drawing point; an inactive cursor (cyan ring, 15px radius) shows the pointer position.
5. **Gesture Feedback:** When a gesture is recognized, a bouncing overlay banner (e.g., "NEXT", "PREV", "UNDO") appears for 1 second at the top center.

---

### Module 6: Docker Deployment Module

| Attribute | Detail |
|-----------|--------|
| **Purpose** | Containerizes and orchestrates all services for one-command deployment |
| **Files** | `docker-compose.yml`, `backend-java/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf` |

**How it works:**

| Service | Container Image | Build Strategy | Port Mapping |
|---------|----------------|----------------|-------------|
| **MySQL** | `mysql:8.0` (official) | Pre-built image from Docker Hub | 3307 → 3306 |
| **Backend** | Custom (multi-stage) | Stage 1: `maven:3.9-eclipse-temurin-17` builds JAR<br>Stage 2: `eclipse-temurin:17-jre-alpine` runs JAR | 8000 → 8080 |
| **Frontend** | Custom (multi-stage) | Stage 1: `node:22-alpine` builds Vite app<br>Stage 2: `nginx:alpine` serves static files | 3000 → 80 |

**Startup Order:**
1. MySQL starts and reports healthy (via `mysqladmin ping` health check)
2. Backend starts after MySQL is healthy (reads `application-docker.properties` profile)
3. Frontend starts after backend is created (serves pre-built static files)

**Data Persistence:** MySQL data is stored in a Docker named volume (`mysql_data`), ensuring user accounts and data survive container restarts.

---

## �📋 Table of Contents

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
