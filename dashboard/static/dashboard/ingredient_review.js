const review = document.querySelector("[data-ingredient-review]");
const mealKey = `recipe-dashboard:ingredients:${review.dataset.ingredientReview}:`;
const shoppingList = document.querySelector("[data-shopping-list]");
const shoppingGroups = shoppingList.querySelectorAll("[data-shopping-group]");
const emptyShoppingList = shoppingList.querySelector("[data-shopping-empty]");
const copyButton = shoppingList.querySelector("[data-shopping-copy]");
const copyStatus = shoppingList.querySelector("[data-shopping-copy-status]");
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
    copyButton.disabled = !hasItems;
    copyStatus.textContent = "";
}

copyButton.addEventListener("click", async () => {
    const recipeLists = [];
    for (const group of shoppingGroups) {
        if (group.hidden) {
            continue;
        }
        const heading = group.querySelector("h3").textContent.trim();
        const items = group.querySelectorAll("[data-shopping-key]:not([hidden])");
        const lines = Array.from(items, item => "- " + item.textContent.trim());
        recipeLists.push([heading, ...lines].join("\n"));
    }

    try {
        await navigator.clipboard.writeText(recipeLists.join("\n\n"));
        copyStatus.textContent = "Shopping list copied.";
    } catch {
        copyStatus.textContent = "Couldn’t copy the list. You can select and copy the text above.";
    }
});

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
