
import json
import hmac
import urllib.request
import urllib.error

from fastapi import (
    FastAPI,
    HTTPException,
    Query,
    BackgroundTasks,
    Depends
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from database import (
    get_connection,
    create_tables,
    log_activity,
    get_lead_activities
)

from ai_engine import analyze_lead, generate_follow_up_message
from lead_scoring import calculate_lead_score
from schemas import LeadCreate

from config import (
    N8N_WEBHOOK_URL,
    N8N_SEND_EMAIL_WEBHOOK_URL,
    ADMIN_USERNAME,
    ADMIN_TOKEN_EXPIRE_MINUTES
)

from auth import (
    verify_admin_password,
    create_access_token,
    require_admin
)


class AdminLogin(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


class LeadStatusUpdate(BaseModel):
    lead_status: str = Field(pattern="^(Hot|Warm|Cold)$")


class LeadNotesUpdate(BaseModel):
    internal_notes: str = Field(default="", max_length=5000)


def send_lead_to_n8n(lead_data: dict):
    """Send a newly qualified lead to n8n."""

    if not N8N_WEBHOOK_URL:
        print("n8n notification skipped: webhook URL is not configured.")
        return

    try:
        payload = json.dumps(lead_data).encode("utf-8")

        request = urllib.request.Request(
            N8N_WEBHOOK_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            print(f"n8n notification sent. Status: {response.status}")

    except Exception as error:
        print(f"n8n notification failed: {error}")


def send_follow_up_to_n8n(email: str, message: str):
    """Send a follow-up email through n8n."""

    if not N8N_SEND_EMAIL_WEBHOOK_URL:
        raise HTTPException(
            status_code=503,
            detail="Email automation webhook is not configured."
        )

    payload = {
        "email": email,
        "subject": "Following up on your inquiry - LeadFlow AI",
        "message": message
    }

    try:
        request_data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            N8N_SEND_EMAIL_WEBHOOK_URL,
            data=request_data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status >= 400:
                raise HTTPException(
                    status_code=502,
                    detail="The email automation service could not send the email."
                )

            return response.status

    except HTTPException:
        raise

    except urllib.error.HTTPError as error:
        print(f"Email webhook HTTP error: {error.code}")
        raise HTTPException(
            status_code=502,
            detail="The email automation service returned an error."
        )

    except Exception as error:
        print(f"Email sending failed: {error}")
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the email automation service."
        )


app = FastAPI(
    title="LeadFlow AI",
    description="AI-powered Lead Management and Qualification Platform",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    create_tables()


@app.get("/")
def home():
    return {
        "message": "LeadFlow AI API is running!",
        "version": "1.0.0"
    }


# ADMIN LOGIN
@app.post("/api/admin/login")
def admin_login(credentials: AdminLogin):

    if not ADMIN_USERNAME:
        raise HTTPException(
            status_code=503,
            detail="Admin login is not configured."
        )

    username_valid = hmac.compare_digest(
        credentials.username.encode("utf-8"),
        ADMIN_USERNAME.encode("utf-8")
    )

    password_valid = verify_admin_password(credentials.password)

    if not username_valid or not password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    try:
        token = create_access_token(ADMIN_USERNAME)

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Authentication service is not configured."
        )

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": ADMIN_TOKEN_EXPIRE_MINUTES * 60
    }


# PUBLIC CUSTOMER LEAD SUBMISSION
@app.post("/api/leads", status_code=201)
def create_lead(
    lead: LeadCreate,
    background_tasks: BackgroundTasks
):

    try:
        analysis = analyze_lead(
            name=lead.name,
            business=lead.business,
            budget=lead.budget,
            requirement=lead.requirement
        )

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    try:
        scoring = calculate_lead_score(
            budget=lead.budget,
            requirement=lead.requirement,
            ai_analysis=analysis
        )

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail=f"Lead scoring failed: {error}"
        )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO leads (
                name, email, business, budget,
                requirement, ai_analysis, buying_intent,
                lead_score, lead_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            lead.name,
            str(lead.email),
            lead.business,
            lead.budget,
            lead.requirement,
            json.dumps(analysis),
            analysis["buying_intent"],
            scoring["lead_score"],
            scoring["lead_status"]
        ))

        connection.commit()
        lead_id = cursor.lastrowid

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the lead."
        )

    finally:
        connection.close()

    # Record lead creation in activity history
    log_activity(
        lead_id,
        "Lead Created",
        "New lead submitted through the customer website."
    )

    background_tasks.add_task(
        send_lead_to_n8n,
        {
            "id": lead_id,
            "name": lead.name,
            "email": str(lead.email),
            "business": lead.business,
            "budget": lead.budget,
            "lead_score": scoring["lead_score"],
            "lead_status": scoring["lead_status"],
            "requirement": lead.requirement
        }
    )

    return {
        "message": "Lead successfully qualified!",
        "lead_id": lead_id,
        "lead_score": scoring["lead_score"],
        "lead_status": scoring["lead_status"],
        "ai_analysis": analysis
    }


