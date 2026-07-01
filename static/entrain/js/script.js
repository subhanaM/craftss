/**
 * Entrain Labs - Admissions CTA Form Asynchronous AJAX controller.
 */
document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("admissions-form");
    const submitBtn = document.getElementById("submit-btn");
    const btnText = submitBtn.querySelector(".btn-text");
    const btnLoader = submitBtn.querySelector(".btn-loader");
    const formResponse = document.getElementById("form-response");
    const alertText = formResponse.querySelector(".alert-text");
    const alertIcon = formResponse.querySelector(".alert-icon-container i");

    // Input elements
    const fullNameInput = document.getElementById("full_name");
    const emailInput = document.getElementById("email");
    const phoneNumberInput = document.getElementById("phone_number");

    // Error elements
    const nameError = document.getElementById("name-error");
    const emailError = document.getElementById("email-error");
    const phoneError = document.getElementById("phone-error");

    // Helpers for validation
    const validateEmail = (email) => {
        return /^[\w\.-]+@[\w\.-]+\.\w+$/.test(email);
    };

    const validatePhone = (phone) => {
        // Allows digits, spaces, dashes, parentheses and a leading plus sign
        return /^\+?[\d\s\-\(\)]{7,20}$/.test(phone);
    };

    const clearErrors = () => {
        nameError.textContent = "";
        emailError.textContent = "";
        phoneError.textContent = "";
        
        fullNameInput.style.borderColor = "";
        emailInput.style.borderColor = "";
        phoneNumberInput.style.borderColor = "";
    };

    const showError = (input, errorEl, message) => {
        errorEl.textContent = message;
        input.style.borderColor = "var(--magenta)";
        input.focus();
    };

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        clearErrors();
        
        let isValid = true;
        const nameVal = fullNameInput.value.trim();
        const emailVal = emailInput.value.trim();
        const phoneVal = phoneNumberInput.value.trim();

        // Client-side validations
        if (!nameVal) {
            showError(fullNameInput, nameError, "Full Name is required.");
            isValid = false;
        } else if (nameVal.length < 2) {
            showError(fullNameInput, nameError, "Full Name must be at least 2 characters.");
            isValid = false;
        }

        if (!emailVal) {
            showError(emailInput, emailError, "Email Address is required.");
            isValid = false;
        } else if (!validateEmail(emailVal)) {
            showError(emailInput, emailError, "Please enter a valid email address.");
            isValid = false;
        }

        if (!phoneVal) {
            showError(phoneNumberInput, phoneError, "Phone Number is required.");
            isValid = false;
        } else if (!validatePhone(phoneVal)) {
            showError(phoneNumberInput, phoneError, "Please enter a valid phone number (minimum 7 digits).");
            isValid = false;
        }

        if (!isValid) return;

        // Enter loading/submitting state
        btnText.classList.add("hidden");
        btnLoader.classList.remove("hidden");
        submitBtn.disabled = true;
        formResponse.classList.add("hidden");

        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
        const payload = {
            full_name: nameVal,
            email: emailVal,
            phone_number: phoneVal
        };

        try {
            // Perform asynchronous AJAX request
            const response = await fetch("", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            // Exit loading state
            btnText.classList.remove("hidden");
            btnLoader.classList.add("hidden");
            submitBtn.disabled = false;

            if (response.ok && data.status === "success") {
                // Success output
                formResponse.classList.remove("hidden");
                formResponse.className = "form-response-alert success";
                alertIcon.className = "fa-solid fa-circle-check";
                alertText.textContent = data.message;
                form.reset(); // Clear input fields
            } else {
                // Validation error or failure from backend
                formResponse.classList.remove("hidden");
                formResponse.className = "form-response-alert error";
                alertIcon.className = "fa-solid fa-triangle-exclamation";
                alertText.textContent = data.message || "An error occurred. Please check inputs and try again.";
            }
        } catch (error) {
            // Network failures
            btnText.classList.remove("hidden");
            btnLoader.classList.add("hidden");
            submitBtn.disabled = false;

            formResponse.classList.remove("hidden");
            formResponse.className = "form-response-alert error";
            alertIcon.className = "fa-solid fa-triangle-exclamation";
            alertText.textContent = "Network error. Unable to establish connection to Entrain orbit. Try again.";
            console.error("Fetch Exception:", error);
        }
    });
});
