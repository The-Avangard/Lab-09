const catalogFilters = document.querySelector("[data-catalog-filters]");

if (catalogFilters) {
    const mobile = window.matchMedia("(max-width: 900px)");
    const updateLayout = () => { catalogFilters.open = !mobile.matches; };
    updateLayout();
    mobile.addEventListener("change", updateLayout);

    const search = catalogFilters.querySelector("[data-category-search]");
    const groups = catalogFilters.querySelectorAll("[data-category-group]");
    const emptyMessage = catalogFilters.querySelector("[data-category-empty]");

    function filterCategoryOptions() {
        const term = search.value.trim().toLocaleLowerCase("uk");
        let anyMatches = false;
        for (const group of groups) {
            const groupMatches = group.querySelector("legend").textContent.toLocaleLowerCase("uk").includes(term);
            let anyInGroup = false;
            for (const option of group.querySelectorAll("[data-category-option]")) {
                option.hidden = !groupMatches && !option.dataset.categoryOption.toLocaleLowerCase("uk").includes(term);
                anyInGroup ||= !option.hidden;
            }
            group.hidden = !anyInGroup;
            anyMatches ||= anyInGroup;
        }
        emptyMessage.hidden = anyMatches;
    }

    search.hidden = false;
    search.addEventListener("input", filterCategoryOptions);
    filterCategoryOptions();

    const range = catalogFilters.querySelector("[data-price-range]");
    if (range) {
        const lower = range.querySelector("[data-range-min]");
        const upper = range.querySelector("[data-range-max]");
        const minField = catalogFilters.querySelector("#catalog-min-price");
        const maxField = catalogFilters.querySelector("#catalog-max-price");
        const floor = Number(lower.min);
        const ceiling = Number(upper.max);

        function updateTrack() {
            const percent = (value) => (value - floor) / (ceiling - floor) * 100;
            range.style.setProperty("--range-start", percent(lower.valueAsNumber) + "%");
            range.style.setProperty("--range-end", percent(upper.valueAsNumber) + "%");
            range.classList.toggle("raise-start", lower.value === upper.value && percent(lower.valueAsNumber) >= 50);
        }

        function syncThumbs() {
            const min = Number.isFinite(minField.valueAsNumber) ? minField.valueAsNumber : floor;
            const max = Number.isFinite(maxField.valueAsNumber) ? maxField.valueAsNumber : ceiling;
            lower.value = Math.min(min, max);
            upper.value = Math.max(min, max);
            updateTrack();
        }

        lower.addEventListener("input", () => {
            lower.value = Math.min(lower.valueAsNumber, upper.valueAsNumber);
            minField.value = lower.value;
            updateTrack();
        });
        upper.addEventListener("input", () => {
            upper.value = Math.max(upper.valueAsNumber, lower.valueAsNumber);
            maxField.value = upper.value;
            updateTrack();
        });
        minField.addEventListener("input", syncThumbs);
        maxField.addEventListener("input", syncThumbs);
        syncThumbs();
        range.hidden = false;
    }
}