import os
import shutil
import uuid
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List
from starlette.responses import FileResponse

# Import from your other local files
from db import (
    create_user, find_user_by_username, get_profile_details, 
    update_profile_details, get_user_chats, save_user_chat, 
    delete_user_chat, SECURITY_QUESTIONS
)
from auth import create_access_token, get_current_user, verify_password

# --- Add Extraction Pipeline to Python Path ---
# This ensures the backend can import and run the pipeline code.
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIRECTORY = BASE_DIR / "backend" / "uploads"
EXTRACTION_PIPELINE_DIR = BASE_DIR / "Extraction_Pipeline"
# --- NEW: Define the dedicated output directory ---
SUMMARIZED_FORM_DIR = EXTRACTION_PIPELINE_DIR / "summarized_form"
sys.path.append(str(EXTRACTION_PIPELINE_DIR))

# Import the main function from your extraction pipeline
from main_flow import main as process_document_pipeline

# Ensure the upload directory exists
os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)
os.makedirs(SUMMARIZED_FORM_DIR, exist_ok=True) # Create the new folder

app = FastAPI()

# Standard CORS middleware to allow frontend communication
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"]
)

# --- Pydantic Models ---
class SignupRequest(BaseModel):
    username: str; email: str; password: str; securityQuestion: int; securityAnswer: str
class ProfileUpdateRequest(BaseModel):
    name: str; email: str
class Chat(BaseModel):
    username: str; chat_id: str; title: str; html_content: str = ""
class ChatSaveRequest(BaseModel):
    chat_id: str; title: str; html_content: str
class SecurityAnswerRequest(BaseModel):
    username: str; securityAnswer: str
class SummarizeRequest(BaseModel):
    filePath: str

# --- AUTH, SIGNUP, & PROFILE ENDPOINTS ---
@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = find_user_by_username(form_data.username)
    if not user or not verify_password(form_data.password, user.get('password')):
        raise HTTPException(status_code=401, detail="Incorrect username or password", headers={"WWW-Authenticate": "Bearer"})
    access_token = create_access_token(data={"sub": user.get('username')})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/signup")
def signup(data: SignupRequest):
    result = create_user(data.username.strip(), data.email.strip(), data.password.strip(), data.securityQuestion, data.securityAnswer.strip().lower())
    if not result["success"]: raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.get("/security-questions")
def get_questions():
    return {"questions": SECURITY_QUESTIONS}

@app.get("/get-security-question/{username}")
def get_security_question(username: str):
    user = find_user_by_username(username.strip())
    if not user: raise HTTPException(status_code=404, detail="User not found")
    question_id = user.get("security_question_id")
    question_text = SECURITY_QUESTIONS.get(int(question_id))
    if not question_text: raise HTTPException(status_code=500, detail="Security question not found for user")
    return {"securityQuestion": question_text}

@app.get("/api/profile")
def profile(current_user: str = Depends(get_current_user)):
    profile_details = get_profile_details(current_user)
    if not profile_details: raise HTTPException(status_code=404, detail="User not found")
    return profile_details

@app.put("/api/profile")
def update_profile(data: ProfileUpdateRequest, current_user: str = Depends(get_current_user)):
    if not update_profile_details(current_user, data.name, data.email):
        raise HTTPException(status_code=400, detail="Could not update profile")
    return {"message": "Profile updated successfully"}

# --- CHAT HISTORY ENDPOINTS ---
@app.get("/api/chats", response_model=List[Chat])
def chats(current_user: str = Depends(get_current_user)):
    return get_user_chats(current_user)

@app.post("/api/chats")
def save_chat(data: ChatSaveRequest, current_user: str = Depends(get_current_user)):
    if not save_user_chat(current_user, data.chat_id, data.title, data.html_content)["success"]:
        raise HTTPException(status_code=500, detail="Could not save chat.")
    return {"message": "Chat saved successfully"}

@app.delete("/api/chats/{chat_id}")
def delete_chat(chat_id: str, current_user: str = Depends(get_current_user)):
    if not delete_user_chat(current_user, chat_id):
        raise HTTPException(status_code=404, detail="Chat not found or could not be deleted.")
    return {"message": "Chat deleted successfully."}

# --- FILE & SUMMARIZATION ENDPOINTS (UPDATED) ---
@app.post("/api/upload")
def upload_file(file: UploadFile = File(...), current_user: str = Depends(get_current_user)):
    try:
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = UPLOAD_DIRECTORY / unique_filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"filePath": f"backend/uploads/{unique_filename}", "originalFilename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not upload file: {e}")

@app.get("/uploads/{filename}")
def get_uploaded_file(filename: str):
    file_path = UPLOAD_DIRECTORY / filename
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)

@app.post("/api/summarize")
def summarize_document(data: SummarizeRequest, background_tasks: BackgroundTasks, current_user: str = Depends(get_current_user)):
    document_path = BASE_DIR / data.filePath
    if not os.path.exists(document_path):
        raise HTTPException(status_code=404, detail="Document to be summarized not found.")

    # --- UPDATED: Define the final report path inside the new folder ---
    base_name = os.path.splitext(os.path.basename(document_path))[0]
    report_filename = f"{base_name}_ANALYSIS_REPORT.txt"
    report_full_path = str(SUMMARIZED_FORM_DIR / report_filename) # Use the new directory path

    background_tasks.add_task(process_document_pipeline, str(document_path), report_full_path)

    return {"message": "Summarization process started.", "report_filename": report_filename}

@app.get("/api/get-report/{report_filename}")
def get_summary_report(report_filename: str, current_user: str = Depends(get_current_user)):
    # --- UPDATED: Look for the report in the new folder ---
    report_path = SUMMARIZED_FORM_DIR / report_filename # Use the new directory path
    
    if not report_path.is_file():
        raise HTTPException(status_code=404, detail="Report not yet available or does not exist.")
    
    with open(report_path, "r", encoding="utf-8") as f:
        report_content = f.read()
    
    return {"summary": report_content}
