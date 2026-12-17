// ---------- MENU / NAVIGATION ----------

document.addEventListener("DOMContentLoaded", function () {

    console.log("HR Policy Assistant JavaScript loaded!");

    const dropdownBtn = document.getElementById("dropdownBtn");
    const dropdownContent = document.getElementById("dropdownContent");

    if (!dropdownBtn || !dropdownContent) {
        console.error("Dropdown elements not found!");
        return;
    }

    // Open / close helpers
    function openMenu() {
        dropdownContent.classList.add("show");
        dropdownBtn.setAttribute("aria-expanded", "true");
    }

    function closeMenu() {
        dropdownContent.classList.remove("show");
        dropdownBtn.setAttribute("aria-expanded", "false");
    }

    // Toggle menu when the button is clicked
    dropdownBtn.addEventListener("click", function (event) {
        event.stopPropagation();
        console.log("Menu button clicked!");

        if (dropdownContent.classList.contains("show")) {
            closeMenu();
        } else {
            openMenu();
        }
    });

    // Menu item clicks (event delegation)
    dropdownContent.addEventListener("click", function (event) {
        const button = event.target.closest("[data-page]");
        if (!button) return;

        showMenu(button.getAttribute("data-page"));
        closeMenu();
    });

    // Close when clicking outside the menu
    document.addEventListener("click", function (event) {
        if (!event.target.closest(".menu-dropdown")) {
            closeMenu();
        }
    });

    // Close with the Escape key
    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeMenu();
        }
    });

    // Show the selected section
    function showMenu(page) {

        const sections = {
            home: document.getElementById("homeSection"),
            handbook: document.getElementById("handbookSection"),
            chatbot: document.getElementById("chatbotSection")
        };

        if (!sections[page]) {
            console.error("Page not found:", page);
            return;
        }

        Object.keys(sections).forEach(function (key) {
            if (sections[key]) {
                sections[key].hidden = true;
            }
        });

        sections[page].hidden = false;
        console.log("Displaying page:", page);
    }

    // Home page is the default
    showMenu("home");
});


// ---------- CHATBOT QUESTION SUBMISSION ----------

async function askQuestion() {

    const question = document.getElementById("question").value.trim();
    const answer = document.getElementById("answer");
    const submitBtn = document.getElementById("submitBtn");
    const sourcePages = document.getElementById("sourcePages");
    const errorMessage = document.getElementById("errorMessage");

    // Check for empty question
    if (!question) {
        errorMessage.textContent = "Please enter your question.";
        return;
    }

    // Show loading message
    answer.value = "Please wait... Finding your answer.";
    sourcePages.textContent = "";
    errorMessage.textContent = "";
    submitBtn.disabled = true;

    try {

        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question: question })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong.");
        }

        // Display chatbot answer
        answer.value = data.answer;

        // Display source page numbers
        if (data.source_pages && data.source_pages.length > 0) {
            sourcePages.textContent =
                "Source Pages: " + data.source_pages.join(", ");
        } else {
            sourcePages.textContent = "Source Pages: Not available";
        }

    } catch (error) {

        answer.value = "";
        errorMessage.textContent = "Error: " + error.message;
        console.error("Chatbot error:", error);

    } finally {

        submitBtn.disabled = false;
    }
}