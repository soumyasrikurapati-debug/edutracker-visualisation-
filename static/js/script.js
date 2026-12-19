/**
 * EduTracker - CSV System Client-side script
 * Handles table search, filtering, modals, and dynamic interactions.
 */

document.addEventListener("DOMContentLoaded", () => {
  // Auto-hide alert messages after 5 seconds
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.transition = "opacity 0.4s ease";
      alert.style.opacity = "0";
      setTimeout(() => alert.remove(), 400);
    }, 5000);
  });

  // Client-side table search
  const searchInput = document.getElementById("tableSearch");
  const table = document.getElementById("searchableTable");
  if (searchInput && table) {
    searchInput.addEventListener("input", () => {
      const query = searchInput.value.toLowerCase().trim();
      const rows = table.querySelectorAll("tbody tr");
      let visibleCount = 0;
      rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        if (!query || text.includes(query)) {
          row.style.display = "";
          visibleCount++;
        } else {
          row.style.display = "none";
        }
      });
      const counter = document.getElementById("searchCount");
      if (counter) counter.innerText = visibleCount;
    });
  }
});

function openModal(id) {
  const modal = document.getElementById(id);
  if (modal) modal.style.display = "flex";
}

function closeModal(id) {
  const modal = document.getElementById(id);
  if (modal) modal.style.display = "none";
}

window.addEventListener("click", (e) => {
  if (e.target.classList.contains("modal-overlay")) {
    e.target.style.display = "none";
  }
});

function editStudent(data) {
  document.getElementById("editStudentId").value = data.student_id;
  document.getElementById("editName").value = data.name;
  document.getElementById("editRoll").value = data.roll_number;
  document.getElementById("editDept").value = data.department;
  document.getElementById("editEmail").value = data.email || "";
  document.getElementById("editPhone").value = data.phone || "";
  openModal("editStudentModal");
}
