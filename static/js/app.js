const editPanel = document.getElementById("edit-panel");
const editForm = document.getElementById("edit-form");

document.querySelectorAll(".edit-button").forEach(button => {
    button.addEventListener("click", () => {
        const id = button.dataset.id;

        editForm.action = `/transactions/${id}/edit`;
        document.getElementById("edit-title").value = button.dataset.title;
        document.getElementById("edit-amount").value = button.dataset.amount;
        document.getElementById("edit-category").value = button.dataset.category;
        document.getElementById("edit-date").value = button.dataset.date;

        editForm.querySelector(
            `input[name="type"][value="${button.dataset.type}"]`
        ).checked = true;

        editPanel.classList.remove("hidden");
        editPanel.scrollIntoView({ behavior: "smooth" });
    });
});

document.getElementById("cancel-edit").addEventListener("click", () => {
    editPanel.classList.add("hidden");
    editForm.reset();
});
