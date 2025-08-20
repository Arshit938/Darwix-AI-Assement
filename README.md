# Audio Transcription & Blog Metadata Generator

This project provides two main features:

- **Feature A – Audio Transcription with Speaker Diarisation**  
  Upload an audio file and receive transcribed text with speaker separation.

- **Feature B – AI-assisted Title and Metadata Suggestions for Blog Posts**  
  Generate high-quality blog titles, meta descriptions, slugs, and keywords using AI.

---

## 🚀 Setup

### 1. Clone the repository
```bash
git clone https://github.com/Arshit938/Darwix-AI-Assement.git
```

### 2. Create a virtual environment
```bash
# create
python3 -m venv env

# activate
# Linux / macOS
source env/bin/activate
# Windows
env/Scripts/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run migrations
```bash
# for transcription app
python manage.py makemigrations transcription
# for blog app
python manage.py makemigrations blog

# migrate database
python manage.py migrate
```

### 5. Setup OpenAI API key
Open `server/settings.py`, scroll to the bottom, and set:
```python
OPENAI_API_KEY = "your_openai_key_here"
```

### 6. Create a superuser
```bash
python manage.py createsuperuser
```
Provide a username, email, and password.

### 7. Setup Redis server
Make sure Redis is running.  
Test with:
```bash
redis-cli ping
```
It should return `PONG`.

#### Install Redis
- **Linux (Debian/Ubuntu):**
  ```bash
  sudo apt update
  sudo apt install redis-server
  sudo systemctl enable redis
  sudo systemctl start redis
  ```
- **macOS (with Homebrew):**
  ```bash
  brew install redis
  brew services start redis
  ```
- **Windows:**
  - Install via [Memurai](https://www.memurai.com/) (Redis alternative for Windows)  
  - Or use [WSL](https://learn.microsoft.com/en-us/windows/wsl/install) and install Redis inside Ubuntu.

---

## ▶️ Usage

> **Note:** API documentation is at the end of this file.

### 1. Run Django server
```bash
python manage.py runserver
```

### 2. Run Celery worker
```bash
celery -A server worker -l info
```
⚠️ Run this in a **separate terminal window** from the main Django server.

---

## 🎤 Transcription Service

### Upload audio
**Endpoint:**  
```
POST /api/v1/transcribe/
```

**Input (form-data):**
- key: `file`
- value: (your audio file)

**Response:**
```json
{
  "task_id": "your-task-id",
  "message":"task created successfully",
  "status":"success"
}
```

### Stream transcription
**Endpoint:**  
```
GET /api/v1/transcribe/<task_id:uuid>/stream
```

**Response:** Streamed transcription data.

---

## 📝 Blog Metadata Service

### 1. Generate token
**Endpoint:**  
```
POST /api/token/
```

**Input (JSON):**
```json
{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "refresh": "your_refresh_token",
  "access": "your_access_token"
}
```

### 2. Refresh access token
**Input (JSON):**
```json
{
  "refresh": "<your_refresh_token_here>"
}
```

**Response:**
```json
{
  "access": "new_access_token"
}
```

### 3. Generate blog title & metadata
**Endpoint:**  
```
POST /api/v1/blog/suggest/
```

**Headers:**
```
Authorization: Bearer <your_access_token>
```

**Input (JSON):**
```json
{
  "body_markdown": "your blog in md format",
  "tone": "formal",
  "deepthink": false
}
```

**Notes:**
- `tone`: Choose from `formal`, `casual`, or `clickbait`.
- `deepthink`:  
  - `true` → slower, highly accurate  
  - `false` → faster, accurate  

**Response Example:**
```json
{
  "message":"Titles generated successfully!",
  "status":"success",
  "titles": [
    "10 AI Tools That Will Change Blogging",
    "Mastering Blog SEO with AI",
    "Boost Your Content with Smart Titles"
  ],
  "seo_description": "Learn how AI can boost your blog with transcription, titles, and SEO-ready metadata.",
  "kebab_slug": "ai-tools-for-blogging",
  "keyword_suggestion": ["AI", "Blogging", "SEO", "Content", "Metadata"]
}
```

---

## 📖 API Documentation

### API Documentation

---

## 🔐 Authentication Endpoints

These endpoints are used for handling user authentication and tokens. They are essential for securing access to other API resources.

### `POST /api/token/`
This endpoint is used to obtain a new access and refresh token.

-   **Method:** `POST`
-   **Description:** Authenticates a user and returns a JSON Web Token (JWT) pair.
-   **Request Body:**
    -   `username` (string, required)
    -   `password` (string, required)
-   **Success Response:**
    -   **Status Code:** `200 OK`
    -   **Content:** `{"access": "...", "refresh": "..."}`
-   **Error Response:**
    -   **Status Code:** `401 Unauthorized`
    -   **Content:** `{"detail": "No active account found with the given credentials"}`

### `POST /api/token/refresh/`
This endpoint is used to refresh an expired access token using a refresh token.

-   **Method:** `POST`
-   **Description:** Provides a new access token using a valid refresh token.
-   **Request Body:**
    -   `refresh` (string, required)
-   **Success Response:**
    -   **Status Code:** `200 OK`
    -   **Content:** `{"access": "..."}`
-   **Error Response:**
    -   **Status Code:** `401 Unauthorized`
    -   **Content:** `{"detail": "Token is invalid or expired"}`

### `POST /api/token/verify/`
This endpoint is used to verify the validity of an access token.

-   **Method:** `POST`
-   **Description:** Verifies if a given token is valid and not expired.
-   **Request Body:**
    -   `token` (string, required)
-   **Success Response:**
    -   **Status Code:** `200 OK`
    -   **Content:** `{"detail": "Token is valid"}` (Empty object in most implementations)
-   **Error Response:**
    -   **Status Code:** `401 Unauthorized`
    -   **Content:** `{"detail": "Token is invalid or expired"}`

---

## 📝 Transcription Endpoints

These endpoints handle the transcription of audio files, supporting both file uploads and URLs.

### `POST /api/v1/transcribe/`
This endpoint initiates an audio transcription task.

-   **Method:** `POST`
-   **Description:** Accepts an audio file or URL, creates a database entry, and enqueues a Celery task for transcription.
-   **Request Body:** You must provide either a `file` or a `url`.
    -   `file` (file, optional): The audio file to be transcribed.
    -   `url` (string, optional): A URL to an audio file.
-   **Success Response:**
    -   **Status Code:** `202 Accepted`
    -   **Content:** `{"task_id": "...", "message": "task created successfully", "status": "success"}`
-   **Error Response:**
    -   **Status Code:** `400 Bad Request` or `500 Internal Server Error`
    -   **Content:** `{"status": "error", "message": "Error -> ..."}`

### `GET /api/v1/transcribe/{task_id}/stream`
This endpoint provides real-time updates on a transcription task using Server-Sent Events (SSE).

-   **Method:** `GET`
-   **Description:** Streams transcription progress and final results for a given `task_id`.
-   **URL Parameters:**
    -   `task_id` (UUID, required): The unique identifier for the transcription task.
-   **Success Response (SSE Stream):**
    -   **Content-Type:** `text/event-stream`
    -   **Data Stream:**
        -   **Partial Progress:** `data: {"partial": "..."}` (e.g., intermediate transcript)
        -   **Completed Task:** `data: {"language": "...", "duration_sec": "...", "transcript": "...", "speakers": "...", "confidence": "..."}`
        -   **Failed Task:** `data: {"error": "Transcription failed"}`

---

## 💡 Blog Title Generation Endpoint

This endpoint uses an AI agent to generate optimized blog titles, SEO descriptions, and keywords.

### `POST /api/v1/blog/suggest/`
This endpoint generates blog titles and related SEO content.

-   **Method:** `POST`
-   **Description:** Takes a blog post in Markdown format and generates optimized titles, SEO descriptions, and keywords based on a specified tone.
-   **Authentication:** Requires a valid access token in the `Authorization` header.
-   **Request Body:**
    -   `body_markdown` (string, required): The content of the blog post in Markdown format.
    -   `tone` (string, required): The desired tone for the titles (e.g., `formal`, `casual`, `clickbait`).
    -   `deepthink` (boolean, optional): A flag to enable a more advanced AI agent for generation. Defaults to `False`.
-   **Success Response:**
    -   **Status Code:** `200 OK`
    -   **Content:** `{"message": "Titles generated successfully!", "status": "success", "titles": ["...", "..."], "seo_description": "...", "kebab_slug": "...", "keyword_suggestion": ["...", "..."]}`
-   **Error Response:**
    -   **Status Code:** `400 Bad Request` or `500 Internal Server Error`
    -   **Content:** `{"message": "...", "status": "warning"}` or `{"message": "Error -> ...", "status": "error"}`
---

## ✅ Summary
- Audio transcription 
- Blog metadata suggestions with AI  
- Secure API with JWT authentication  
- Background processing with Celery + Redis  
