const slides = Array.from(document.querySelectorAll('.hero-slide'));
const dots = Array.from(document.querySelectorAll('.carousel-dot'));
const prevBtn = document.getElementById('prev-slide');
const nextBtn = document.getElementById('next-slide');
const exploreBtn = document.getElementById('explore-btn');

let currentSlide = 0;
let autoSlideTimer = null;

function showHomeToast(message) {
  const container = document.getElementById('toast-container');
  if (!container || !message) return;

  const toast = document.createElement('div');
  toast.className = 'toast toast-success';
  toast.innerHTML = `
    <span class="toast-icon">✅</span>
    <span class="toast-msg">${message}</span>
  `;
  container.appendChild(toast);

  window.setTimeout(() => {
    toast.style.animation = 'fadeOut 0.3s ease forwards';
    window.setTimeout(() => toast.remove(), 320);
  }, 3200);
}

function consumeFlashMessage() {
  const success = sessionStorage.getItem('flash_success');
  if (success) {
    sessionStorage.removeItem('flash_success');
    showHomeToast(success);
  }
}

function setSlide(index) {
  currentSlide = (index + slides.length) % slides.length;

  slides.forEach((slide, slideIndex) => {
    slide.classList.toggle('active', slideIndex === currentSlide);
  });

  dots.forEach((dot, dotIndex) => {
    dot.classList.toggle('active', dotIndex === currentSlide);
  });
}

function nextSlide() {
  setSlide(currentSlide + 1);
}

function previousSlide() {
  setSlide(currentSlide - 1);
}

function restartAutoSlide() {
  window.clearInterval(autoSlideTimer);
  autoSlideTimer = window.setInterval(nextSlide, 4500);
}

prevBtn?.addEventListener('click', () => {
  previousSlide();
  restartAutoSlide();
});

nextBtn?.addEventListener('click', () => {
  nextSlide();
  restartAutoSlide();
});

dots.forEach((dot, index) => {
  dot.addEventListener('click', () => {
    setSlide(index);
    restartAutoSlide();
  });
});

exploreBtn?.addEventListener('click', () => {
  document.getElementById('features')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

setSlide(0);
restartAutoSlide();
consumeFlashMessage();
