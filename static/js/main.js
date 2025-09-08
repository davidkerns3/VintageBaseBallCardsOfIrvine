// Vintage Sports Cards Marketplace - Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Image lazy loading
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(img => imageObserver.observe(img));

    // Search form auto-submit on filter change
    const searchForm = document.querySelector('#catalog-filters');
    if (searchForm) {
        const filterInputs = searchForm.querySelectorAll('select, input[type="checkbox"]');
        filterInputs.forEach(input => {
            if (input.type !== 'text' && input.type !== 'number') {
                input.addEventListener('change', function() {
                    searchForm.submit();
                });
            }
        });
    }

    // Card hover effects
    const cardElements = document.querySelectorAll('.card-vintage');
    cardElements.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Add to cart confirmation
    const addToCartButtons = document.querySelectorAll('a[href*="add_to_cart"]');
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Add loading state
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
            button.classList.add('disabled');
        });
    });

    // Image error handling
    const cardImages = document.querySelectorAll('.card-img-top');
    cardImages.forEach(img => {
        img.addEventListener('error', function() {
            this.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZGRkIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIxNCIgZmlsbD0iIzk5OSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPk5vIEltYWdlPC90ZXh0Pjwvc3ZnPg==';
            this.alt = 'No Image Available';
        });
    });

    // Price formatting
    const priceElements = document.querySelectorAll('.price-display, .text-vintage');
    priceElements.forEach(element => {
        if (element.textContent.includes('$')) {
            const price = parseFloat(element.textContent.replace('$', ''));
            if (!isNaN(price)) {
                element.textContent = '$' + price.toFixed(2);
            }
        }
    });

    // Smooth scrolling for anchor links
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitButton = form.querySelector('button[type="submit"], input[type="submit"]');
            if (submitButton) {
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                submitButton.disabled = true;
            }
        });
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-info)');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert.parentNode) {
                alert.style.opacity = '0';
                setTimeout(() => {
                    alert.remove();
                }, 300);
            }
        }, 5000);
    });

    // Search suggestions (if we had a search API)
    const searchInput = document.querySelector('input[name="query"]');
    if (searchInput) {
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                // Here we could implement search suggestions
                if (this.value.trim()) {
                    console.log('Search query:', this.value);
                }
            }, 300);
        });
    }

    // Cart count animation
    const cartBadge = document.querySelector('.badge');
    if (cartBadge) {
        const observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
                if (mutation.type === 'childList' || mutation.type === 'characterData') {
                    cartBadge.style.transform = 'scale(1.2)';
                    setTimeout(() => {
                        cartBadge.style.transform = 'scale(1)';
                    }, 200);
                }
            });
        });
        
        observer.observe(cartBadge, {
            childList: true,
            characterData: true,
            subtree: true
        });
    }

    // Keyboard navigation for cards
    const cards = document.querySelectorAll('.card-vintage');
    cards.forEach(card => {
        card.setAttribute('tabindex', '0');
        card.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                const detailLink = card.querySelector('a[href*="card_detail"]');
                if (detailLink) {
                    detailLink.click();
                }
            }
        });
    });

    // Card flip keyboard navigation (for card detail pages)
    document.addEventListener('keydown', function(e) {
        // Only activate on card detail pages (check if card flip elements exist)
        if (document.getElementById('cardFrontImage') && document.getElementById('cardBackImage')) {
            if (e.key === 'ArrowLeft') {
                showCardSide('front');
            } else if (e.key === 'ArrowRight') {
                showCardSide('back');
            }
        }
    });

    // Grading company field toggle for add card form
    const gradingSelect = document.getElementById('grading_company');
    if (gradingSelect) {
        function toggleGradingFields() {
            const gradeField = document.getElementById('grade_field');
            const conditionField = document.getElementById('condition_field');
            
            if (gradeField && conditionField) {
                if (gradingSelect.value === 'Ungraded') {
                    gradeField.style.display = 'none';
                    conditionField.style.display = 'block';
                } else {
                    gradeField.style.display = 'block';
                    conditionField.style.display = 'none';
                }
            }
        }
        
        gradingSelect.addEventListener('change', toggleGradingFields);
        toggleGradingFields(); // Initialize on page load
    }

    console.log('Vintage Sports Cards Marketplace initialized');
});

// Utility functions
function formatPrice(price) {
    return '$' + parseFloat(price).toFixed(2);
}

function showLoading(element) {
    element.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    element.disabled = true;
}

function hideLoading(element, originalText) {
    element.innerHTML = originalText;
    element.disabled = false;
}

// Card front/back toggle functionality
function showCardSide(side) {
    console.log('Switching to side:', side);
    
    const frontImage = document.getElementById('cardFrontImage');
    const backImage = document.getElementById('cardBackImage');
    const frontBtn = document.getElementById('frontBtn');
    const backBtn = document.getElementById('backBtn');
    const indicator = document.getElementById('sideIndicator');
    
    // Check if elements exist (some cards may not have back images)
    if (!frontImage || !backImage || !frontBtn || !backBtn || !indicator) {
        console.warn('Card flip elements not found');
        return;
    }
    
    if (side === 'front') {
        frontImage.style.display = 'block';
        backImage.style.display = 'none';
        frontBtn.classList.add('active');
        frontBtn.classList.remove('btn-outline-vintage');
        frontBtn.classList.add('btn-vintage');
        backBtn.classList.remove('active');
        backBtn.classList.add('btn-outline-vintage');
        backBtn.classList.remove('btn-vintage');
        indicator.textContent = 'Front Side';
    } else if (side === 'back') {
        frontImage.style.display = 'none';
        backImage.style.display = 'block';
        backBtn.classList.add('active');
        backBtn.classList.remove('btn-outline-vintage');
        backBtn.classList.add('btn-vintage');
        frontBtn.classList.remove('active');
        frontBtn.classList.add('btn-outline-vintage');
        frontBtn.classList.remove('btn-vintage');
        indicator.textContent = 'Back Side - Stats & Info';
    }
}

// Export functions for global use
window.VintageCards = {
    formatPrice,
    showLoading,
    hideLoading
};

// Make showCardSide globally available
window.showCardSide = showCardSide;
