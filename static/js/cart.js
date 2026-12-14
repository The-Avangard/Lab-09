const checkoutForm = document.querySelector('[data-checkout]');

if (checkoutForm) {
    const currency = new Intl.NumberFormat('uk-UA', {
        style: 'currency', currency: 'UAH', minimumFractionDigits: 0, maximumFractionDigits: 2,
    });
    const money = cents => currency.format(cents / 100);
    const items = checkoutForm.querySelectorAll('[data-checkout-item]');
    const subtotal = checkoutForm.querySelector('[data-cart-subtotal]');
    const protectionRow = checkoutForm.querySelector('[data-cart-protection-row]');
    const protectionTotal = checkoutForm.querySelector('[data-cart-protection]');
    const total = checkoutForm.querySelector('[data-cart-total]');
    const payment = checkoutForm.querySelector('[data-payment-method]');
    const receiptOption = payment.options[0];
    const installments = checkoutForm.querySelector('[data-installments-fields]');
    const installmentCount = installments.querySelector('[data-installments-count]');
    const installmentPreview = installments.querySelector('[data-installments-preview]');
    const lastPayment = installments.querySelector('[data-installments-last]');
    const submit = checkoutForm.querySelector('[data-checkout-submit]');

    function updatePayment(totalCents) {
        const isInstallment = payment.value === 'installments';
        installments.hidden = !isInstallment;
        installmentCount.disabled = !isInstallment;
        submit.textContent = isInstallment ? 'Подати заявку' : 'Оформити замовлення';
        if (!isInstallment) return;

        const count = Number(installmentCount.value);
        const regular = Math.floor(totalCents / count);
        const remainder = totalCents % count;
        installmentPreview.textContent = 'Орієнтовний платіж — ' + money(regular);
        lastPayment.textContent = remainder ? 'Останній платіж — ' + money(regular + remainder) : '';
    }

    function updateTotals() {
        let goods = 0;
        let protection = 0;
        for (const item of items) {
            const quantityInput = item.querySelector('[data-quantity]');
            const quantity = Math.min(Number(quantityInput.max), Math.max(1, quantityInput.valueAsNumber || 1));
            const itemTotal = Number(item.dataset.price) * quantity;
            goods += itemTotal;
            item.querySelector('[data-line-total]').textContent = money(itemTotal);
            for (const choice of item.querySelectorAll('[data-protection-choice]')) {
                protection += Number(choice.selectedOptions[0].dataset.price) * quantity;
            }
        }
        subtotal.textContent = money(goods);
        protectionRow.hidden = protection === 0;
        protectionTotal.textContent = money(protection);
        total.textContent = money(goods + protection);
        updatePayment(goods + protection);
    }

    const method = checkoutForm.querySelector('[data-delivery-method]');
    const deliveryFields = checkoutForm.querySelector('[data-delivery-fields]');
    const pickupAddress = checkoutForm.querySelector('[data-pickup-address]');
    function updateDelivery() {
        const pickup = method.value === 'pickup';
        deliveryFields.hidden = pickup;
        for (const field of deliveryFields.querySelectorAll('input, textarea')) {
            field.required = !pickup;
            field.disabled = pickup;
        }
        pickupAddress.hidden = !pickup;
        receiptOption.textContent = pickup ? receiptOption.dataset.pickupLabel : receiptOption.dataset.receiptLabel;
    }

    checkoutForm.addEventListener('input', event => {
        if (event.target.matches('[data-quantity], [data-protection-choice]')) updateTotals();
    });
    method.addEventListener('change', updateDelivery);
    payment.addEventListener('change', updateTotals);
    installmentCount.addEventListener('change', updateTotals);
    window.addEventListener('pageshow', () => {
        updateDelivery();
        updateTotals();
    });
    updateDelivery();
    updateTotals();
}
