import os
import uuid
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv
import bcrypt

load_dotenv()
_BACKEND_ENV = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(_BACKEND_ENV):
    load_dotenv(_BACKEND_ENV)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME   = os.getenv("DB_NAME", "lawdecodes")
client    = MongoClient(MONGO_URI)
db        = client[DB_NAME]

users_col     = db["users"]
documents_col = db["documents"]
chats_col     = db["chats"]

doc_check_col  = db["document_check_sessions"]
clause_gen_col = db["clause_generation_sessions"]

SECURITY_QUESTIONS = {
    1: "What is your favourite colour?",
    2: "In which city were you born?",
    3: "What was the name of your first pet?",
    4: "What is your mother's maiden name?",
    5: "What was your first car?"
}

# ─────────────────────────────────────────────────────────────────────────────
# USER AUTH
# ─────────────────────────────────────────────────────────────────────────────

def create_user(username, email, password, security_question_id, security_answer):
    if users_col.find_one({"username": username}):
        return {"success": False, "message": "Username already exists"}
    if users_col.find_one({"email": email}):
        return {"success": False, "message": "Email already registered"}
    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    user_doc = {
        "username":            username,
        "email":               email,
        "password":            hashed_pw,
        "security_question_id": security_question_id,
        "security_answer":     security_answer.lower(),
        "created_at":          datetime.now(timezone.utc),
    }
    users_col.insert_one(user_doc)
    return {"success": True, "message": "User created successfully"}


def find_user_by_username(username):
    return users_col.find_one({"username": {"$regex": f"^{username}$", "$options": "i"}})


def verify_user(username, password):
    user = find_user_by_username(username)
    if not user:
        return False
    stored_password = user["password"]
    try:
        stored_hash = stored_password if isinstance(stored_password, bytes) else bytes(stored_password)
        return bcrypt.checkpw(password.encode("utf-8"), stored_hash)
    except Exception:
        return False


def get_profile_details(username: str):
    user = find_user_by_username(username)
    if user:
        return {"name": user.get("username"), "email": user.get("email")}
    return None


def update_profile_details(username: str, name: str, email: str):
    query      = {"username": {"$regex": f"^{username}$", "$options": "i"}}
    new_values = {"$set": {"username": name, "email": email}}
    result     = users_col.update_one(query, new_values)
    return result.matched_count > 0


# ─────────────────────────────────────────────────────────────────────────────
# CHATS  (chat.html RAG + Legal_chat.html — untouched)
# ─────────────────────────────────────────────────────────────────────────────

def get_user_chats(username: str):
    return list(chats_col.find(
        {"username": {"$regex": f"^{username}$", "$options": "i"}},
        {"_id": 0}
    ))


def save_user_chat(username: str, chat_id: str, title: str, html_content: str):
    query      = {"username": username, "chat_id": chat_id}
    new_values = {"$set": {"title": title, "username": username,
                            "chat_id": chat_id, "html_content": html_content}}
    chats_col.update_one(query, new_values, upsert=True)
    return {"success": True}


def delete_user_chat(username: str, chat_id: str):
    result = chats_col.delete_one({"username": username, "chat_id": chat_id})
    return result.deleted_count > 0


# ─────────────────────────────────────────────────────────────────────────────
# DOCUMENT CHECK SESSIONS
# ─────────────────────────────────────────────────────────────────────────────

def save_doc_check_session(
    username:          str,
    original_filename: str,
    doc_type:          str,
    score:             int,
    clauses:           list,
    missing:           list,
    defective_clauses: list,
    report_text:       str,
    time_taken:        str,
) -> str:
    """
    Persist a document health-check result.
    Returns the generated session_id so the frontend can pass it to
    Clause_generation.html via URL param.
    """
    session_id = str(uuid.uuid4())
    doc_check_col.insert_one({
        "session_id":         session_id,
        "username":           username,
        "original_filename":  original_filename,
        "doc_type":           doc_type,
        "score":              score,
        "clauses":            clauses,
        "missing":            missing,
        "defective_clauses":  defective_clauses,
        "report_text":        report_text,
        "time_taken":         time_taken,
        "created_at":         datetime.now(timezone.utc),
    })
    return session_id


def get_doc_check_sessions(username: str) -> list:
    """Return all sessions for a user, newest first, without Mongo _id."""
    return list(doc_check_col.find(
        {"username": {"$regex": f"^{username}$", "$options": "i"}},
        {"_id": 0}
    ).sort("created_at", -1))


def get_doc_check_session(session_id: str) -> dict | None:
    """Return a single session by session_id."""
    return doc_check_col.find_one({"session_id": session_id}, {"_id": 0})


def delete_doc_check_session(session_id: str, username: str) -> bool:
    result = doc_check_col.delete_one({"session_id": session_id, "username": username})
    return result.deleted_count > 0


