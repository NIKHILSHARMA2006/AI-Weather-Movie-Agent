const form = document.getElementById("searchForm");
const input = document.getElementById("query");
const button = document.getElementById("searchButton");

document.querySelectorAll("[data-query]").forEach((chip) => {
  chip.addEventListener("click", () => {
    input.value = chip.dataset.query;
    input.focus();
  });
});

if (form) {
  form.addEventListener("submit", () => {
    button.disabled = true;
    button.querySelector("span:first-child").textContent = "Working...";
  });
}
