<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=30&pause=1000&color=4FC3F7&center=true&vCenter=true&width=600&lines=LawDecodes+%F0%9F%8F%9B%EF%B8%8F;AI-Powered+Legal+Document+Intelligence;Simplify+%7C+Understand+%7C+Act" alt="Typing SVG" />

<br/>

<p>
  <a href="https://github.com/Vinayak9421/LawDecodes/stargazers"><img src="https://img.shields.io/github/stars/Vinayak9421/LawDecodes?style=for-the-badge&logo=starship&color=gold&labelColor=1a1a2e" /></a>
  <a href="https://github.com/Vinayak9421/LawDecodes/network/members"><img src="https://img.shields.io/github/forks/Vinayak9421/LawDecodes?style=for-the-badge&logo=git&color=4FC3F7&labelColor=1a1a2e" /></a>
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white&labelColor=1a1a2e" />
  <img src="https://img.shields.io/badge/FastAPI-0.111+-00C7B7?style=for-the-badge&logo=fastapi&logoColor=white&labelColor=1a1a2e" />
  <img src="https://img.shields.io/badge/Google_Gemini-API-FF6D00?style=for-the-badge&logo=google&logoColor=white&labelColor=1a1a2e" />
  <img src="https://img.shields.io/badge/MongoDB-Atlas-47A248?style=for-the-badge&logo=mongodb&logoColor=white&labelColor=1a1a2e" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge&labelColor=1a1a2e" />
</p>

<br/>

> **🏛️ LawDecodes** is an end-to-end AI-powered legal intelligence platform that transforms dense, complex legal and government documents into plain, understandable language — making justice and governance accessible to every citizen.

<br/>

---

</div>

## 📋 Table of Contents

