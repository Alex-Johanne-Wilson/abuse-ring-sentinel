import React, { useEffect } from 'react';
import { useScrollReveal } from '../hooks/useScrollReveal';
import { animateSectionReveal, animateStaggerIn, prefersReducedMotion } from '../utils/animations';

export default function SectionReveal({
  id,
  children,
  className = '',
  stagger = false,
  label,
}) {
  const { ref, visible } = useScrollReveal({ once: true });

  useEffect(() => {
    if (!visible || !ref.current) return;
    animateSectionReveal(ref.current);
    if (stagger) {
      const items = ref.current.querySelectorAll('.reveal-child');
      if (items.length) animateStaggerIn(Array.from(items));
    }
  }, [visible, stagger, ref]);

  return (
    <section
      id={id}
      ref={ref}
      className={`scroll-reveal ${visible || prefersReducedMotion() ? 'is-visible' : ''} ${className}`}
    >
      {label && (
        <div className="section-marker">
          <span className="section-marker-line" />
          <span className="section-marker-text">{label}</span>
        </div>
      )}
      {children}
    </section>
  );
}
