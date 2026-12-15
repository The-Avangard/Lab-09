(() => {
    const dialog = document.getElementById('quick-cart-dialog');
    if (!dialog?.showModal || !window.fetch) return;

    const content = dialog.querySelector('[data-cart-preview-content]');
    const notice = dialog.querySelector('[data-cart-preview-status]');
    const pageError = document.querySelector('[data-cart-preview-error]');
    const closeButton = dialog.querySelector('.quick-cart-close');
    let pending = false;
    let opener = null;
    let updateRecommendationControls = null;

    function updateCartCount(count) {
        const cartLink = document.querySelector('[data-cart-nav]');
        const badge = cartLink.querySelector('[data-cart-count]');
        badge.textContent = count;
        badge.hidden = count === 0;
        cartLink.setAttribute('aria-label', count ? 'Кошик, товарів: ' + count : 'Кошик');
        document.querySelector('[data-cart-mobile-count]').textContent = count ? ' · ' + count : '';
    }

    function enableRecommendations() {
        const strip = content.querySelector('[data-recommendation-strip]');
        updateRecommendationControls = null;
        if (!strip) return;

        const controls = content.querySelector('[data-recommendation-buttons]');
        const [previous, next] = controls.querySelectorAll('button');
        updateRecommendationControls = () => {
            const maxScroll = strip.scrollWidth - strip.clientWidth;
            controls.hidden = maxScroll <= 2;
            previous.disabled = strip.scrollLeft <= 2;
            next.disabled = strip.scrollLeft >= maxScroll - 2;
        };
        strip.addEventListener('scroll', updateRecommendationControls, { passive: true });
        for (const button of [previous, next]) {
            button.addEventListener('click', () => {
                const direction = Number(button.dataset.scrollRecommendations);
                strip.scrollBy({
                    left: direction * strip.clientWidth,
                    behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
                });
            });
        }
        updateRecommendationControls();
    }

    document.addEventListener('submit', async event => {
        const form = event.target;
        if (!form.matches('form[data-cart-preview-form]')) return;
        event.preventDefault();
        if (pending) return;

        const button = event.submitter || form.querySelector('button[type="submit"]');
        const fromDialog = dialog.contains(form);
        if (!fromDialog) opener = button;
        const formData = new FormData(form);
        pending = true;
        button.disabled = true;
        pageError.hidden = true;
        try {
            const response = await fetch(form.action, {
                method: 'POST',
                headers: { 'X-Cart-Preview': '1', Accept: 'application/json' },
                body: formData,
            });
            if (!response.headers.get('content-type')?.includes('application/json')) {
                throw new Error('Unexpected cart response');
            }
            const data = await response.json();
            if (typeof data.html !== 'string' || !Number.isInteger(data.cart_count)) {
                throw new Error('Missing cart details');
            }

            updateCartCount(data.cart_count);
            if (fromDialog && !dialog.open) return;

            content.innerHTML = data.html;
            notice.textContent = data.message || '';
            notice.hidden = !data.message;
            notice.classList.toggle('quick-cart-status-error', !response.ok);
            if (!dialog.open) dialog.showModal();
            closeButton.focus({ preventScroll: true });
            dialog.scrollTop = 0;
            enableRecommendations();
        } catch {
            const error = dialog.open ? notice : pageError;
            error.textContent = 'Не вдалося оновити вікно. Перевірте товари в кошику.';
            error.hidden = false;
            error.classList.add('quick-cart-status-error');
        } finally {
            button.disabled = false;
            pending = false;
        }
    });

    dialog.addEventListener('click', event => {
        if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener('close', () => {
        opener?.focus({ preventScroll: true });
        opener = null;
    });
    window.addEventListener('resize', () => {
        if (dialog.open) updateRecommendationControls?.();
    });
})();