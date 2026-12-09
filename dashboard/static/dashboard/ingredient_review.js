const review = document.querySelector("[data-ingredient-review]");
const mealKey = `recipe-dashboard:ingredients:${review.dataset.ingredientReview}:`;

for (const checkbox of review.querySelectorAll("[data-ingredient-key]")) {
    const key = mealKey + checkbox.dataset.ingredientKey;
    try {
        checkbox.checked = sessionStorage.getItem(key) === "checked";
    } catch {
        continue;
    }

    checkbox.addEventListener("change", () => {
        try {
            if (checkbox.checked) {
                sessionStorage.setItem(key, "checked");
            } else {
                sessionStorage.removeItem(key);
            }
        } catch {
            // The checkbox remains usable if the browser blocks storage.
        }
    });
}