# PROTECTED: VIEW ALL LEADS
@app.get("/api/leads")
def get_leads(
    status: str | None = Query(
        default=None,
        pattern="^(Hot|Warm|Cold|Pending)$"
    ),
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if status:
            cursor.execute("""
                SELECT * FROM leads
                WHERE lead_status = ?
                ORDER BY created_at DESC
            """, (status,))
        else:
            cursor.execute("""
                SELECT * FROM leads
                ORDER BY created_at DESC
            """)

        leads = [dict(row) for row in cursor.fetchall()]

        return {"leads": leads}

    finally:
        connection.close()


# PROTECTED: VIEW INDIVIDUAL LEAD
@app.get("/api/leads/{lead_id}")
def get_lead(
    lead_id: int,
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM leads WHERE id = ?",
            (lead_id,)
        )

        lead = cursor.fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        result = dict(lead)

        result["ai_analysis"] = (
            json.loads(result["ai_analysis"])
            if result["ai_analysis"]
            else None
        )

        return result

    finally:
        connection.close()


# PROTECTED: DASHBOARD STATISTICS
@app.get("/api/dashboard/stats")
def dashboard_stats(
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_leads,
                SUM(CASE WHEN lead_status = 'Hot' THEN 1 ELSE 0 END) AS hot_leads,
                SUM(CASE WHEN lead_status = 'Warm' THEN 1 ELSE 0 END) AS warm_leads,
                SUM(CASE WHEN lead_status = 'Cold' THEN 1 ELSE 0 END) AS cold_leads,
                AVG(lead_score) AS average_score
            FROM leads
        """)

        stats = dict(cursor.fetchone())

        for key in ("hot_leads", "warm_leads", "cold_leads"):
            stats[key] = stats[key] or 0

        stats["average_score"] = round(
            stats["average_score"] or 0, 2
        )

        return stats

    finally:
        connection.close()


# PROTECTED: GENERATE AI FOLLOW-UP
@app.post("/api/leads/{lead_id}/generate-follow-up")
def create_follow_up(
    lead_id: int,
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM leads WHERE id = ?",
            (lead_id,)
        )

        lead = cursor.fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        lead = dict(lead)

        try:
            if isinstance(lead["ai_analysis"], str):
                ai_analysis = json.loads(lead["ai_analysis"])
            else:
                ai_analysis = lead["ai_analysis"] or {}

        except (json.JSONDecodeError, TypeError):
            raise HTTPException(
                status_code=500,
                detail="Could not read the saved AI analysis."
            )

        try:
            message = generate_follow_up_message(
                name=lead["name"],
                business=lead["business"],
                budget=lead["budget"],
                requirement=lead["requirement"],
                ai_analysis=ai_analysis
            )

        except (ValueError, RuntimeError) as error:
            raise HTTPException(
                status_code=502,
                detail=str(error)
            )

        cursor.execute("""
            UPDATE leads
            SET follow_up_message = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (message, lead_id))

        connection.commit()

        log_activity(
            lead_id,
            "Follow-up Generated",
            "AI generated a personalized follow-up message."
        )

        return {
            "message": "Follow-up message generated successfully.",
            "lead_id": lead_id,
            "follow_up_message": message
        }

    finally:
        connection.close()


# PROTECTED: SEND GENERATED FOLLOW-UP EMAIL
@app.post("/api/leads/{lead_id}/send-follow-up")
def send_follow_up(
    lead_id: int,
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT email, follow_up_message, follow_up_sent_at
            FROM leads
            WHERE id = ?
        """, (lead_id,))

        lead = cursor.fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        email = lead["email"]
        message = lead["follow_up_message"]
        sent_at = lead["follow_up_sent_at"]

        if sent_at:
            raise HTTPException(
                status_code=409,
                detail=f"Follow-up email was already sent at {sent_at}."
            )

        if not message or not message.strip():
            raise HTTPException(
                status_code=400,
                detail="Generate a follow-up email before sending."
            )

    finally:
        connection.close()

    send_follow_up_to_n8n(
        email=email,
        message=message
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE leads
            SET follow_up_sent_at = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
              AND follow_up_sent_at IS NULL
        """, (lead_id,))

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=409,
                detail="The follow-up email sending status could not be updated."
            )

        cursor.execute(
            "SELECT follow_up_sent_at FROM leads WHERE id = ?",
            (lead_id,)
        )

        sent_at = cursor.fetchone()["follow_up_sent_at"]

        log_activity(
            lead_id,
            "Follow-up Email Sent",
            f"Follow-up email sent to {email}."
        )

        return {
            "message": "Follow-up email sent successfully.",
            "lead_id": lead_id,
            "email": email,
            "follow_up_sent_at": sent_at
        }

    finally:
        connection.close()


