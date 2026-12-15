(() => {
    const form = document.querySelector('[data-rental-form]');
    if (!form) return;

    const pickup = form.elements.pickup_date;
    const returns = form.elements.return_date;
    const earliest = pickup.min;
    const rate = Number(form.dataset.dailyRate);
    const maximumDays = Number(form.dataset.maxDays);
    const estimate = form.querySelector('[data-rental-estimate]');
    const currency = new Intl.NumberFormat('uk-UA', {
        style: 'currency', currency: 'UAH', maximumFractionDigits: 0,
    });
    const plurals = new Intl.PluralRules('uk-UA');
    const dayLabels = {one: 'доба', few: 'доби', many: 'діб', other: 'діб'};
    const millisecondsPerDay = 86_400_000;
    const isoDate = ms => new Date(ms).toISOString().slice(0, 10);

    function updateEstimate() {
        const start = pickup.valueAsNumber;
        const validPickup = pickup.value && pickup.value >= earliest && Number.isFinite(start);
        returns.min = validPickup ? isoDate(start + millisecondsPerDay) : earliest;
        returns.max = validPickup ? isoDate(start + maximumDays * millisecondsPerDay) : '';

        const days = (returns.valueAsNumber - start) / millisecondsPerDay;
        estimate.textContent = validPickup && days >= 1 && days <= maximumDays
            ? currency.format(days * rate) + ' · ' + days + ' ' + dayLabels[plurals.select(days)]
            : 'Оберіть дати';
    }

    pickup.addEventListener('input', updateEstimate);
    returns.addEventListener('input', updateEstimate);
    window.addEventListener('pageshow', updateEstimate);
    updateEstimate();
})();