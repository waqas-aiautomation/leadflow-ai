
const API_URL = "http://127.0.0.1:8000";

const token = sessionStorage.getItem("leadflow_admin_token");

if (!token) {
    window.location.href = "admin-login.html";
}

const leadsTableBody = document.getElementById("leadsTableBody");
const dashboardMessage = document.getElementById("dashboardMessage");

let allLeads = [];

async function loadDashboard() {
    leadsTableBody.innerHTML = `<tr><td colspan="7">Loading leads...</td></tr>`;
    dashboardMessage.textContent = "";

    try {
        const response = await fetch(`${API_URL}/api/leads`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (response.status === 401) {
            sessionStorage.removeItem("leadflow_admin_token");
            window.location.href = "admin-login.html";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to load dashboard data.");
        }

        const data = await response.json();

        allLeads = Array.isArray(data) ? data : data.leads;

        if (!Array.isArray(allLeads)) {
            throw new Error("Invalid leads data received from API.");
        }

        updateStatistics(allLeads);
        displayLeads(allLeads);

    } catch (error) {
        leadsTableBody.innerHTML = `<tr><td colspan="7">Could not load leads. Please check the API server.</td></tr>`;
        dashboardMessage.textContent = error.message;
        dashboardMessage.className = "form-message error";
    }
}

function updateStatistics(leads) {
    const total = leads.length;
    const hot = leads.filter(lead => lead.lead_status === "Hot").length;
    const warm = leads.filter(lead => lead.lead_status === "Warm").length;
    const cold = leads.filter(lead => lead.lead_status === "Cold").length;

    document.getElementById("totalLeads").textContent = total;
    document.getElementById("hotLeads").textContent = hot;
    document.getElementById("warmLeads").textContent = warm;
    document.getElementById("coldLeads").textContent = cold;
}

function displayLeads(leads) {
    if (leads.length === 0) {
        leadsTableBody.innerHTML = `<tr><td colspan="7">No leads found.</td></tr>`;
        return;
    }

    leadsTableBody.innerHTML = leads.map(lead => {
        const statusClass = `status-${lead.lead_status.toLowerCase()}`;

        const date = lead.created_at
            ? new Date(lead.created_at).toLocaleDateString()
            : "N/A";

        return `
            <tr>
                <td><strong>${escapeHTML(lead.name)}</strong><br>${escapeHTML(lead.email)}</td>
                <td>${escapeHTML(lead.business)}</td>
                <td>$${Number(lead.budget).toLocaleString()}</td>
                <td><strong>${lead.lead_score}/100</strong></td>
                <td><span class="lead-status ${statusClass}">${escapeHTML(lead.lead_status)}</span></td>
                <td>${date}</td>
                <td><a class="view-button" href="lead-details.html?id=${encodeURIComponent(lead.id)}">View Details</a></td>
            </tr>
        `;
    }).join("");
}

function filterLeads() {
    const searchTerm = document.getElementById("searchInput").value.toLowerCase().trim();
    const selectedStatus = document.getElementById("statusFilter").value;

    const filteredLeads = allLeads.filter(lead => {
        const matchesSearch =
            lead.name.toLowerCase().includes(searchTerm) ||
            lead.email.toLowerCase().includes(searchTerm) ||
            lead.business.toLowerCase().includes(searchTerm);

        const matchesStatus =
            selectedStatus === "All" ||
            lead.lead_status === selectedStatus;

        return matchesSearch && matchesStatus;
    });

    displayLeads(filteredLeads);
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];
    });
}

document.getElementById("searchInput").addEventListener("input", filterLeads);
document.getElementById("statusFilter").addEventListener("change", filterLeads);

loadDashboard();
// Admin logout
document.getElementById("logoutButton").addEventListener("click", function () {
    sessionStorage.removeItem("leadflow_admin_token");
    window.location.href = "admin-login.html";
});
