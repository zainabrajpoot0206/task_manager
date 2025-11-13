// js/admin.js

const tasksContainer = document.getElementById("tasksContainer");

document.addEventListener("DOMContentLoaded", () => {
  const role = localStorage.getItem("role");
  if (role !== "admin") {
    alert("Access denied!");
    window.location.href = "index.html";
    return;
  }
  loadTasks();
});

// Logout button
const logoutBtn = document.getElementById("logoutBtn");
if (logoutBtn) logoutBtn.addEventListener("click", logout);

// Create Task
const taskForm = document.getElementById("taskForm");
if (taskForm) {
  taskForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const title = document.getElementById("title").value.trim();
    const description = document.getElementById("description").value.trim();
    const assignedEmail = document.getElementById("assigned_to").value.trim();
    const priority = document.getElementById("priority").value;
    const dueDate = document.getElementById("due_date").value;

    try {
      const assignedUserId = await getUserIdByEmail(assignedEmail);
      const res = await fetch(`${BASE_URL}/tasks/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeader(),
        },
        body: JSON.stringify({
          title,
          description,
          assigned_to: assignedUserId,
          priority,
          due_date: dueDate || null,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Failed to create task");

      document.getElementById("taskMessage").textContent = "Task assigned!";
      taskForm.reset();
      loadTasks();
    } catch (err) {
      document.getElementById("taskMessage").textContent = err.message;
    }
  });
}

// Load all tasks
async function loadTasks() {
  if (!tasksContainer) return;
  tasksContainer.innerHTML = "<p>Loading...</p>";

  try {
    const res = await fetch(`${BASE_URL}/tasks/`, {
      headers: { ...authHeader() },
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to load tasks");

    if (data.length === 0) tasksContainer.innerHTML = "<p>No tasks yet.</p>";
    else
      tasksContainer.innerHTML = data
        .map(
          (task) => `
      <div class="task-card">
        <h4>${task.title}</h4>
        <p>${task.description}</p>
        <p><b>Assigned to:</b> ${task.assigned_to}</p>
        <p><b>Status:</b> ${task.status}</p>
        <button class="delete-task-btn" data-id="${task.id}">Delete</button>
      </div>
    `
        )
        .join("");
  } catch (err) {
    tasksContainer.innerHTML = `<p>${err.message}</p>`;
  }
}

// Delete task
async function deleteTask(id) {
  if (!confirm("Are you sure to delete this task?")) return;
  try {
    const res = await fetch(`${BASE_URL}/tasks/${id}`, {
      method: "DELETE",
      headers: { ...authHeader() },
    });
    if (!res.ok) throw new Error("Failed to delete task");
    loadTasks();
  } catch (err) {
    alert(err.message);
  }
}

if (tasksContainer) {
  tasksContainer.addEventListener("click", (event) => {
    const rawTarget = event.target;
    const elementTarget = rawTarget instanceof Element ? rawTarget : rawTarget?.parentElement;
    if (!elementTarget) return;

    const button = elementTarget.closest(".delete-task-btn");
    if (!button) return;

    const taskId = button.getAttribute("data-id");
    if (taskId) deleteTask(taskId);
  });
}

async function getUserIdByEmail(email) {
  const res = await fetch(`${BASE_URL}/auth/users/email?value=${encodeURIComponent(email)}`, {
    headers: { ...authHeader() },
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || "Unable to find user by email");
  }
  const data = await res.json();
  return data.id;
}
