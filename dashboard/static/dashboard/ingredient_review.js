const review = document.querySelector("[data-ingredient-review]");
const mealKey = `recipe-dashboard:ingredients:${review.dataset.ingredientReview}:`;
const shoppingList = document.querySelector("[data-shopping-list]");
const shoppingGroups = shoppingList.querySelectorAll("[data-shopping-group]");
const emptyShoppingList = shoppingList.querySelector("[data-shopping-empty]");
const ingredientsByKey = new Map();

function updateShoppingList() {
    let hasItems = false;
    for (const group of shoppingGroups) {
        let groupHasItems = false;
        for (const item of group.querySelectorAll("[data-shopping-key]")) {
            item.hidden = ingredientsByKey.get(item.dataset.shoppingKey).checked;
            groupHasItems ||= !item.hidden;
        }
        group.hidden = !groupHasItems;
        hasItems ||= groupHasItems;
    }
    emptyShoppingList.hidden = hasItems;
}

for (const checkbox of review.querySelectorAll("[data-ingredient-key]")) {
    ingredientsByKey.set(checkbox.dataset.ingredientKey, checkbox);
    const key = mealKey + checkbox.dataset.ingredientKey;
    try {
        checkbox.checked = sessionStorage.getItem(key) === "checked";
    } catch {
        // The checklist and shopping list still work without browser storage.
    }

    checkbox.addEventListener("change", () => {
        updateShoppingList();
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

updateShoppingList();
shoppingList.hidden = false;
