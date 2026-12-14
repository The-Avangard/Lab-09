const feedbackForm = document.getElementById("feedback-form");
const feedbackResult = document.getElementById("feedback-result");
const message = feedbackForm.elements.message;
const count = document.getElementById("feedback-count");
const submit = feedbackForm.querySelector('button[type="submit"]');
const submitLabel = submit.querySelector("[data-feedback-submit-label]");
const idleLabel = submitLabel.textContent;

function updateFeedbackCount() {
    count.textContent = `${message.value.length} / ${message.maxLength}`;
}

message.addEventListener("input", updateFeedbackCount);
updateFeedbackCount();
count.hidden = false;

feedbackForm.addEventListener("submit", async event => {
    event.preventDefault();
    if (submit.disabled) return;

    submit.disabled = true;
    submitLabel.textContent = "Надсилаємо…";
    feedbackResult.textContent = "";
    delete feedbackResult.dataset.state;

    try {
        const response = await fetch(feedbackForm.action, {
            method: "POST",
            body: new FormData(feedbackForm),
        });
        const result = await response.json().catch(() => ({}));

        if (!response.ok || result.status !== "success") {
            feedbackResult.dataset.state = "error";
            feedbackResult.textContent = result.error || "Не вдалося надіслати повідомлення. Спробуй ще раз.";
            return;
        }

        feedbackForm.reset();
        updateFeedbackCount();
        feedbackResult.dataset.state = "success";
        feedbackResult.textContent = result.message;
    } catch {
        feedbackResult.dataset.state = "error";
        feedbackResult.textContent = "Не вдалося з’єднатися із сайтом. Спробуй ще раз.";
    } finally {
        submit.disabled = false;
        submitLabel.textContent = idleLabel;
    }
});