- [🎯 Problem Statement](#-problem-statement)
- [💡 The Solution](#-the-solution)
- [🌟 Key Features](#-key-features)
- [🏗️ System Architecture](#️-system-architecture)
- [📂 Project Structure](#-project-structure)
- [🔬 Technical Deep Dive](#-technical-deep-dive)
  - [Extraction Pipeline](#1-extraction-pipeline)
  - [AI Summarization Engine](#2-ai-summarization-engine)
  - [RAG Chatbot System](#3-rag-chatbot-system)
  - [Legal Guidance Chat](#4-legal-guidance-chat)
  - [Document Health Check](#5-document-health-check)
  - [Backend API](#6-backend-api-fastapi)
  - [Authentication System](#7-authentication--security)
  - [Frontend](#8-frontend)
- [🔄 Complete Workflow Walkthrough](#-complete-workflow-walkthrough)
- [🛠️ Tech Stack](#️-tech-stack)
- [🚀 Getting Started](#-getting-started)
- [📡 API Reference](#-api-reference)
- [🌐 Frontend Pages](#-frontend-pages)
- [🤝 Contributing](#-contributing)
- [📜 License](#-license)

---

## 🎯 Problem Statement

India has **1.4 billion citizens**, yet legal literacy remains critically low. Every day, millions of people:

| Challenge | Impact |
|-----------|--------|
| 📄 Receive complex court notices they cannot understand | Miss deadlines and lose legal rights |
| 📋 Sign contracts without comprehending their implications | Financial exploitation and disputes |
| 🏛️ Miss government scheme benefits | Economic loss to vulnerable populations |
| 🔏 Cannot decode RTI replies or legal judgements | Erosion of fundamental rights |
| 💬 Rely on intermediaries for basic legal reading | Corruption and misinformation |

**Who suffers most?**
- 🌾 Rural populations with minimal legal exposure
- 👴 Senior citizens and visually impaired individuals  
- 📚 Students, journalists, and activists
- 👥 NGOs assisting with citizen paperwork
- 🏠 First-generation literate families

---

## 💡 The Solution

**LawDecodes** is a full-stack AI web platform that:

1. **Ingests** any legal document — PDF, DOCX, scanned image, or raw text
2. **Extracts** raw content using multi-modal OCR and parsing pipelines
3. **Simplifies** complex legal language using a fine-tuned T5 NLP model
4. **Explains** the document section-by-section with an AI-generated report
5. **Answers** follow-up questions via an intelligent RAG chatbot grounded in your document
6. **Guides** users on general Indian law questions through an LLM-powered legal assistant
7. **Checks** document health — scoring documents for completeness and identifying missing clauses
8. **Persists** all conversations with a chat history system per user

---

## 🌟 Key Features

<table>
<tr>
<td width="50%">

### 📄 Document Processing
- **Multi-format Upload** — PDF, DOCX, PNG, JPG, TIFF, BMP, TXT
- **OCR for Scanned Docs** — EasyOCR with multi-language support
- **Paste Raw Text** — Direct text input without file upload
- **Parallel Processing** — Summarization, RAG prep & Jargon extraction run simultaneously

</td>
<td width="50%">

### 🤖 AI Intelligence
- **T5 Fine-Tuned Summarizer** — Legal-domain trained sequence-to-sequence model
- **Section-Wise Analysis** — Intelligent document splitting + per-section AI summaries
- **Hybrid RAG Retrieval** — BM25 + FAISS vector search combined
- **Gemini LLM Integration** — Google Gemini as the generation backbone

</td>
</tr>
<tr>
<td width="50%">

### 💬 Chat & Q&A
- **Document Q&A Bot** — Ask anything about your uploaded document
- **Legal Guidance Chat** — General Indian law questions answered with sources
- **Conversation Memory** — Context-aware multi-turn dialogue
- **Chat History Persistence** — Save, view and delete past chat sessions

</td>
<td width="50%">

### 🔐 User Management
- **JWT-Based Auth** — Secure token authentication (8-hour session)
- **Security Question Recovery** — Password recovery via security questions
- **User Profiles** — Update name and email
- **Per-User Chat Isolation** — Each user's chats are private and isolated

</td>
</tr>
<tr>
<td width="50%">

### 📊 Document Health Check
- **Clause Detection** — Identifies present/missing contract clauses
- **Completeness Scoring** — Percentage score of document health
- **Multi-Doc-Type Support** — Employment contracts, NDAs, rental agreements, etc.
- **Missing Clause Report** — Flags what's absent with explanations

</td>
<td width="50%">

### 📤 Export & Accessibility
- **DOCX Report Export** — Download the AI analysis as a Word document
- **Jargon Glossary** — Legal term tooltips explained in simple language
- **Side-by-Side View** — Original text vs. simplified summary comparison
- **Responsive UI** — Mobile and desktop friendly interface

</td>
</tr>
</table>

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          LawDecodes System Architecture                      │
├───────────────────────┬─────────────────────────────────────────────────────┤
│      FRONTEND         │                    BACKEND                           │
│  (Python HTTP Server) │              (FastAPI / Uvicorn)                     │
│                       │                                                      │
│  ┌─────────────────┐  │  ┌──────────────────────────────────────────────┐   │
│  │  index.html     │  │  │  main.py — Central API Router                │   │
│  │  (Landing Page) │◄─┼─►│  ├── /login   /signup   /api/profile        │   │
│  │  Login.html     │  │  │  ├── /api/upload  /api/summarize             │   │
│  │  Signup.html    │  │  │  ├── /api/ask-rag  /api/get-report           │   │
│  │  MainHomePage   │  │  │  ├── /legal-guidance-chat                    │   │
│  │  chat.html      │  │  │  └── /api/document-check                     │   │
│  │  Legal_chat.html│  │  └──────────┬───────────────────────────────────┘   │
│  │  Document_check │  │             │                                        │
│  │  profile.html   │  │  ┌──────────▼───────────┐  ┌─────────────────────┐ │
│  └─────────────────┘  │  │   Extraction Pipeline │  │    RAG Model         │ │
│                       │  │  ├── UniversalExtract │  │  ├── DocumentProc   │ │
│  HTTP Server Port 8001│  │  ├── DOCX Parser      │  │  ├── HybridRetriever│ │
│  Backend API Port 8000│  │  ├── PDF+OCR          │  │  ├── BM25 + FAISS  │ │
│                       │  │  ├── T5 Summarizer    │  │  ├── Gemini LLM    │ │
│                       │  │  ├── Section Splitter │  │  ├── ConvMemory    │ │
│                       │  │  └── Jargon Extractor │  │  └── CitationTracker│ │
│                       │  └──────────────────────┘  └─────────────────────┘ │
│                       │                                                      │
│                       │  ┌──────────────────────────────────────────────┐   │
│                       │  │  MongoDB Database                             │   │
│                       │  │  ├── users       (auth, profiles)            │   │
│                       │  │  ├── documents   (document metadata)         │   │
│                       │  │  └── chats       (conversation history)      │   │
│                       │  └──────────────────────────────────────────────┘   │
└───────────────────────┴─────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```
LawDecodes/
│
├── 📁 backend/                        # FastAPI backend server
│   ├── main.py                        # Central API — all endpoints defined here
│   ├── db.py                          # MongoDB connection & all DB helper functions
│   ├── auth.py                        # JWT token creation, verification, OAuth2
│   ├── .env                           # 🔒 Environment secrets (NOT committed to Git)
│   └── uploads/                       # Temporarily stored uploaded files
│
├── 📁 frontend/                       # Static HTML/CSS/JS frontend
│   ├── index.html                     # Landing page
│   ├── Login.html + Loogin.js         # Login page with security question recovery
│   ├── Signup.html + Signup.js        # User registration with security questions
│   ├── MainHomePage.html              # Post-login dashboard
│   ├── chat.html + chat.js            # Document Q&A chat interface
│   ├── Legal_chat.html + Legal_chat.js# General legal guidance chat
│   ├── Document_check.html + .js      # Document health checker
│   ├── profile.html + profile.js      # User profile management
│   ├── home.css / index.css           # Styling
│   └── chat.css / Login.css          # Page-specific styles
│
├── 📁 Extraction_Pipeline/            # Multi-modal text extraction & summarization
│   ├── main_flow.py                   # Orchestrates extraction + summarization
│   ├── text_photo.py                  # UniversalTextExtractor — PDF + Image OCR
│   ├── section_wise_summarizer.py     # T5-powered section-by-section summarizer
│   ├── legal_ner.py                   # Named Entity Recognition for legal entities
│   ├── jargons.py                     # Legal jargon detection & definition
│   ├── legal_dict.json                # 1000+ legal term dictionary
│   ├── legal_text_preprocessor.py     # Text cleaning and normalization
│   ├── output_cleaner.py              # Post-processing of AI output
│   ├── run_extraction.py              # DOCX text extractor + Gemini formatter
│   └── summarized_form/              # Output directory for processed files
│
├── 📁 RAG Model/                      # Retrieval-Augmented Generation chatbot
│   ├── rag_chatbot.py                 # Main LegalRAGChatbot class
│   ├── orchestrator.py                # High-level RAG orchestration logic
│   ├── src/
│   │   ├── preprocessing/             # Document chunking & processing
│   │   ├── retrieval/                 # HybridRetriever (BM25 + FAISS)
│   │   ├── embeddings/                # Sentence-transformer embedding generation
│   │   ├── memory/                    # LegalConversationMemory class
│   │   ├── generation/                # GeminiLLM wrapper
│   │   ├── citations/                 # CitationTracker class
│   │   └── utils/                     # Shared utilities
│   ├── config/
│   │   ├── settings.py                # Global configuration
│   │   └── prompts.py                 # Prompt templates for Gemini
│   └── requirements.txt              # RAG-specific dependencies
│
├── 📁 summary/                        # T5 model fine-tuning module
│   ├── models/t5_summarizer.py        # T5LegalSummarizer class
│   ├── data/preprocessor.py           # Training data preprocessor
│   ├── training/                      # Training loop and utilities
│   ├── config/                        # Model hyperparameters
│   ├── train.py                       # Model training entrypoint
│   └── outputs/models/               # Trained model weights (gitignored)
│
├── 📁 knowledge_base/                 # Static legal knowledge for guidance chat
├── 📁 scripts/                        # Utility scripts
├── 📁 Legal Files for testing/        # Sample legal documents for testing
├── requirements.txt                   # Project-wide Python dependencies
├── requirement_final.txt              # Complete pinned dependency list
├── .gitignore                         # Git exclusion rules
└── README.md                          # This file
```

---

## 🔬 Technical Deep Dive

### 1. Extraction Pipeline

**Location:** `Extraction_Pipeline/`

The extraction pipeline is the first stage of the LawDecodes workflow. It handles all file types through a unified interface.

#### `main_flow.py` — Orchestration Layer

```
Document Input
      │
      ▼
initial_text_extraction()   ← Called SYNCHRONOUSLY (fast)
      │
      ├── .docx  →  extract_text_from_docx()   (python-docx)
      ├── .txt   →  Line-by-line UTF-8 normalizer
      ├── .pdf   →  UniversalTextExtractor.extract_text_from_pdf()
      └── .png/.jpg/.bmp/.tiff → UniversalTextExtractor.extract_text_from_image()
      │
      ▼
   _extracted.txt  (clean, standardized UTF-8 text file)
      │
      ├── Background Task 1: run_summarization_task()
      │         └── format_text_with_gemini() → SectionWiseSummarizer()
      │
      ├── Background Task 2: _prepare_rag_task()
      │         └── LegalRAGChatbot(documents_path=extracted_txt)
      │
      └── Background Task 3: _extract_jargon_task()
                └── process_and_extract_jargon()
```

All three background tasks run **in parallel** via FastAPI's `BackgroundTasks`, ensuring the user gets a fast initial response while AI processing happens asynchronously.

#### `text_photo.py` — `UniversalTextExtractor`

| Method | Description |
|--------|-------------|
| `extract_text_from_pdf(path)` | Uses PyMuPDF for digital PDFs; falls back to EasyOCR for scanned pages |
| `extract_text_from_image(path)` | EasyOCR with English language model, GPU optional |
| `save_text(content, path)` | Writes clean UTF-8 output to disk |

EasyOCR is initialized once at application startup (`TEXT_EXTRACTOR = UniversalTextExtractor(languages=['en'], gpu=False)`) and reused for all requests — avoiding expensive re-initialization.

#### `section_wise_summarizer.py` — `SectionWiseSummarizer`

The heart of the summarization engine. It performs **intelligent document segmentation** before applying the T5 model:

**Section Detection Algorithm:**
```python
# Primary: Regex-based structured header detection
header_pattern = re.compile(
    r'SECTION\s+\d+\.\s+.*'     # "SECTION 1. OBLIGATIONS"
    r'|\s*\d+\.\s+[A-Z].*'     # "1. Services"
    r'|Parties and Purpose.*',  # Named sections
    re.IGNORECASE | re.MULTILINE
)

# Fallback (for unstructured letters/memos):
# Split by double-newlines into paragraph-level sections
# Auto-assigns titles: "Opening Statement", "Demand for Action", etc.
```

**Summarization per section:**
- Extracts named entities via `LegalNER`
- Constructs a rich prompt: `"Summarize key legal points of section '{title}'... Key Entities: {entity_summary}... Text: {content}"`
- Runs through the fine-tuned T5 model with `max_length = min(500, 80% of input word count)`
- Reports confidence score, compression ratio, and entity summary

**Report Format:**
```
## Overall Summary
[Executive summary across all sections]

---

## Section-by-Section Breakdown

[Section Title]
[Plain-English summary of that section]
```

#### `jargons.py` — Legal Jargon Extractor

Scans the extracted text against `legal_dict.json` (1000+ legal terms) and returns structured jargon data with definitions for tooltip display in the frontend.

---

### 2. AI Summarization Engine

**Location:** `summary/`

The `T5LegalSummarizer` in `summary/models/t5_summarizer.py` wraps a fine-tuned **T5 (Text-to-Text Transfer Transformer)** model specifically trained on Indian legal corpora.

**Model Capabilities:**
- **Input:** Legal section text with prompt
- **Output:** Plain-English summary (70–500 tokens)
- **Training:** Fine-tuned on legal document pairs (original → simplified)
- **Inference:** Greedy / beam-search decoding

**Preprocessing** (`summary/data/preprocessor.py`):
- `classify_section_type(title)` — Categorizes sections: `introduction`, `obligations`, `remedies`, `definitions`, `general`
- Normalizes whitespace, removes legal boilerplate headers/footers

---

### 3. RAG Chatbot System

**Location:** `RAG Model/`

The `LegalRAGChatbot` implements a full **Retrieval-Augmented Generation** pipeline to enable document-grounded Q&A.

#### Architecture

```
User Question
      │
      ▼
HybridRetriever.retrieve(query)
      │
      ├── BM25Retriever   (keyword matching via rank-bm25)
      │         └── Scores chunks by term frequency
      │
      └── FAISSRetriever  (semantic search via faiss-cpu)
                └── sentence-transformers → all-MiniLM-L6-v2
                          └── FAISS IndexFlatIP (inner product similarity)
      │
      ▼ [Merged & Re-ranked relevant document chunks]
      │
      ▼
LegalConversationMemory.get_conversation_history()
      │
      ▼
GeminiLLM.generate_response(prompt)
      │  (prompt = legal_prompts.LEGAL_QA_PROMPT.format(
      │     context=relevant_chunks, question=query, chat_history=history))
      │
      ▼
CitationTracker.extract_citations_from_response()
      │
      ▼
Response: { answer, sources, confidence, citation_count, memory_stats }
```

#### Key Components

| Component | File | Description |
|-----------|------|-------------|
| `DocumentProcessor` | `src/preprocessing/document_processor.py` | Splits documents into chunks, preserves metadata |
| `HybridRetriever` | `src/retrieval/hybrid_retriever.py` | Combines BM25 + FAISS for dense+sparse retrieval |
| `LegalConversationMemory` | `src/memory/conversation_memory.py` | Maintains a rolling context window of past Q&A |
| `GeminiLLM` | `src/generation/gemini_llm.py` | Wraps Google Gemini API for response generation |
| `CitationTracker` | `src/citations/citation_tracker.py` | Extracts source citations from AI responses |

**Lazy Initialization:** The RAG chatbot is initialized **on-demand** when the first query arrives. Once initialized, the instance is cached in `RAG_CHATBOTS[extracted_path]` — subsequent queries on the same document reuse it without re-loading.

---

### 4. Legal Guidance Chat

**Location:** `Test_mistral/` (loaded into sys.path at startup)

A separate LLM-powered chat endpoint (`/legal-guidance-chat`) that answers **general Indian legal questions** (not tied to a specific uploaded document). It uses:
- **Knowledge Base:** Pre-loaded legal documents from `knowledge_base/`
- **RAG Pipeline:** Similar to the document Q&A but over static legal knowledge
- **Wrapper:** `legal_guidance_wrapper.ask_legal_question()` handles the complete pipeline

The legal guidance chat is loaded **lazily** on the first request to prevent startup slowdown.

---

### 5. Document Health Check

**Endpoint:** `POST /api/document-check`

The Document Health Check feature analyzes uploaded legal documents against expected clause templates.

**Flow:**
```
Upload File (DOCX / PDF / TXT / Image)
      │
      ▼
Save to temp directory
      │
      ▼
extract_document_text(tmp_path)   ← Extracts raw text
      │
      ▼
run_document_health_check(text, doc_type)
      │  Checks against clause templates for:
      │  - employment_contract
      │  - nda (Non-Disclosure Agreement)
      │  - rental_agreement
      │  - (more types supported)
      │
      ▼
Returns:
  {
    "score": 78,                    ← Health % score
    "report_text": "...",           ← Detailed text report
    "clauses": [...],               ← Detected clauses
    "missing": [...],               ← Missing/incomplete clauses
    "detected_types": [...],
    "missing_types": [...],
    "time_taken": "1.3s"
  }
```

All temp files are cleaned up after processing (`shutil.rmtree(tmp_dir, ignore_errors=True)`).

---

### 6. Backend API (FastAPI)

**Location:** `backend/main.py`

The backend is built with **FastAPI** running on **Uvicorn** — an ASGI web server. It exposes a RESTful JSON API with CORS configured for `*` (all origins) for local development.

#### Startup Sequence

```
1. load_dotenv()                     — Load .env variables
2. sys.path.append(...)             — Add Extraction_Pipeline, RAG Model, Test_mistral to path
3. Import modules (main_flow, rag_chatbot, jargons, db, auth)
4. EasyOCR reader initialized       — TEXT_EXTRACTOR singleton
5. FAISS loaded with AVX2 support
6. FastAPI app created with CORS middleware
7. Uvicorn starts on http://127.0.0.1:8000
```

#### All API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/login` | ❌ | OAuth2 form login → JWT access token |
| `POST` | `/signup` | ❌ | Register new user with security question |
| `GET` | `/security-questions` | ❌ | Fetch all available security questions |
| `GET` | `/get-security-question/{username}` | ❌ | Get user's security question for recovery |
| `POST` | `/verify-security` | ❌ | Verify security answer → return JWT |
| `GET` | `/api/profile` | ✅ | Get current user's profile |
| `POST` | `/api/upload` | ✅ | Upload a legal document file |
| `POST` | `/api/upload-text` | ✅ | Upload raw pasted text as a .txt file |
| `POST` | `/api/summarize` | ❌ | Trigger extraction + background summarization |
| `GET` | `/api/get-report/{report_filename}` | ✅ | Poll for AI summary report |
| `GET` | `/api/get-extracted-text/{filename}` | ✅ | Get original extracted text |
| `GET` | `/api/get-jargons/{jargon_filename}` | ✅ | Fetch jargon glossary JSON |
| `POST` | `/api/ask-rag` | ✅ | Ask a question about an uploaded document |
| `GET` | `/api/export-docx/{report}/{extracted}` | ✅ | Download analysis as .docx |
| `GET` | `/api/chats` | ✅ | List all document Q&A chat sessions |
| `POST` | `/api/chats` | ✅ | Save a document Q&A chat session |
| `DELETE` | `/api/chats/{chat_id}` | ✅ | Delete a chat session |
| `POST` | `/legal-guidance-chat` | ✅ | Ask a general legal question |
| `GET` | `/api/legal-chats` | ✅ | List all legal guidance chat sessions |
| `POST` | `/api/legal-chats` | ✅ | Save a legal guidance chat session |
| `DELETE` | `/api/legal-chats/{chat_id}` | ✅ | Delete a legal guidance chat |
| `POST` | `/api/document-check` | ✅ | Upload file for document health check |

---

### 7. Authentication & Security

**Location:** `backend/auth.py`, `backend/db.py`

#### Authentication Flow

```
User → POST /login (username + password as form-urlencoded)
         │
         ▼
    find_user_by_username()  ← Case-insensitive MongoDB query
         │
         ▼
    verify_password()  ← bcrypt.checkpw(plain, hashed)
         │
         ▼
    create_access_token()  ← JWT signed with HS256, expires in 8 hours
         │
         ▼
    { "access_token": "eyJ...", "token_type": "bearer" }
         │
         ▼
    Frontend stores in localStorage → sent as "Authorization: Bearer <token>"
```

#### Password Security
- Passwords are **never stored in plain text**
- `bcrypt.hashpw()` with auto-generated salt used at signup
- `bcrypt.checkpw()` used at login — timing-safe comparison

#### Password Recovery
- Users set a **security question** at signup (5 choices)
- `/get-security-question/{username}` reveals the question (not the answer)
- `/verify-security` validates the answer → returns a new JWT on success

#### JWT Verification
- All protected endpoints use `get_current_user = Depends(oauth2_scheme)`
- JWT decoded with `python-jose`, username extracted from `sub` claim
- User existence re-verified from MongoDB on every request

---

### 8. Frontend

**Location:** `frontend/`

A pure **HTML + CSS + JavaScript** frontend served via Python's built-in HTTP server. No framework dependencies — fast, lightweight, and universally compatible.

#### Pages & Responsibilities

| Page | JS File | Purpose |
|------|---------|---------|
| `index.html` | `Home.js` | Public landing page with features & CTA |
| `Login.html` | `Loogin.js` | Login form + forgot-password / security question recovery |
| `Signup.html` | `Signup.js` | Multi-step registration with security question selection |
| `MainHomePage.html` | — | Post-login dashboard linking all features |
| `chat.html` | `chat.js` + `backchat.js` | Document upload → summarization → Q&A chat |
| `Legal_chat.html` | `Legal_chat.js` | Standalone general legal guidance chat |
| `Document_check.html` | `Document_check.js` | Document health check upload & report viewer |
| `profile.html` | `profile.js` | View and update user profile details |

#### Frontend–Backend Communication

All JavaScript files use `fetch()` with `http://127.0.0.1:8000` as the API base URL. The JWT token is stored in `localStorage` as `access_token` and sent as:
```javascript
headers: { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
```

---

## 🔄 Complete Workflow Walkthrough

### Workflow A: Document Summarization & Q&A

```
Step 1: User uploads file (chat.html)
   POST /api/upload → returns { filePath, originalFilename }

Step 2: Frontend triggers processing
   POST /api/summarize { filePath }
   → Synchronous: text extracted → _extracted.txt created
   → Returns: { report_filename, extractedFilePath, jargonFilename }
   → Background: T5 summarization, RAG prep, jargon extraction (parallel)

Step 3: Frontend polls for report
   GET /api/get-report/{report_filename}
   → 404 while processing → 200 + { summary } when ready

Step 4: Display results
   GET /api/get-extracted-text/{filename} → Original text
   GET /api/get-jargons/{jargon_filename} → Legal terms glossary

Step 5: User asks questions
   POST /api/ask-rag { extractedFilePath, query }
   → Hybrid BM25+FAISS retrieval → Gemini generates grounded answer
   → Returns: { response, sources, confidence, citation_count }

Step 6: Export report
   GET /api/export-docx/{report_filename}/{extracted_filename}
   → Streamed .docx file download
```

### Workflow B: Legal Guidance Chat

```
Step 1: User types legal question (Legal_chat.html)
   POST /legal-guidance-chat { query }
   → knowledge_base RAG pipeline invoked
   → Returns: { answer, sources, is_faithful, time_taken }

Step 2: Save conversation
   POST /api/legal-chats { chat_id, title, html_content }

Step 3: Load previous chats
   GET /api/legal-chats → list of saved sessions
```

### Workflow C: Document Health Check

```
Step 1: User uploads contract (Document_check.html)
   POST /api/document-check (multipart form with file + doc_type)
   → Text extracted → clause templates applied
   → Returns health score, report, detected/missing clauses

Step 2: Frontend renders results
   → Score gauge visualization
   → Detected clause tags
   → Missing clause warnings with explanations
```

---

## 🛠️ Tech Stack

### Backend
| Technology | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10+ | Core language |
| FastAPI | ≥0.111 | REST API framework |
| Uvicorn | Latest | ASGI server |
| PyMongo | Latest | MongoDB driver |
| python-jose | Latest | JWT encoding/decoding |
| bcrypt | Latest | Password hashing |
| python-dotenv | ≥1.0.1 | Environment variable management |
| python-docx | ≥1.1.2 | DOCX generation & parsing |

### AI / ML
| Technology | Version | Purpose |
|-----------|---------|---------|
| Google Generative AI | ≥0.8.3 | Gemini LLM for text generation |
| sentence-transformers | ≥5.1.1 | Semantic embeddings (all-MiniLM-L6-v2) |
| faiss-cpu | ≥1.12.0 | Vector similarity search |
| rank-bm25 | ≥0.2.2 | Keyword-based BM25 retrieval |
| LangChain | ≥0.3.19 | RAG orchestration framework |
| EasyOCR | ≥1.7.1 | OCR for scanned images |
| PyMuPDF | ≥1.24.4 | PDF text extraction |
| Hugging Face Transformers | ≥4.44.2 | T5 fine-tuned summarizer |
| PyTorch | ≥2.0.0 | Deep learning framework |

### Frontend
| Technology | Purpose |
|-----------|---------|
| HTML5 | Semantic page structure |
| CSS3 | Styling with CSS Grid & Flexbox |
| Vanilla JavaScript | DOM manipulation & API calls |
| Google Fonts (Inter) | Modern typography |

### Database & Infrastructure
| Technology | Purpose |
|-----------|---------|
| MongoDB | NoSQL database for users & chats |
| MongoDB Atlas | Cloud database hosting |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- MongoDB Atlas account (or local MongoDB 6.0+)
- Google Cloud account with Gemini API enabled
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Vinayak9421/LawDecodes.git
cd LawDecodes
git checkout final2026
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirement_final.txt
```

### 4. Set Up Environment Variables

Create `backend/.env`:
```env
MONGO_URI="mongodb+srv://<username>:<password>@<cluster>.mongodb.net/Law_Decodes?retryWrites=true&w=majority"
DB_NAME=Law_Decodes
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

Create `RAG Model/.env`:
```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

> 🔑 Get a Google Gemini API key at: https://aistudio.google.com/app/apikey

### 5. Run the Backend

```bash
cd backend
..\venv\Scripts\uvicorn.exe main:app --reload --timeout-keep-alive 300
# Or on macOS/Linux:
# uvicorn main:app --reload --timeout-keep-alive 300
```

Backend will start at: **http://127.0.0.1:8000**

### 6. Run the Frontend

Open a new terminal:
```bash
cd frontend
python -m http.server 8001
```

Frontend will be available at: **http://localhost:8001/index.html**

### 7. API Documentation

FastAPI auto-generates interactive docs:
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

---

## 📡 API Reference

### Authentication

#### Login
```http
POST /login
Content-Type: application/x-www-form-urlencoded

username=yourname&password=yourpassword
```
```json
{ "access_token": "eyJ...", "token_type": "bearer" }
```

#### Signup
```http
POST /signup
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure123",
  "securityQuestion": 1,
  "securityAnswer": "blue"
}
```

### Document Processing

#### Upload File
```http
POST /api/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

file=@contract.pdf
```
```json
{ "filePath": "backend/uploads/uuid.pdf", "originalFilename": "contract.pdf" }
```

#### Trigger Summarization
```http
POST /api/summarize
Content-Type: application/json

{ "filePath": "backend/uploads/uuid.pdf" }
```
```json
{
  "message": "Full document processing started in parallel.",
  "report_filename": "uuid_ANALYSIS_REPORT.txt",
  "extractedFilePath": "Extraction_Pipeline/summarized_form/uuid_extracted.txt",
  "jargonFilename": "uuid_jargons.json"
}
```

#### Ask RAG Question
```http
POST /api/ask-rag
Authorization: Bearer <token>
Content-Type: application/json

{
  "extractedFilePath": "Extraction_Pipeline/summarized_form/uuid_extracted.txt",
  "query": "What are my obligations under this contract?"
}
```
```json
{
  "response": "Under this contract, you are obligated to...",
  "sources": ["Source 1: ..."],
  "confidence": 0.87,
  "citation_count": 2,
  "retrieved_docs": 5,
  "memory_stats": { ... }
}
```

---

## 🌐 Frontend Pages

| URL | Page | Description |
|-----|------|-------------|
| `/index.html` | 🏠 Landing | Features overview, login/signup CTAs |
| `/Login.html` | 🔑 Login | Username/password form + account recovery |
| `/Signup.html` | 📝 Register | Multi-field registration with security question |
| `/MainHomePage.html` | 🏛️ Dashboard | Feature navigation hub |
| `/chat.html` | 💬 Document Chat | Upload → Analyze → Q&A workflow |
| `/Legal_chat.html` | ⚖️ Legal Guidance | General Indian law question chatbot |
| `/Document_check.html` | 🩺 Doc Health | Contract completeness analyzer |
| `/profile.html` | 👤 Profile | View and edit account details |

---

## 🗺️ Roadmap

- [ ] 🌐 Multilingual support (Hindi, Tamil, Bengali, etc.)
- [ ] 🔊 Text-to-Speech for simplified output
- [ ] 📱 Progressive Web App (PWA) for mobile
- [ ] 🤖 WhatsApp/Telegram bot integration
- [ ] 🧩 Chrome Extension for web page simplification
- [ ] 📋 Clause-by-clause contract explanation mode
- [ ] 🏷️ Document classification and tagging system
- [ ] 📊 Admin analytics dashboard

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** the repository
2. Create a **feature branch**: `git checkout -b feature/your-feature-name`
3. **Commit** your changes: `git commit -m 'feat: add some amazing feature'`
4. **Push** to branch: `git push origin feature/your-feature-name`
5. Open a **Pull Request** against the `final2026` branch

### Code Style
- Follow **PEP 8** for Python code
- Use **meaningful variable names** and add docstrings
- Keep functions **focused** and **single-responsibility**
- Write **descriptive commit messages**

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for full details.

---

<div align="center">

**Built with ❤️ to make justice accessible to every Indian citizen.**

<br/>

*"Law is not a profession of words. It is a profession of service."*

<br/>

⭐ **Star this repo if LawDecodes helped you!** ⭐

<br/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=16&pause=1000&color=4FC3F7&center=true&vCenter=true&width=500&lines=Made+with+%F0%9F%92%99+for+Legal+Literacy;Powered+by+Google+Gemini+%2B+T5+%2B+RAG;Open+Source+%7C+MIT+License" alt="Footer" />

</div>