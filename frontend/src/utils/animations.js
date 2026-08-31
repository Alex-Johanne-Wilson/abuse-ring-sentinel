// src/utils/animations.js
import { animate } from 'animejs';


// Helper to respect prefers-reduced-motion
export function prefersReducedMotion() {
  return typeof window !== 'undefined' && typeof window.matchMedia === 'function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

export function animateStatusIndicator() {
  if (prefersReducedMotion()) return;
  const el = typeof document !== 'undefined' ? document.querySelector('.status-indicator') : null;
  if (!el || typeof animate !== 'function') return;
  try {
    animate(el, {
      scale: [1, 1.2, 1],
      duration: 1500,
      ease: 'inOutSine',
      loop: true,
    });
  } catch (e) {
    // Graceful fallback
  }
}

export function animateRiskScore(element, targetScore) {
  if (!element) return;
  element.textContent = targetScore;
  if (prefersReducedMotion() || typeof animate !== 'function') {
    return;
  }
  try {
    animate(element, {
      innerHTML: [0, targetScore],
      round: 1,
      duration: 1000,
      ease: 'outCubic',
    });
  } catch (e) {
    element.textContent = targetScore;
  }
}


export function animatePanelIn(element) {
  if (!element || prefersReducedMotion() || typeof animate !== 'function') return;
  try {
    animate(element, {
      translateY: [20, 0],
      opacity: [0, 1],
      duration: 500,
      ease: 'outQuad',
    });
  } catch (e) {
    // Graceful fallback
  }
}

export function animateNodePulse(nodes) {
  if (!nodes || prefersReducedMotion() || typeof animate !== 'function') return;
  try {
    animate(nodes, {
      scale: [1, 1.05, 1],
      duration: 1200,
      ease: 'inOutSine',
      loop: true,
    });
  } catch (e) {
    // Graceful fallback
  }
}

export function animateLoadingSpinner(element) {
  if (!element || prefersReducedMotion() || typeof animate !== 'function') return;
  try {
    animate(element, {
      rotate: '1turn',
      duration: 800,
      ease: 'linear',
      loop: true,
    });
  } catch (e) {
    // Graceful fallback
  }
}

