
const API_URL = "http://127.0.0.1:8000";

const loginForm = document.getElementById("loginForm");
const loginButton = document.getElementById("loginButton");
const loginMessage = document.getElementById("loginMessage");

loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    loginButton.disabled = true;
    loginButton.textContent = "Signing in...";
    loginMessage.textContent = "";

    try {
        const response = await fetch(`${API_URL}/api/admin/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username: username,
                password: password
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Login failed.");
        }

        sessionStorage.setItem(
            "leadflow_admin_token",
            result.access_token
        );

        loginMessage.textContent = "Login successful! Redirecting...";
        loginMessage.className = "form-message success";

        window.location.href = "dashboard.html";

    } catch (error) {
        loginMessage.textContent = error.message;
        loginMessage.className = "form-message error";

    } finally {
        loginButton.disabled = false;
        loginButton.textContent = "Login";
    }
});
