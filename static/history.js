const form = document.querySelector("#calculation-form");
const list = document.querySelector("#calculation-list");
const message = document.querySelector("#message");
const saveButton = document.querySelector("#save-calculation");
const token = sessionStorage.getItem("access_token");

const symbols = { Add: "+", Sub: "−", Multiply: "×", Divide: "÷" };
const formTitle = document.querySelector("#form-title");
const cancelEdit = document.querySelector("#cancel-edit");
const detailsPanel = document.querySelector("#calculation-details");
let editingId = null;

function resetForm() {
    editingId = null;
    form.reset();
    formTitle.textContent = "Add a calculation";
    saveButton.textContent = "Add calculation";
    cancelEdit.hidden = true;
}

cancelEdit.addEventListener("click", () => {
    resetForm();
    message.textContent = "Edit canceled.";
});
async function requestCalculation(path, options = {}) {
    const response = await fetch(path, {
        ...options,
        headers: {
            Authorization: `Bearer ${token}`,
            ...options.headers,
        },
    });

    if (response.status === 401) {
        sessionStorage.removeItem("access_token");
        window.location.replace("/login");
        throw new Error("Please sign in again.");
    }

    if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        const detail = body.detail;
        const validationMessage = Array.isArray(detail) ? detail[0]?.msg : null;
        throw new Error(
            typeof detail === "string"
                ? detail
                : validationMessage || `Request failed (${response.status}).`
        );
    }

    if (response.status === 204) return null;
    return response.json();
}

async function loadHistory() {
    const calculations = await requestCalculation("/calculations");
    list.replaceChildren();

    if (calculations.length === 0) {
        const empty = document.createElement("li");
        empty.textContent = "No saved calculations yet.";
        list.append(empty);
        return;
    }

    for (const calculation of calculations) {
        const row = document.createElement("li");
        row.textContent =
            `${calculation.a} ${symbols[calculation.type]} ` +
            `${calculation.b} = ${calculation.result}`;
const viewButton = document.createElement("button");
viewButton.type = "button";
viewButton.textContent = "View";

viewButton.addEventListener("click", async () => {
    const details = document.querySelector("#calculation-details");
    details.hidden = true;

    try {
        const saved = await requestCalculation(`/calculations/${calculation.id}`);
        document.querySelector("#detail-text").textContent =
            `Calculation #${saved.id}: ${saved.a} ${symbols[saved.type]} ` +
            `${saved.b} = ${saved.result}`;
        details.hidden = false;
        message.textContent = "";
    } catch (error) {
        message.textContent = error.message;
    }
});

const editButton = document.createElement("button");
editButton.type = "button";
editButton.textContent = "Edit";

editButton.addEventListener("click", () => {
    editingId = calculation.id;
    form.elements.a.value = calculation.a;
    form.elements.b.value = calculation.b;
    form.elements.type.value = calculation.type;

    formTitle.textContent = `Edit calculation #${editingId}`;
    saveButton.textContent = "Save changes";
    cancelEdit.hidden = false;
    detailsPanel.hidden = true;
    message.textContent = "";
    form.elements.a.focus();
});

const deleteButton = document.createElement("button");
deleteButton.type = "button";
deleteButton.textContent = "Delete";

deleteButton.addEventListener("click", async () => {
    if (!window.confirm(`Delete calculation #${calculation.id}?`)) {
        return;
    }

    deleteButton.disabled = true;
    try {
        await requestCalculation(`/calculations/${calculation.id}`, {
            method: "DELETE",
        });
    } catch (error) {
        message.textContent = error.message;
        deleteButton.disabled = false;
        return;
    }

    if (editingId === calculation.id) {
        resetForm();
    }

    detailsPanel.hidden = true;
    row.remove();
    message.textContent = `Calculation #${calculation.id} deleted.`;

    try {
        await loadHistory();
    } catch {
        message.textContent += " Refresh to reload your history.";
    }
});

row.append(" ", viewButton, " ", editButton, " ", deleteButton);
list.append(row);
        
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const a = form.elements.a.valueAsNumber;
    const b = form.elements.b.valueAsNumber;
    const type = form.elements.type.value;

    if (type === "Divide" && b === 0) {
        message.textContent = "Cannot divide by zero.";
        return;
    }

    const isEditing = editingId !== null;
    const path = isEditing ? `/calculations/${editingId}` : "/calculations";

    saveButton.disabled = true;
    try {
        await requestCalculation(path, {
            method: isEditing ? "PUT" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ a, b, type }),
        });
    } catch (error) {
        message.textContent = error.message;
        saveButton.disabled = false;
        return;
    }

    resetForm();
    detailsPanel.hidden = true;
    message.textContent = isEditing ? "Calculation updated." : "Calculation saved.";

    try {
        await loadHistory();
    } catch {
        message.textContent += " Refresh to reload your history.";
    } finally {
        saveButton.disabled = false;
    }
});

if (token) {
    loadHistory().catch((error) => {
        message.textContent = error.message;
    });
} else {
    window.location.replace("/login");
}