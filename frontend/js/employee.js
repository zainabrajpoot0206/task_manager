// js/employee.js

const tasksContainer = document.getElementById("tasksContainer");

document.addEventListener("DOMContentLoaded", () => {
  const role = localStorage.getItem("role");
  if (role !== "employee") {
    alert("Access denied!");
    window.location.href = "index.html";
    return;
  }
  loadTasks();
});

const logoutBtn = document.getElementById("logoutBtn");
if (logoutBtn) logoutBtn.addEventListener("click", logout);

async function loadTasks() {
  if (!tasksContainer) return;
  tasksContainer.innerHTML = "<p>Loading...</p>";

  try {
    const res = await fetch(`${BASE_URL}/tasks/`, {
      headers: { ...authHeader() },
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to load tasks");

    if (data.length === 0) tasksContainer.innerHTML = "<p>No tasks assigned.</p>";
    else
      tasksContainer.innerHTML = data
        .map(
          (task) => `
      <div class="task-card">
        <h4>${task.title}</h4>
        <p>${task.description}</p>
        <p><b>Status:</b> ${task.status}</p>
        <select class="status-select" data-id="${task.id}" data-status="${task.status}">
          <option value="Pending" ${task.status === "Pending" ? "selected" : ""}>Pending</option>
          <option value="In Progress" ${task.status === "In Progress" ? "selected" : ""}>In Progress</option>
          <option value="Completed" ${task.status === "Completed" ? "selected" : ""}>Completed</option>
        </select>
      </div>
    `
        )
        .join("");
  } catch (err) {
    tasksContainer.innerHTML = `<p>${err.message}</p>`;
  }
}

async function updateTask(id, status) {
  const res = await fetch(`${BASE_URL}/tasks/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", ...authHeader() },
    body: JSON.stringify({ status }),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || "Failed to update task");
  }
}

if (tasksContainer) {
  tasksContainer.addEventListener("change", async (event) => {
    if (!(event.target instanceof HTMLSelectElement)) return;
    const select = event.target;
    if (!select.classList.contains("status-select")) return;

    const taskId = select.getAttribute("data-id");
    const previousStatus = select.getAttribute("data-status") || "Pending";
    if (!taskId) return;

    try {
      await updateTask(taskId, select.value);
      select.setAttribute("data-status", select.value);
    } catch (err) {
      alert(err.message);
      select.value = previousStatus;
    }
  });
}
