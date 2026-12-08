const menuButton = document.getElementById("mobile-menu-button");
const mobileMenu = document.getElementById("mobile-menu");
const moreMenu = document.querySelector(".nav-more");

function closeMobileMenu() {
    if (!menuButton || !mobileMenu) return;
    mobileMenu.hidden = true;
    menuButton.setAttribute("aria-expanded", "false");
    menuButton.setAttribute("aria-label", "Відкрити меню");
}

if (menuButton && mobileMenu) {
    menuButton.addEventListener("click", () => {
        const opening = mobileMenu.hidden;
        mobileMenu.hidden = !opening;
        menuButton.setAttribute("aria-expanded", String(opening));
        menuButton.setAttribute("aria-label", opening ? "Закрити меню" : "Відкрити меню");
    });
    window.addEventListener("resize", () => {
        if (window.innerWidth > 980) closeMobileMenu();
    });
}

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        closeMobileMenu();
        if (moreMenu) moreMenu.open = false;
    }
});

document.addEventListener("click", (event) => {
    if (moreMenu && !moreMenu.contains(event.target)) moreMenu.open = false;
});

const header = document.querySelector(".site-header-shell");
const updateHeader = () => header?.classList.toggle("is-scrolled", window.scrollY > 12);
updateHeader();
window.addEventListener("scroll", updateHeader, { passive: true });

if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const observer = new IntersectionObserver((entries) => {
        for (const entry of entries) {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-inview");
                observer.unobserve(entry.target);
            }
        }
    }, { threshold: 0.08 });
    document.querySelectorAll("[data-reveal]").forEach((element) => observer.observe(element));
}

