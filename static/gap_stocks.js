// Reuse one watchlist form for all companies in the quarterly table.
const dialog = document.querySelector("#watchlist");
const form = dialog.querySelector("form");

for (const button of document.querySelectorAll(".company")) {
  button.addEventListener("click", () => {
    form.reset();
    form.elements.stock_query.value = button.value;
    dialog.querySelector("h2").textContent = button.textContent.trim() + " · " + button.value;
    dialog.showModal();
  });
}

document.querySelector("#cancel").addEventListener("click", () => dialog.close());
