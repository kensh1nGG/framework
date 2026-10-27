"use strict";
const field = document.querySelector("#quick-filter");
field?.addEventListener("input", () => {
  const query = field.value.trim().toLocaleLowerCase("ru");
  let count = 0;
  document.querySelectorAll("[data-route-card]").forEach(card => {
    card.hidden = !card.textContent.toLocaleLowerCase("ru").includes(query);
    if (!card.hidden) count++;
  });
  const empty = document.querySelector("#quick-empty");
  if (empty) empty.hidden = count > 0;
});
