// static/js/main.js

// Global app object
const LuxuryBoutique = {
  init() {
    this.initHeader();
    this.initSearch();
    this.initCarousel();
    this.initQuickView();
    this.initFlashMessages();
    this.initProductActions();
    this.initMobileNav(); // Added mobile navigation
  },

  // Header functionality
  initHeader() {
    const header = document.getElementById('header');
    const hero = document.querySelector('.hero');
    
    if (hero) {
      header.classList.add('transparent');
      
      const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            header.classList.add('transparent');
            header.classList.remove('scrolled');
          } else {
            header.classList.remove('transparent');
            header.classList.add('scrolled');
          }
        });
      }, { threshold: 0.1 });
      
      observer.observe(hero);
    }
    
    // Mega menu keyboard navigation
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
      const link = item.querySelector('.nav-link');
      const menu = item.querySelector('.mega-menu');
      
      if (menu) {
        link.addEventListener('keydown', (e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            menu.style.opacity = menu.style.opacity === '1' ? '0' : '1';
            menu.style.visibility = menu.style.visibility === 'visible' ? 'hidden' : 'visible';
          }
        });
      }
    });
  },

  // Mobile Navigation
  initMobileNav() {
    const mobileToggle = document.querySelector('.mobile-nav-toggle');
    const mobileMenu = document.querySelector('.mobile-nav-menu');
    
    if (mobileToggle && mobileMenu) {
      mobileToggle.addEventListener('click', () => {
        mobileMenu.classList.toggle('active');
        
        // Animate hamburger icon
        const spans = mobileToggle.querySelectorAll('span');
        if (mobileMenu.classList.contains('active')) {
          spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
          spans[1].style.opacity = '0';
          spans[2].style.transform = 'rotate(-45deg) translate(7px, -6px)';
        } else {
          spans[0].style.transform = 'none';
          spans[1].style.opacity = '1';
          spans[2].style.transform = 'none';
        }
      });
      
      // Close mobile menu when clicking outside
      document.addEventListener('click', (e) => {
        if (!mobileToggle.contains(e.target) && !mobileMenu.contains(e.target)) {
          mobileMenu.classList.remove('active');
          const spans = mobileToggle.querySelectorAll('span');
          spans[0].style.transform = 'none';
          spans[1].style.opacity = '1';
          spans[2].style.transform = 'none';
        }
      });

      // Close mobile menu when clicking on a link
      const mobileLinks = mobileMenu.querySelectorAll('a');
      mobileLinks.forEach(link => {
        link.addEventListener('click', () => {
          mobileMenu.classList.remove('active');
          const spans = mobileToggle.querySelectorAll('span');
          spans[0].style.transform = 'none';
          spans[1].style.opacity = '1';
          spans[2].style.transform = 'none';
        });
      });
    }
  },

  // Search functionality
  initSearch() {
    const searchBtn = document.getElementById('search-btn');
    const searchOverlay = document.getElementById('search-overlay');
    const searchInput = document.getElementById('search-input');
    const searchClose = document.getElementById('search-close');
    const searchResults = document.getElementById('search-results');
    
    let searchTimeout;
    
    if (searchBtn) {
      searchBtn.addEventListener('click', () => {
        searchOverlay.classList.add('active');
        searchInput.focus();
        document.body.style.overflow = 'hidden';
      });
    }
    
    if (searchClose) {
      searchClose.addEventListener('click', this.closeSearch);
    }
    
    if (searchOverlay) {
      searchOverlay.addEventListener('click', (e) => {
        if (e.target === searchOverlay) {
          this.closeSearch();
        }
      });
    }
    
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && searchOverlay && searchOverlay.classList.contains('active')) {
        this.closeSearch();
      }
    });
    
    if (searchInput) {
      searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        const query = e.target.value.trim();
        
        if (query.length < 2) {
          searchResults.innerHTML = '';
          return;
        }
        
        searchTimeout = setTimeout(() => {
          this.performSearch(query);
        }, 300);
      });
    }
  },

  closeSearch() {
    const searchOverlay = document.getElementById('search-overlay');
    const searchResults = document.getElementById('search-results');
    const searchInput = document.getElementById('search-input');
    
    if (searchOverlay) searchOverlay.classList.remove('active');
    if (searchResults) searchResults.innerHTML = '';
    if (searchInput) searchInput.value = '';
    document.body.style.overflow = '';
  },

  async performSearch(query) {
    const searchResults = document.getElementById('search-results');
    
    try {
      const response = await fetch(`/search?q=${encodeURIComponent(query)}`);
      const results = await response.json();
      
      if (results.length === 0) {
        searchResults.innerHTML = '<p class="text-small" style="padding: 16px; text-align: center;">No results found. Try a different search term.</p>';
        return;
      }
      
      const resultsHTML = results.map(result => {
        const imageHTML = result.image ? 
          `<img src="${result.image}" alt="${result.name}" class="search-result-image">` : 
          '<div class="search-result-image" style="background-color: var(--color-muted-bg);"></div>';
        
        return `
          <a href="${result.url}" class="search-result-item">
            ${imageHTML}
            <div class="search-result-info">
              <h4>${this.highlightMatch(result.name, query)}</h4>
              <div class="search-result-meta">
                ${result.category} ${result.price ? `• ₹${result.price.toLocaleString()}` : ''}
              </div>
            </div>
          </a>
        `;
      }).join('');
      
      searchResults.innerHTML = resultsHTML;
    } catch (error) {
      console.error('Search error:', error);
      searchResults.innerHTML = '<p class="text-small" style="padding: 16px; text-align: center;">Search temporarily unavailable.</p>';
    }
  },

  highlightMatch(text, query) {
    const regex = new RegExp(`(${query})`, 'gi');
    return text.replace(regex, '<strong>$1</strong>');
  },

  // Carousel functionality
  initCarousel() {
    const carousel = document.getElementById('featured-carousel');
    if (!carousel) return;
    
    const prevBtn = document.querySelector('.carousel-prev');
    const nextBtn = document.querySelector('.carousel-next');
    
    if (prevBtn && nextBtn) {
      prevBtn.addEventListener('click', () => {
        carousel.scrollBy({ left: -300, behavior: 'smooth' });
      });
      
      nextBtn.addEventListener('click', () => {
        carousel.scrollBy({ left: 300, behavior: 'smooth' });
      });
    }
    
    // Touch/swipe support
    let startX, scrollLeft;
    
    carousel.addEventListener('touchstart', (e) => {
      startX = e.touches[0].pageX - carousel.offsetLeft;
      scrollLeft = carousel.scrollLeft;
    });
    
    carousel.addEventListener('touchmove', (e) => {
      if (!startX) return;
      e.preventDefault();
      const x = e.touches[0].pageX - carousel.offsetLeft;
      const walk = (x - startX) * 2;
      carousel.scrollLeft = scrollLeft - walk;
    });
    
    carousel.addEventListener('touchend', () => {
      startX = null;
    });
  },

  // Quick view modal
  initQuickView() {
    const quickViewBtns = document.querySelectorAll('.quick-view-btn');
    const modal = document.getElementById('quick-view-modal');
    const modalContent = document.getElementById('quick-view-content');
    const closeBtn = modal?.querySelector('.modal-close');
    
    quickViewBtns.forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        
        const productId = btn.dataset.productId;
        await this.showQuickView(productId);
      });
    });
    
    if (closeBtn) {
      closeBtn.addEventListener('click', () => {
        this.closeModal(modal);
      });
    }
    
    if (modal) {
      modal.addEventListener('click', (e) => {
        if (e.target === modal || e.target.classList.contains('modal-overlay')) {
          this.closeModal(modal);
        }
      });
      
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && modal.classList.contains('active')) {
          this.closeModal(modal);
        }
      });
    }
  },

  async showQuickView(productId) {
    const modal = document.getElementById('quick-view-modal');
    const content = document.getElementById('quick-view-content');
    
    if (!modal || !content) return;
    
    // Show loading state
    content.innerHTML = '<div style="padding: 40px; text-align: center;">Loading...</div>';
    this.showModal(modal);
    
    try {
      // In a real app, you'd fetch product data from API
      // For demo, we'll create mock content
      content.innerHTML = `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 32px; max-width: 800px;">
          <div>
            <img src="https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80" alt="Product" style="width: 100%; aspect-ratio: 4/5; object-fit: cover; border-radius: 4px;">
          </div>
          <div>
            <h3>Product Name</h3>
            <p class="product-tagline">Elegant design meets modern functionality.</p>
            <p class="product-price">₹25,000</p>
            <div style="margin: 24px 0;">
              <label>Size:</label>
              <select style="margin-left: 8px; padding: 4px 8px;">
                <option>Select size</option>
                <option>S</option>
                <option>M</option>
                <option>L</option>
              </select>
            </div>
            <button class="btn btn-primary" style="width: 100%;">Add to Bag</button>
            <a href="#" class="btn btn-secondary" style="width: 100%; margin-top: 12px;">View Full Details</a>
          </div>
        </div>
      `;
    } catch (error) {
      content.innerHTML = '<div style="padding: 40px; text-align: center;">Unable to load product details.</div>';
    }
  },

  showModal(modal) {
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';
    
    // Focus trap
    const focusableElements = modal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    const firstElement = focusableElements[0];
    const lastElement = focusableElements[focusableElements.length - 1];
    
    if (firstElement) firstElement.focus();
    
    modal.addEventListener('keydown', (e) => {
      if (e.key === 'Tab') {
        if (e.shiftKey) {
          if (document.activeElement === firstElement) {
            e.preventDefault();
            lastElement.focus();
          }
        } else {
          if (document.activeElement === lastElement) {
            e.preventDefault();
            firstElement.focus();
          }
        }
      }
    });
  },

  closeModal(modal) {
    modal.classList.remove('active');
    document.body.style.overflow = '';
  },

  // Flash messages
  initFlashMessages() {
    const flashMessages = document.querySelectorAll('.flash-message');
    
    flashMessages.forEach(message => {
      const closeBtn = message.querySelector('.flash-close');
      
      if (closeBtn) {
        closeBtn.addEventListener('click', () => {
          message.style.animation = 'slideOutRight 0.3s ease-in forwards';
          setTimeout(() => {
            message.remove();
          }, 300);
        });
      }
      
      // Auto-dismiss after 5 seconds
      setTimeout(() => {
        if (message.parentNode) {
          message.style.animation = 'slideOutRight 0.3s ease-in forwards';
          setTimeout(() => {
            message.remove();
          }, 300);
        }
      }, 5000);
    });
  },

  // Product actions (add to cart, wishlist)
  initProductActions() {
    const addToCartBtns = document.querySelectorAll('.add-to-cart-btn');
    const wishlistBtns = document.querySelectorAll('.wishlist-btn');
    
    addToCartBtns.forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        
        const productId = btn.dataset.productId;
        await this.addToCart(productId, btn);
      });
    });
    
    wishlistBtns.forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.preventDefault();
        e.stopPropagation();
        
        const productId = btn.dataset.productId;
        await this.toggleWishlist(productId, btn);
      });
    });
  },

  async addToCart(productId, button) {
    const originalText = button.textContent;
    button.textContent = 'Adding...';
    button.disabled = true;
    
    try {
      const response = await fetch('/add-to-cart', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          product_id: productId,
          quantity: 1,
          selected_size: null, // Would get from form in real implementation
          selected_color: null
        })
      });
      
      const result = await response.json();
      
      if (result.success) {
        // Update cart count
        const cartCount = document.getElementById('cart-count');
        if (cartCount) {
          const newCount = parseInt(cartCount.textContent || '0') + 1;
          cartCount.textContent = newCount;
          cartCount.style.animation = 'none';
          setTimeout(() => {
            cartCount.style.animation = 'pulse 0.3s ease-in-out';
          }, 10);
        } else {
          // Create cart count if it doesn't exist
          const cartBtn = document.querySelector('.cart-btn');
          if (cartBtn) {
            const countSpan = document.createElement('span');
            countSpan.className = 'cart-count';
            countSpan.id = 'cart-count';
            countSpan.textContent = '1';
            cartBtn.appendChild(countSpan);
          }
        }
        
        // Show success message
        this.showToast(result.message, 'success');
        
        // Brief success state
        button.textContent = 'Added!';
        setTimeout(() => {
          button.textContent = originalText;
          button.disabled = false;
        }, 1500);
      } else {
        throw new Error(result.message || 'Failed to add to cart');
      }
    } catch (error) {
      console.error('Add to cart error:', error);
      this.showToast('Unable to add item to bag. Please try again.', 'error');
      button.textContent = originalText;
      button.disabled = false;
    }
  },

  async toggleWishlist(productId, button) {
    // Wishlist functionality would be implemented similarly to add to cart
    this.showToast('Wishlist feature coming soon.', 'info');
  },

  showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `flash-message flash-${type}`;
    toast.innerHTML = `
      ${message}
      <button class="flash-close" aria-label="Dismiss message">×</button>
    `;
    
    const container = document.querySelector('.flash-messages') || this.createToastContainer();
    container.appendChild(toast);
    
    // Add close functionality
    const closeBtn = toast.querySelector('.flash-close');
    closeBtn.addEventListener('click', () => {
      toast.style.animation = 'slideOutRight 0.3s ease-in forwards';
      setTimeout(() => toast.remove(), 300);
    });
    
    // Auto-dismiss
    setTimeout(() => {
      if (toast.parentNode) {
        toast.style.animation = 'slideOutRight 0.3s ease-in forwards';
        setTimeout(() => toast.remove(), 300);
      }
    }, 4000);
  },

  createToastContainer() {
    const container = document.createElement('div');
    container.className = 'flash-messages';
    document.body.appendChild(container);
    return container;
  }
};

// Newsletter form
document.addEventListener('DOMContentLoaded', () => {
  LuxuryBoutique.init();
  
  const newsletterForm = document.querySelector('.newsletter-form');
  if (newsletterForm) {
    newsletterForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const email = e.target.querySelector('input[type="email"]').value;
      
      // Simulate newsletter signup
      LuxuryBoutique.showToast('Thank you for subscribing to our newsletter.', 'success');
      e.target.reset();
    });
  }
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
  @keyframes pulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.1); }
    100% { transform: scale(1); }
  }
  
  @keyframes slideOutRight {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(100%);
      opacity: 0;
    }
  }
`;
document.head.appendChild(style);
