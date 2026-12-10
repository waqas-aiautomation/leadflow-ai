
const API_URL = "http://127.0.0.1:8000";

const token = sessionStorage.getItem("leadflow_admin_token");

if (!token) {
    window.location.href = "admin-login.html";
}

const urlParams = new URLSearchParams(window.location.search);
const leadId = urlParams.get("id");

const leadMessage = document.getElementById("leadMessage");

const generateButton = document.getElementById("generateFollowUpButton");
const followUpContainer = document.getElementById("followUpMessage");
const copyButton = document.getElementById("copyFollowUpButton");
const sendButton = document.getElementById("sendFollowUpButton");

const followUpStatus = document.getElementById("followUpStatus");
const followUpSentAt = document.getElementById("followUpSentAt");

// Lead status management
const statusSelect = document.getElementById("leadStatusSelect");
const updateStatusButton = document.getElementById("updateLeadStatusButton");
const statusUpdateMessage = document.getElementById("statusUpdateMessage");

// Internal notes
const internalNotes = document.getElementById("internalNotes");
const saveInternalNotesButton = document.getElementById("saveInternalNotesButton");
const internalNotesMessage = document.getElementById("internalNotesMessage");

// Activity history
const activityHistory = document.getElementById("activityHistory");

let emailAlreadySent = false;


function handleUnauthorized() {
    sessionStorage.removeItem("leadflow_admin_token");
    window.location.href = "admin-login.html";
}


function showError(message) {
    leadMessage.textContent = message;
    leadMessage.className = "form-message error";
}


function showSuccess(message) {
    leadMessage.textContent = message;
    leadMessage.className = "form-message success";
}


// Update follow-up email status
function updateFollowUpStatus(sentAt) {

    emailAlreadySent = Boolean(sentAt);

    if (emailAlreadySent) {

        followUpStatus.textContent = "Sent";
        followUpStatus.style.color = "#16a34a";

        followUpSentAt.textContent =
            new Date(sentAt + "Z").toLocaleString();

        sendButton.disabled = true;
        sendButton.textContent = "Email Already Sent";

        generateButton.disabled = true;
        generateButton.textContent = "Email Already Sent";

    } else {

        followUpStatus.textContent = "Not Sent";
        followUpStatus.style.color = "#d97706";

        followUpSentAt.textContent = "Not available";

        sendButton.disabled = !followUpContainer.textContent.trim();
        sendButton.textContent = "Send Email";

        generateButton.disabled = false;
        generateButton.textContent = "Generate Follow-up Message";
    }
}


// Load activity history - Professional CRM Timeline
async function loadActivityHistory() {

    if (!token || !leadId) return;

    activityHistory.textContent = "Loading activity history...";

    try {

        const response = await fetch(
            `${API_URL}/api/leads/${encodeURIComponent(leadId)}/activities`,
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const result = await response.json();

        if (response.status === 401) {
            handleUnauthorized();
            return;
        }

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not load activity history."
            );
        }

        activityHistory.innerHTML = "";

        if (!result.activities || result.activities.length === 0) {

            const emptyMessage = document.createElement("p");

            emptyMessage.textContent = "No activity recorded yet.";

            activityHistory.appendChild(emptyMessage);

            return;
        }

        result.activities.forEach(function (activity) {

            const activityItem = document.createElement("div");
            activityItem.className = "activity-item";

            const icon = document.createElement("div");
            icon.className = "activity-icon";

            const actionIcons = {
                "Status Changed": "↔",
                "Internal Notes Updated": "📝",
                "Follow-up Generated": "✨",
                "Follow-up Email Sent": "✉️"
            };

            icon.textContent =
                actionIcons[activity.action] || "•";

            const content = document.createElement("div");
            content.className = "activity-content";

            const title = document.createElement("h3");
            title.textContent = activity.action;

            const details = document.createElement("p");
            details.textContent = activity.details || "";

            const date = document.createElement("small");

            date.textContent = activity.created_at
                ? new Date(activity.created_at + "Z").toLocaleString()
                : "Date unavailable";

            content.appendChild(title);
            content.appendChild(details);
            content.appendChild(date);

            activityItem.appendChild(icon);
            activityItem.appendChild(content);

            activityHistory.appendChild(activityItem);

        });

    } catch (error) {

        activityHistory.textContent = error.message;

    }
}


