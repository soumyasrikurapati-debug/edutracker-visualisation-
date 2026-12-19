/**
 * EduTracker DVP - Client-side interactive script
 * Handles table search, multi-column sorting, filtering, KPI calculations, and modals.
 */

document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar toggle
  const toggleBtn = document.getElementById("sidebarToggle");
  const sidebar = document.querySelector(".sidebar");
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // Auto-hide alert after 5 seconds
  const alerts = document.querySelectorAll(".alert");
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.transition = "opacity 0.4s ease";
      alert.style.opacity = "0";
      setTimeout(() => alert.remove(), 400);
    }, 6000);
  });

  initStudentTable();
});

/**
 * Initializes table search, sorting, filtering, and live count/average calculation.
 */
function initStudentTable() {
  const table = document.getElementById("studentsTable");
  if (!table) return;

  const searchInput = document.getElementById("tableSearch");
  const deptFilter = document.getElementById("deptFilter");
  const subjectFilter = document.getElementById("subjectFilter");
  const statusFilter = document.getElementById("statusFilter");
  const totalCountEl = document.getElementById("filteredCount");
  const avgMarksEl = document.getElementById("filteredAvgMarks");

  const tbody = table.querySelector("tbody");
  if (!tbody) return;

  const rows = Array.from(tbody.querySelectorAll("tr"));

  function filterTable() {
    const term = (searchInput ? searchInput.value : "").toLowerCase().trim();
    const dept = deptFilter ? deptFilter.value : "All";
    const subject = subjectFilter ? subjectFilter.value : "All";
    const status = statusFilter ? statusFilter.value : "All";

    let visibleCount = 0;
    let marksSum = 0;

    rows.forEach(row => {
      const text = row.innerText.toLowerCase();
      const rowDept = row.dataset.dept || "";
      const rowSubject = row.dataset.subject || "";
      const rowStatus = row.dataset.status || "";
      const rowMarks = parseFloat(row.dataset.marks || "0");

      const matchSearch = !term || text.includes(term);
      const matchDept = dept === "All" || rowDept.toUpperCase() === dept.toUpperCase();
      const matchSubject = subject === "All" || rowSubject.toLowerCase() === subject.toLowerCase();
      const matchStatus = status === "All" || rowStatus.toLowerCase() === status.toLowerCase();

      if (matchSearch && matchDept && matchSubject && matchStatus) {
        row.style.display = "";
        visibleCount++;
        marksSum += rowMarks;
      } else {
        row.style.display = "none";
      }
    });

    if (totalCountEl) totalCountEl.textContent = visibleCount;
    if (avgMarksEl) {
      avgMarksEl.textContent = visibleCount > 0 ? (marksSum / visibleCount).toFixed(2) : "0.00";
    }
  }

  if (searchInput) searchInput.addEventListener("input", filterTable);
  if (deptFilter) deptFilter.addEventListener("change", filterTable);
  if (subjectFilter) subjectFilter.addEventListener("change", filterTable);
  if (statusFilter) statusFilter.addEventListener("change", filterTable);

  // Sorting
  const headers = table.querySelectorAll("th.sortable");
  let currentSort = { col: null, asc: true };

  headers.forEach((th, colIdx) => {
    th.addEventListener("click", () => {
      const isAsc = currentSort.col === colIdx ? !currentSort.asc : true;
      currentSort = { col: colIdx, asc: isAsc };

      headers.forEach(h => {
        h.classList.remove("sorted-asc", "sorted-desc");
        const icon = h.querySelector(".sort-icon");
        if (icon) icon.textContent = "↕";
      });

      th.classList.add(isAsc ? "sorted-asc" : "sorted-desc");
      const icon = th.querySelector(".sort-icon");
      if (icon) icon.textContent = isAsc ? "▲" : "▼";

      const sortedRows = rows.slice().sort((a, b) => {
        const cellA = a.children[colIdx]?.innerText.trim() || "";
        const cellB = b.children[colIdx]?.innerText.trim() || "";

        // Check if numeric
        const numA = parseFloat(cellA.replace(/[^0-9.-]/g, ""));
        const numB = parseFloat(cellB.replace(/[^0-9.-]/g, ""));

        if (!isNaN(numA) && !isNaN(numB)) {
          return isAsc ? numA - numB : numB - numA;
        }
        return isAsc ? cellA.localeCompare(cellB) : cellB.localeCompare(cellA);
      });

      sortedRows.forEach(r => tbody.appendChild(r));
    });
  });

  // Run initial count
  filterTable();
}

/**
 * Modal open/close helpers
 */
function openModal(id) {
  const modal = document.getElementById(id);
  if (modal) modal.style.display = "flex";
}

function closeModal(id) {
  const modal = document.getElementById(id);
  if (modal) modal.style.display = "none";
}

// Close modal when clicking outside
window.addEventListener("click", (e) => {
  if (e.target.classList.contains("modal-overlay")) {
    e.target.style.display = "none";
  }
});

/**
 * Copy text to clipboard helper
 */
function copyToClipboard(elementId) {
  const el = document.getElementById(elementId);
  if (!el) return;
  const text = el.innerText || el.textContent;
  navigator.clipboard.writeText(text).then(() => {
    const btn = document.getElementById("copyBtn");
    if (btn) {
      const orig = btn.innerHTML;
      btn.innerHTML = "✓ Copied!";
      setTimeout(() => btn.innerHTML = orig, 2000);
    }
  }).catch(() => {
    alert("Could not copy to clipboard");
  });
}

/**
 * Edit student helper
 */
function editStudent(studentData) {
  document.getElementById("editStudentId").value = studentData.id;
  document.getElementById("editRoll").value = studentData.roll;
  document.getElementById("editName").value = studentData.name;
  document.getElementById("editDept").value = studentData.dept;
  document.getElementById("editSem").value = studentData.sem;
  document.getElementById("editEmail").value = studentData.email || "";
  document.getElementById("editSubject").value = studentData.subject || "Python Programming";
  document.getElementById("editMarks").value = studentData.marks || 75;
  document.getElementById("editAttendance").value = studentData.attendance || 80;
  document.getElementById("editStatus").value = studentData.assignment_status || "In Progress";
  
  openModal("editStudentModal");
}
