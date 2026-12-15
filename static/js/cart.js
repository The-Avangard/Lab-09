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

    const code = checkoutForm.elements.promo_code;
    const apply = checkoutForm.querySelector('[data-quote]');
    const note = checkoutForm.querySelector('[data-quote-message]');
    const row = checkoutForm.querySelector('[data-discount-row]');
    let discount = 0;
    let revision = 0;
    let timer;
    apply.hidden = false;

    function resetQuote(message = '') {
        revision++;
        clearTimeout(timer);
        discount = 0;
        note.textContent = message;
        note.removeAttribute('data-error');
        apply.disabled = false;
        apply.textContent = 'Застосувати';
        updateTotals();
    }

    async function quote() {
        resetQuote('Перевіряємо код…');
        const version = revision;
        const data = new FormData();
        data.set('csrf_token', checkoutForm.elements.csrf_token.value);
        data.set('promo_code', code.value);
        for (const input of checkoutForm.querySelectorAll('[data-quantity]')) {
            data.set(input.name, input.value);
        }
        apply.disabled = true;
        try {
            const response = await fetch(apply.dataset.quote, {method: 'POST', body: data});
            const result = await response.json();
            if (version !== revision) return;
            if (!response.ok) throw new Error(result.error);
            if (result.subtotal !== updateTotals()) {
                throw new Error('Ціни змінилися. Оновіть кошик.');
            }
            discount = result.discount;
            note.textContent = 'Знижка ' + money(discount) + ' на товари';
            apply.textContent = 'Прибрати';
            updateTotals();
        } catch (error) {
            if (version !== revision) return;
            note.textContent = error.message?.match(/[А-Яа-яІіЇїЄє]/) ? error.message : 'Оновіть сторінку та перевірте код ще раз.';
            note.setAttribute('data-error', '');
        } finally {
            if (version === revision) apply.disabled = false;
        }
    }

    apply.addEventListener('click', () => {
        if (discount) {
            code.value = '';
            resetQuote();
        } else quote();
    });
    code.addEventListener('input', () => resetQuote());
    code.addEventListener('keydown', event => {
        if (event.key === 'Enter') {
            event.preventDefault();
            quote();
        }
    });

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
        row.hidden = !discount;
        row.querySelector('[data-discount]').textContent = '−' + money(discount);
        total.textContent = money(goods + protection - discount);
        updatePayment(goods + protection - discount);
        return goods;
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
        if (event.target.matches('[data-quantity]') && code.value.trim()) {
            resetQuote('Оновлюємо суму…');
            timer = setTimeout(quote, 300);
        } else if (event.target.matches('[data-quantity], [data-protection-choice]')) updateTotals();
    });
    method.addEventListener('change', updateDelivery);
    payment.addEventListener('change', updateTotals);
    installmentCount.addEventListener('change', updateTotals);
    window.addEventListener('pageshow', () => {
        updateDelivery();
        if (code.value.trim()) quote();
        else resetQuote();
    });
    updateDelivery();
    updateTotals();
}