// Load lead information
async function loadLeadDetails() {

    if (!token) return;

    if (!leadId || !/^\d+$/.test(leadId)) {
        showError("Invalid lead ID.");
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/api/leads/${encodeURIComponent(leadId)}`,
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const lead = await response.json();

        if (response.status === 401) {
            handleUnauthorized();
            return;
        }

        if (!response.ok) {
            throw new Error(
                lead.detail || "Could not load lead details."
            );
        }

        let analysis = {};

        try {

            if (typeof lead.ai_analysis === "string") {
                analysis = JSON.parse(lead.ai_analysis || "{}");
            } else {
                analysis = lead.ai_analysis || {};
            }

        } catch {
            throw new Error("The saved AI analysis could not be read.");
        }


        document.getElementById("leadName").textContent = lead.name;

        document.getElementById("leadEmail").textContent = lead.email;

        document.getElementById("leadBusiness").textContent = lead.business;

        document.getElementById("leadBudget").textContent =
            `$${Number(lead.budget).toLocaleString()} USD`;

        document.getElementById("leadDate").textContent =
            lead.created_at
                ? new Date(lead.created_at + "Z").toLocaleString()
                : "Not available";

        document.getElementById("leadScore").textContent =
            `${lead.lead_score}/100`;

        const statusElement = document.getElementById("leadStatus");

        statusElement.textContent = lead.lead_status;

        statusElement.className =
            `lead-status status-${String(lead.lead_status).toLowerCase()}`;

        // Load current status into dropdown
        statusSelect.value = lead.lead_status;

        // Load saved internal notes
        internalNotes.value = lead.internal_notes || "";

        document.getElementById("buyingIntent").textContent =
            lead.buying_intent || "Not available";

        document.getElementById("leadUrgency").textContent =
            analysis.urgency || "Not available";

        document.getElementById("leadRequirement").textContent =
            lead.requirement;

        document.getElementById("aiSummary").textContent =
            analysis.summary || "Not available";

        document.getElementById("recommendedService").textContent =
            analysis.recommended_service || "Not available";

        document.getElementById("aiReasoning").textContent =
            analysis.reasoning || "Not available";


        // Display saved follow-up email
        if (lead.follow_up_message) {

            followUpContainer.textContent = lead.follow_up_message;

            followUpContainer.style.display = "block";

            copyButton.disabled = false;

        }

        // Display email status
        updateFollowUpStatus(lead.follow_up_sent_at);

        // Load activity history
        await loadActivityHistory();

    } catch (error) {

        showError(error.message);

    }
}


loadLeadDetails();


// UPDATE LEAD STATUS
updateStatusButton.addEventListener("click", async function () {

    if (!token || !leadId) return;

    const selectedStatus = statusSelect.value;

    updateStatusButton.disabled = true;
    updateStatusButton.textContent = "Updating...";

    statusUpdateMessage.textContent = "";
    statusUpdateMessage.className = "form-message";

    try {

        const response = await fetch(
            `${API_URL}/api/leads/${encodeURIComponent(leadId)}/status`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({
                    lead_status: selectedStatus
                })
            }
        );

        const result = await response.json();

        if (response.status === 401) {
            handleUnauthorized();
            return;
        }

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not update lead status."
            );
        }

        const statusElement = document.getElementById("leadStatus");

        statusElement.textContent = result.lead_status;

        statusElement.className =
            `lead-status status-${String(result.lead_status).toLowerCase()}`;

        statusUpdateMessage.textContent =
            "Lead status updated successfully!";

        statusUpdateMessage.className = "form-message success";

        // Refresh activity history
        await loadActivityHistory();

    } catch (error) {

        statusUpdateMessage.textContent = error.message;

        statusUpdateMessage.className = "form-message error";

    } finally {

        updateStatusButton.disabled = false;

        updateStatusButton.textContent = "Update Lead Status";

    }

});


// SAVE INTERNAL NOTES
saveInternalNotesButton.addEventListener("click", async function () {

    if (!token || !leadId) return;

    const notes = internalNotes.value;

    saveInternalNotesButton.disabled = true;
    saveInternalNotesButton.textContent = "Saving...";

    internalNotesMessage.textContent = "";
    internalNotesMessage.className = "form-message";

    try {

        const response = await fetch(
            `${API_URL}/api/leads/${encodeURIComponent(leadId)}/notes`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({
                    internal_notes: notes
                })
            }
        );

        const result = await response.json();

        if (response.status === 401) {
            handleUnauthorized();
            return;
        }

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not save internal notes."
            );
        }

        internalNotesMessage.textContent =
            "Internal notes saved successfully!";

        internalNotesMessage.className = "form-message success";

        // Refresh activity history
        await loadActivityHistory();

    } catch (error) {

        internalNotesMessage.textContent = error.message;

        internalNotesMessage.className = "form-message error";

    } finally {

        saveInternalNotesButton.disabled = false;
        saveInternalNotesButton.textContent = "Save Notes";

    }

});


// GENERATE AI FOLLOW-UP EMAIL
generateButton.addEventListener("click", async function (event) {

    event.preventDefault();

    if (!token || !leadId || emailAlreadySent) return;

    generateButton.disabled = true;
    copyButton.disabled = true;
    sendButton.disabled = true;

    generateButton.textContent = "Generating Message...";

    followUpContainer.style.display = "block";

    followUpContainer.textContent =
        "Gemini AI is preparing your email...";

    followUpContainer.className = "follow-up-message";

    try {

        const response = await fetch(
            `${API_URL}/api/leads/${encodeURIComponent(leadId)}/generate-follow-up`,
            {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const result = await response.json();

        if (response.status === 401) {
            handleUnauthorized();
            return;
        }

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not generate follow-up message."
            );
        }

        followUpContainer.textContent = result.follow_up_message;

        followUpContainer.style.display = "block";

        copyButton.disabled = false;
        sendButton.disabled = false;

        showSuccess("Follow-up email generated successfully.");

        // Refresh activity history
        await loadActivityHistory();

    } catch (error) {

        followUpContainer.textContent = error.message;

        followUpContainer.style.display = "block";

        followUpContainer.className = "follow-up-message error";

    } finally {

        generateButton.disabled = false;

        generateButton.textContent = "Generate Follow-up Message";

    }

});


// COPY GENERATED EMAIL
copyButton.addEventListener("click", async function () {

    const emailText = followUpContainer.textContent.trim();

    if (!emailText || copyButton.disabled) return;

    try {

        await navigator.clipboard.writeText(emailText);

        copyButton.textContent = "Copied!";

    } catch (error) {

        alert("Could not copy email. Please copy it manually.");

    }

});


// SEND GENERATED EMAIL
sendButton.addEventListener("click", async function () {

    if (!token || !leadId || sendButton.disabled || emailAlreadySent) return;

    const confirmed = window.confirm(
        "Are you sure you want to send this follow-up email to this lead?"
    );

    if (!confirmed) return;

    sendButton.disabled = true;

    sendButton.textContent = "Sending Email...";

    try {

        const response = await fetch(
            `${API_URL}/api/leads/${encodeURIComponent(leadId)}/send-follow-up`,
            {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const result = await response.json();

        if (response.status === 401) {
            handleUnauthorized();
            return;
        }

        if (response.status === 409) {

            updateFollowUpStatus(true);

            throw new Error(
                result.detail || "This follow-up email was already sent."
            );

        }

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not send follow-up email."
            );
        }

        updateFollowUpStatus(result.follow_up_sent_at);

        showSuccess(
            `Follow-up email successfully sent to ${result.email}`
        );

        // Refresh activity history
        await loadActivityHistory();

    } catch (error) {

        if (!emailAlreadySent) {
            sendButton.disabled = false;
            sendButton.textContent = "Send Email";
        }

        showError(error.message);

    }

});


// ADMIN LOGOUT
document.getElementById("logoutButton").addEventListener("click", function () {

    sessionStorage.removeItem("leadflow_admin_token");

    window.location.href = "admin-login.html";

});
