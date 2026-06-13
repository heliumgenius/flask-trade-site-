/**
 * Image fallback — replaces data-fallback images on load error.
 * Avoids inline onerror XSS risk by handling in external JS (L2 fix).
 */
document.addEventListener('DOMContentLoaded', function () {
    // Image fallback
    document.querySelectorAll('img[data-fallback]').forEach(function (img) {
        img.addEventListener('error', function () {
            var wrapper = img.closest('.card-img-wrapper, .product-image-wrapper');
            var fallback = img.getAttribute('data-fallback') || 'Product';
            var el = document.createElement('div');
            var isLarge = wrapper && wrapper.classList.contains('product-image-wrapper');
            el.className = isLarge ? 'product-img-fallback-lg' : 'product-img-fallback';
            el.textContent = fallback.substring(0, 20);
            if (img.parentElement) {
                img.parentElement.replaceChild(el, img);
            }
        });
    });

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            var targetId = this.getAttribute('href');
            if (targetId === '#') return;
            var target = document.querySelector(targetId);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // Activate current nav link based on URL path
    var currentPath = window.location.pathname;
    document.querySelectorAll('.navbar-nav .nav-link').forEach(function (link) {
        var href = link.getAttribute('href');
        if (href && currentPath.indexOf(href) !== -1 && href.length > 3) {
            link.classList.add('active');
        }
    });
});
