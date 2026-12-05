
document.addEventListener("DOMContentLoaded", function () {
    const toggleButton = document.getElementById("drawerToggle");
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("drawerOverlay");

    if (!toggleButton || !sidebar || !overlay) {
        console.error("Drawer initialization failed: required HTML elements are missing.");
        return;
    }

    const mobileWidth = 750;

    function openDrawer() {
        document.body.classList.remove("drawer-closed");
        toggleButton.setAttribute("aria-expanded", "true");
    }

    function closeDrawer() {
        document.body.classList.add("drawer-closed");
        toggleButton.setAttribute("aria-expanded", "false");
    }

    function initializeDrawer() {
        if (window.innerWidth <= mobileWidth) {
            closeDrawer();
        } else {
            openDrawer();
        }
    }

    toggleButton.addEventListener("click", function () {
        const isClosed = document.body.classList.contains("drawer-closed");

        if (isClosed) {
            openDrawer();
        } else {
            closeDrawer();
        }
    });

    overlay.addEventListener("click", closeDrawer);

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeDrawer();
        }
    });

    sidebar.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () {
            if (window.innerWidth <= mobileWidth) {
                closeDrawer();
            }
        });
    });

    initializeDrawer();

    let previousMobileState = window.innerWidth <= mobileWidth;

    window.addEventListener("resize", function () {
        const currentMobileState = window.innerWidth <= mobileWidth;

        if (currentMobileState !== previousMobileState) {
            initializeDrawer();
            previousMobileState = currentMobileState;
        }
    });

    console.log("Financial Research Assistant dashboard initialized.");
});
