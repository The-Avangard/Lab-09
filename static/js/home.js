const storyScenes = [...document.querySelectorAll("[data-story-scene]")];
const storyMotion = window.matchMedia("(prefers-reduced-motion: no-preference)");
const storyImages = storyScenes
    .map(scene => ({ scene, image: scene.querySelector(".home-story-media img") }))
    .filter(({ image }) => image);

let storyFrame = 0;

function updateStoryImages() {
    storyFrame = 0;
    const height = window.innerHeight;
    const offsets = [];

    for (const { scene, image } of storyImages) {
        const rect = scene.getBoundingClientRect();
        if (rect.bottom < 0 || rect.top > height) continue;
        const passage = (height - rect.top) / (height + rect.height);
        offsets.push({ image, offset: (passage - 0.5) * 12 });
    }

    for (const { image, offset } of offsets) {
        image.style.setProperty("--story-offset", offset.toFixed(2) + "%");
    }
}

function scheduleStoryImages() {
    if (!storyFrame) storyFrame = window.requestAnimationFrame(updateStoryImages);
}

function syncStoryMotion() {
    if (storyMotion.matches) {
        window.addEventListener("scroll", scheduleStoryImages, { passive: true });
        window.addEventListener("resize", scheduleStoryImages);
        scheduleStoryImages();
        return;
    }
    window.removeEventListener("scroll", scheduleStoryImages);
    window.removeEventListener("resize", scheduleStoryImages);
    window.cancelAnimationFrame(storyFrame);
    storyFrame = 0;
    for (const { image } of storyImages) {
        image.style.removeProperty("--story-offset");
    }
}

if ("IntersectionObserver" in window) {
    const entranceObserver = new IntersectionObserver(entries => {
        for (const entry of entries) {
            if (!entry.isIntersecting) continue;
            entry.target.classList.add("story-inview");
            entranceObserver.unobserve(entry.target);
        }
    }, { threshold: 0.2 });

    for (const scene of storyScenes) entranceObserver.observe(scene);
}

storyMotion.addEventListener("change", syncStoryMotion);
syncStoryMotion();

const spotlight = document.querySelector("[data-home-spotlight]");
const spotlightControls = spotlight?.querySelector("[data-spotlight-controls]");

if (spotlightControls) {
    const track = spotlight.querySelector("[data-spotlight-track]");
    const slides = [...track.querySelectorAll("[data-spotlight-slide]")];
    const choiceTrack = spotlightControls.querySelector(".home-spotlight-select");
    const selectors = [...choiceTrack.querySelectorAll("[data-spotlight-go]")];
    const previous = spotlightControls.querySelector('[data-spotlight-step="-1"]');
    const next = spotlightControls.querySelector('[data-spotlight-step="1"]');
    const status = spotlightControls.querySelector("[data-spotlight-status]");
    let currentSlide = -1;
    let pendingScroll = 0;

    function updateSpotlight() {
        pendingScroll = 0;
        const index = Math.min(slides.length - 1, Math.max(0, Math.round(track.scrollLeft / track.clientWidth)));
        if (index === currentSlide) return;

        currentSlide = index;
        status.textContent = `Товар ${index + 1} із ${slides.length}`;
        for (const [position, button] of selectors.entries()) {
            button.setAttribute("aria-pressed", String(position === index));
            slides[position].classList.toggle("is-current", position === index);
        }
        const activeChoice = selectors[index];
        const currentLeft = choiceTrack.scrollLeft;
        const choiceStart = activeChoice.offsetLeft - 3;
        const choiceEnd = activeChoice.offsetLeft + activeChoice.offsetWidth + 3;
        if (choiceStart < currentLeft || choiceEnd > currentLeft + choiceTrack.clientWidth) {
            choiceTrack.scrollLeft = choiceStart < currentLeft ? choiceStart : choiceEnd - choiceTrack.clientWidth;
        }

        previous.setAttribute("aria-disabled", String(index === 0));
        next.setAttribute("aria-disabled", String(index === slides.length - 1));
    }

    function goToSlide(index) {
        const target = Math.max(0, Math.min(slides.length - 1, index));
        track.scrollTo({
            left: slides[target].offsetLeft,
            behavior: storyMotion.matches ? "smooth" : "instant",
        });
    }

    for (const [index, button] of selectors.entries()) {
        button.addEventListener("click", () => goToSlide(index));
    }
    previous.addEventListener("click", () => goToSlide(currentSlide - 1));
    next.addEventListener("click", () => goToSlide(currentSlide + 1));
    track.addEventListener("scroll", () => {
        if (!pendingScroll) pendingScroll = requestAnimationFrame(updateSpotlight);
    }, { passive: true });
    track.addEventListener("keydown", event => {
        if (event.target !== track || !["ArrowLeft", "ArrowRight"].includes(event.key)) return;
        event.preventDefault();
        goToSlide(currentSlide + (event.key === "ArrowRight" ? 1 : -1));
    });
    spotlightControls.hidden = false;
    updateSpotlight();
}