# PROTECTED: UPDATE LEAD STATUS
@app.put("/api/leads/{lead_id}/status")
def update_lead_status(
    lead_id: int,
    status_data: LeadStatusUpdate,
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT lead_status FROM leads
            WHERE id = ?
        """, (lead_id,))

        lead = cursor.fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        old_status = lead["lead_status"]
        new_status = status_data.lead_status

        cursor.execute("""
            UPDATE leads
            SET lead_status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_status, lead_id))

        connection.commit()

        if old_status != new_status:
            log_activity(
                lead_id,
                "Status Changed",
                f"Lead status changed from {old_status} to {new_status}."
            )

        return {
            "message": "Lead status updated successfully.",
            "lead_id": lead_id,
            "lead_status": new_status
        }

    finally:
        connection.close()


# PROTECTED: SAVE INTERNAL NOTES
@app.put("/api/leads/{lead_id}/notes")
def update_lead_notes(
    lead_id: int,
    notes_data: LeadNotesUpdate,
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id FROM leads
            WHERE id = ?
        """, (lead_id,))

        lead = cursor.fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

        cursor.execute("""
            UPDATE leads
            SET internal_notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (notes_data.internal_notes, lead_id))

        connection.commit()

        log_activity(
            lead_id,
            "Internal Notes Updated",
            "Admin updated the internal notes."
        )

        return {
            "message": "Internal notes saved successfully.",
            "lead_id": lead_id,
            "internal_notes": notes_data.internal_notes
        }

    finally:
        connection.close()


# PROTECTED: VIEW LEAD ACTIVITY HISTORY
@app.get("/api/leads/{lead_id}/activities")
def get_lead_activity_history(
    lead_id: int,
    admin: str = Depends(require_admin)
):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM leads WHERE id = ?",
            (lead_id,)
        )

        lead = cursor.fetchone()

        if lead is None:
            raise HTTPException(
                status_code=404,
                detail="Lead not found."
            )

    finally:
        connection.close()

    activities = get_lead_activities(lead_id)

    return {
        "success": True,
        "lead_id": lead_id,
        "activities": activities
    }
