
const API_URL = "http://127.0.0.1:8000";

const leadForm = document.getElementById("leadForm");
const submitButton = document.getElementById("submitButton");
const formMessage = document.getElementById("formMessage");


leadForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    // Collect customer information
    const leadData = {
        name: document.getElementById("name").value.trim(),
        email: document.getElementById("email").value.trim(),
        business: document.getElementById("business").value.trim(),
        budget: Number(document.getElementById("budget").value),
        requirement: document.getElementById("requirement").value.trim()
    };

    // Show loading state
    submitButton.disabled = true;
    submitButton.textContent = "Analyzing Your Requirements...";

    formMessage.textContent = "";
    formMessage.className = "form-message";

    try {

        // Send information to FastAPI
        const response = await fetch(`${API_URL}/api/leads`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(leadData)

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Unable to submit your requirements."
            );
        }

        // Display success message
        formMessage.className = "form-message success";

        formMessage.textContent =
            `Thank you, ${leadData.name}! Your requirements were received successfully. Our team will review them shortly.`;

        // Reset the form
        leadForm.reset();

    } catch (error) {

        formMessage.className = "form-message error";

        formMessage.textContent =
            error.message || "Something went wrong. Please try again.";

    } finally {

        // Restore button
        submitButton.disabled = false;
        submitButton.textContent = "Submit My Requirements";

    }

});