# ─────────────────────────────────────────────────────────────────────────────
# CLAUSE GENERATION SESSIONS
# ─────────────────────────────────────────────────────────────────────────────

def save_clause_gen_session(
    username:                 str,
    chat_id:                  str,
    title:                    str,
    messages:                 list,
    source:                   str  = "direct_chat",
    source_doc_session_id:    str  = None,
    imported_defective_clauses: list = None,
) -> str:
    """
    Upsert a clause-generation chat session.
    Returns the chat_id.
    """
    now   = datetime.now(timezone.utc)
    query = {"chat_id": chat_id, "username": username}
    doc   = {
        "chat_id":                    chat_id,
        "username":                   username,
        "title":                      title,
        "source":                     source,
        "source_doc_session_id":      source_doc_session_id,
        "imported_defective_clauses": imported_defective_clauses or [],
        "messages":                   messages,
        "updated_at":                 now,
    }
    clause_gen_col.update_one(
        query,
        {"$set": doc, "$setOnInsert": {"created_at": now}},
        upsert=True,
    )
    return chat_id


def get_clause_gen_sessions(username: str) -> list:
    """Return all sessions for a user, newest-updated first."""
    return list(clause_gen_col.find(
        {"username": {"$regex": f"^{username}$", "$options": "i"}},
        {"_id": 0}
    ).sort("updated_at", -1))


def get_clause_gen_session(chat_id: str, username: str) -> dict | None:
    return clause_gen_col.find_one(
        {"chat_id": chat_id, "username": {"$regex": f"^{username}$", "$options": "i"}},
        {"_id": 0}
    )


def delete_clause_gen_session(chat_id: str, username: str) -> bool:
    result = clause_gen_col.delete_one({"chat_id": chat_id, "username": username})
    return result.deleted_count > 0


# ─────────────────────────────────────────────────────────────────────────────
# PROFILE USAGE STATS  (aggregated across all feature collections)
# ─────────────────────────────────────────────────────────────────────────────

def get_user_activity_stats(username: str) -> dict:
    """
    Return per-feature usage counts for the profile page.
    All counts are computed live from the DB so they stay accurate.
    """
    rag_count         = chats_col.count_documents(
        {"username": {"$regex": f"^{username}$", "$options": "i"},
         "chat_type": {"$ne": "legal_guidance"}}
    )
    legal_chat_count  = chats_col.count_documents(
        {"username": {"$regex": f"^{username}$", "$options": "i"},
         "chat_type": "legal_guidance"}
    )
    doc_check_count   = doc_check_col.count_documents(
        {"username": {"$regex": f"^{username}$", "$options": "i"}}
    )
    clause_gen_count  = clause_gen_col.count_documents(
        {"username": {"$regex": f"^{username}$", "$options": "i"}}
    )

    return {
        "rag_chat_sessions":         rag_count,
        "legal_guidance_sessions":   legal_chat_count,
        "document_checks":           doc_check_count,
        "clause_gen_sessions":       clause_gen_count,
        "total_sessions":            rag_count + legal_chat_count + doc_check_count + clause_gen_count,
    }


def get_admin_dashboard_metrics() -> dict:
    """
    Return comprehensive system metrics for the admin dashboard:
    - total_users
    - total_chats
    - total_doc_checks
    - total_clause_gens
    - users: list of user activities
    """
    users = list(users_col.find({}, {"password": 0, "security_answer": 0, "_id": 0}))
    total_users = len(users)
    total_chats = chats_col.count_documents({})
    total_doc_checks = doc_check_col.count_documents({})
    total_clause_gens = clause_gen_col.count_documents({})

    user_breakdown = []
    for u in users:
        uname = u.get("username", "")
        chat_count = chats_col.count_documents({"username": {"$regex": f"^{uname}$", "$options": "i"}})
        doc_count = doc_check_col.count_documents({"username": {"$regex": f"^{uname}$", "$options": "i"}})
        clause_count = clause_gen_col.count_documents({"username": {"$regex": f"^{uname}$", "$options": "i"}})
        created_at = u.get("created_at")
        if hasattr(created_at, "strftime"):
            created_str = created_at.strftime("%Y-%m-%d %H:%M")
        elif created_at:
            created_str = str(created_at)[:16]
        else:
            created_str = "N/A"

        user_breakdown.append({
            "username": uname,
            "email": u.get("email", ""),
            "chat_count": chat_count,
            "doc_check_count": doc_count,
            "clause_gen_count": clause_count,
            "total_activity": chat_count + doc_count + clause_count,
            "created_at": created_str
        })

    user_breakdown.sort(key=lambda x: x["total_activity"], reverse=True)

    return {
        "total_users": total_users,
        "total_chats": total_chats,
        "total_doc_checks": total_doc_checks,
        "total_clause_gens": total_clause_gens,
        "users": user_breakdown
    }
