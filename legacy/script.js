const observer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.18 });
document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if (!prefersReducedMotion) {
  const hero = document.querySelector('.hero');
  const copy = document.querySelector('.hero-copy');
  const sun = document.querySelector('.sun-disc');
  const flowers = document.querySelectorAll('.flower');
  let ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const y = window.scrollY;
      const h = hero.offsetHeight;
      if (y < h) {
        copy.style.transform = `translate3d(0, ${y * .22}px, 65px) rotateX(${y * .008}deg)`;
        sun.style.transform = `translate3d(${y * -.025}px, ${y * .12}px, -30px) rotate(${y * .025}deg)`;
        hero.style.backgroundPosition = `center ${y * .15}px`;
        flowers.forEach((f, i) => f.style.transform = `translate3d(0, ${y * (i % 2 ? -.06 : .1)}px, ${Math.sin(y / 100 + i) * 12}px) rotate(${y * .04 * (i + 1)}deg)`);
      }
      ticking = false;
    });
  }, { passive: true });

  document.querySelectorAll('[data-tilt]').forEach(card => {
    card.addEventListener('pointermove', e => {
      if (e.pointerType === 'touch') return;
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - .5;
      const y = (e.clientY - r.top) / r.height - .5;
      const lift = card.classList.contains('featured') ? -18 : 0;
      card.style.transform = `translateY(${lift - 5}px) rotateX(${-y * 7}deg) rotateY(${x * 9}deg)`;
    });
    card.addEventListener('pointerleave', () => {
      card.style.transform = card.classList.contains('featured') ? 'translateY(-18px)' : '';
    });
  });

  const gallery = document.querySelector('.photo-stack');
  const photos = [...document.querySelectorAll('.photo')];
  window.addEventListener('scroll', () => {
    const rect = gallery.getBoundingClientRect();
    const progress = Math.max(-1, Math.min(1, (window.innerHeight * .65 - rect.top) / (window.innerHeight + rect.height)));
    photos.forEach((photo, i) => {
      const side = i === 0 ? -1 : i === 2 ? 1 : 0;
      const base = i === 0 ? -10 : i === 2 ? 9 : 2;
      photo.style.transform = `translate3d(${side * progress * 16}px, ${-progress * (i === 1 ? 12 : 4)}px, ${i === 1 ? 50 : -20}px) rotate(${base + progress * side * 4}deg)`;
    });
  }, { passive: true });
}
