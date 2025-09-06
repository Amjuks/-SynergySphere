document.addEventListener("DOMContentLoaded", function () {
  const taskColumns = document.querySelectorAll(".task-column");

  taskColumns.forEach(column => {
    column.addEventListener("dragstart", e => {
      if (e.target.classList.contains("task-card")) {
        e.dataTransfer.setData("text/plain", e.target.dataset.taskId);
        e.dataTransfer.effectAllowed = "move";
      }
    });

    column.addEventListener("dragover", e => {
      e.preventDefault();
      e.dataTransfer.dropEffect = "move";
    });

    column.addEventListener("drop", e => {
      e.preventDefault();
      const taskId = e.dataTransfer.getData("text/plain");
      const task = document.querySelector(`[data-task-id='${taskId}']`);
      if (!task) return;

      // Remove placeholder if it exists
      const placeholder = column.querySelector(".empty-placeholder");
      if (placeholder) placeholder.remove();

      // Append task
      column.appendChild(task);

      // Update backend
      const status = column.dataset.status;
      fetch(`/tasks/${taskId}/update_status/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: JSON.stringify({ status: status }),
      });

      updateEmptyPlaceholders();
    });
  });

  function updateEmptyPlaceholders() {
    taskColumns.forEach(column => {
      const tasks = column.querySelectorAll(".task-card");
      const placeholder = column.querySelector(".empty-placeholder");

      if (tasks.length === 0) {
        if (!placeholder) {
          const newPlaceholder = document.createElement("div");
          newPlaceholder.className = "list-group-item text-muted empty-placeholder";
          newPlaceholder.textContent = "No tasks";
          column.appendChild(newPlaceholder);
        }
      } else {
        if (placeholder) placeholder.remove();
      }
    });
  }

  updateEmptyPlaceholders();

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";");
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.startsWith(name + "=")) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
});
