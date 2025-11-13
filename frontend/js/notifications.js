// js/notifications.js

document.addEventListener("DOMContentLoaded", loadNotifications);

const logoutBtn = document.getElementById("logoutBtn");
if (logoutBtn) logoutBtn.addEventListener("click", logout);

async function loadNotifications() {
  const container = document.getElementById("notificationsContainer");
  container.innerHTML = "<p>Loading...</p>";

  try {
    const res = await fetch(`${BASE_URL}/notifications/`, {
      headers: { ...authHeader() },
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to load notifications");

    if (data.length === 0) container.innerHTML = "<p>No notifications.</p>";
    else
      container.innerHTML = data
        .map(
          (notif) => `
      <div class="notif-card">
        <p>${notif.message}</p>
        <small>${new Date(notif.created_at).toLocaleString()}</small>
      </div>
    `
        )
        .join("");
  } catch (err) {
    container.innerHTML = `<p>${err.message}</p>`;
  }
}
