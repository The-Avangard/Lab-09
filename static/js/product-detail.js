const product = document.querySelector('.product-detail');
const productCents = Math.round(Number(product.dataset.productPrice) * 100);
const currency = new Intl.NumberFormat('uk-UA', {
    style: 'currency',
    currency: 'UAH',
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
});
const formatCents = cents => currency.format(cents / 100);

const mainPhoto = product.querySelector('[data-gallery-main]');
if (mainPhoto) {
    const photoError = product.querySelector('[data-gallery-error]');
    const setPhotoError = failed => {
        mainPhoto.classList.toggle('is-unavailable', failed);
        photoError.hidden = !failed;
    };
    mainPhoto.addEventListener('load', () => setPhotoError(false));
    mainPhoto.addEventListener('error', () => setPhotoError(true));
    if (mainPhoto.complete && !mainPhoto.naturalWidth) setPhotoError(true);

    const gallery = product.querySelector('[data-gallery]');
    if (gallery) {
        const strip = gallery.querySelector('[data-gallery-thumbnails]');
        const thumbnails = [...strip.querySelectorAll('[data-gallery-photo]')];
        const status = gallery.querySelector('[data-gallery-status]');
        let selected = 0;

        function selectPhoto(index) {
            thumbnails[selected].setAttribute('aria-pressed', 'false');
            selected = (index + thumbnails.length) % thumbnails.length;
            const thumbnail = thumbnails[selected];
            thumbnail.setAttribute('aria-pressed', 'true');
            setPhotoError(false);
            mainPhoto.src = thumbnail.dataset.galleryPhoto;
            status.textContent = thumbnail.getAttribute('aria-label');

            const visible = strip.getBoundingClientRect();
            const item = thumbnail.getBoundingClientRect();
            if (item.left < visible.left) strip.scrollLeft += item.left - visible.left;
            if (item.right > visible.right) strip.scrollLeft += item.right - visible.right;
        }

        thumbnails.forEach((thumbnail, index) => {
            const image = thumbnail.querySelector('img');
            image.addEventListener('error', () => { image.hidden = true; });
            if (image.complete && !image.naturalWidth) image.hidden = true;
            thumbnail.addEventListener('click', () => {
                if (index !== selected) selectPhoto(index);
            });
        });
        for (const arrow of gallery.querySelectorAll('[data-gallery-step]')) {
            arrow.addEventListener('click', () => selectPhoto(selected + Number(arrow.dataset.galleryStep)));
        }
        strip.addEventListener('keydown', event => {
            if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
            event.preventDefault();
            selectPhoto(selected + (event.key === 'ArrowLeft' ? -1 : 1));
            thumbnails[selected].focus({ preventScroll: true });
        });
        gallery.hidden = false;
    }
}

const protection = product.querySelector('[data-protection]');
if (protection) {
    const options = protection.querySelectorAll('[data-protection-option]');
    const total = protection.querySelector('[data-protection-total]');

    function updateProtectionTotal() {
        let cents = productCents;
        for (const option of options) {
            const toggle = option.querySelector('[data-protection-toggle]');
            const expanded = option.querySelector('[data-protection-expanded]');
            const price = option.querySelector('[data-protection-price]');
            const selected = expanded.querySelector('input:checked');
            const basePrice = Number(expanded.querySelector('input').value);

            expanded.hidden = !toggle.checked;
            price.textContent = toggle.checked
                ? '+' + formatCents(Number(selected.value))
                : 'від ' + formatCents(basePrice);
            if (toggle.checked) cents += Number(selected.value);
        }
        total.value = formatCents(cents);
    }

    protection.addEventListener('change', updateProtectionTotal);
    window.addEventListener('pageshow', updateProtectionTotal);
    updateProtectionTotal();
    protection.hidden = false;
}

const protectionDialog = product.querySelector('#product-protection-dialog');
const protectionTitle = protectionDialog.querySelector('[data-protection-dialog-title]');
const protectionBody = protectionDialog.querySelector('[data-protection-dialog-body]');

for (const trigger of product.querySelectorAll('[data-protection-info]')) {
    const details = document.getElementById('protection-details-' + trigger.dataset.protectionInfo);
    trigger.addEventListener('click', () => {
        protectionTitle.textContent = details.dataset.title;
        protectionBody.replaceChildren(details.content.cloneNode(true));
        protectionDialog.dataset.plan = trigger.dataset.protectionInfo;
        protectionDialog.showModal();
        protectionDialog.scrollTop = 0;
    });
}

const installmentsDialog = product.querySelector('#product-installments-dialog');
if (installmentsDialog) {
    const monthly = installmentsDialog.querySelector('[data-installments-monthly]');
    const schedule = installmentsDialog.querySelector('[data-installments-schedule]');
    const preview = product.querySelector('[data-installments-preview]');
    const options = installmentsDialog.querySelectorAll('[name="installments_count"]');
    const maxPayments = Number(options[options.length - 1].value);

    function updateInstallments() {
        const count = Number(installmentsDialog.querySelector('[name="installments_count"]:checked').value);
        const payment = Math.floor(productCents / count);
        const remainder = productCents % count;
        monthly.textContent = formatCents(payment);
        schedule.textContent = remainder
            ? 'Останній платіж з урахуванням округлення — ' + formatCents(payment + remainder) + '.'
            : 'Усі платежі однакові.';
    }

    preview.textContent = 'від ' + formatCents(Math.floor(productCents / maxPayments)) + ' / міс.';
    installmentsDialog.addEventListener('change', updateInstallments);

    for (const trigger of product.querySelectorAll('[data-installments-open]')) {
        trigger.addEventListener('click', () => {
            updateInstallments();
            installmentsDialog.showModal();
        });
    }
}

const deliveryDialog = product.querySelector('#product-delivery-dialog');
const deliveryTitle = deliveryDialog.querySelector('[data-delivery-dialog-title]');
const deliveryBody = deliveryDialog.querySelector('[data-delivery-dialog-body]');
const deliveryCity = product.querySelector('[data-delivery-city]');
const deliveryPickup = product.querySelector('[data-delivery-pickup]');
const deliveryOther = product.querySelector('[data-delivery-other]');

function updateDeliveryCity() {
    const isLutsk = deliveryCity.value === 'lutsk';
    deliveryPickup.hidden = !isLutsk;
    deliveryOther.hidden = isLutsk;
}

deliveryCity.addEventListener('change', updateDeliveryCity);
window.addEventListener('pageshow', updateDeliveryCity);
updateDeliveryCity();

for (const trigger of product.querySelectorAll('[data-delivery-open]')) {
    const details = document.getElementById('delivery-' + trigger.dataset.deliveryOpen);
    trigger.addEventListener('click', () => {
        deliveryTitle.textContent = details.dataset.title;
        deliveryBody.replaceChildren(details.content.cloneNode(true));
        deliveryDialog.showModal();
        deliveryDialog.scrollTop = 0;
    });
}
