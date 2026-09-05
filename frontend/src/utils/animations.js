// src/utils/animations.js — Phase 8.5 Central Animation System
// Uses Anime.js v4 API: animate, createTimeline, stagger
import { animate, createTimeline, stagger } from 'animejs';

export { animate, createTimeline, stagger };

// ─── Reduced‑motion helper ───────────────────────────────────────────
export function prefersReducedMotion() {
  return (
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  );
}

// ─── Status indicator pulse (Header) ─────────────────────────────────
export function animateStatusIndicator() {
  if (prefersReducedMotion()) return null;
  const el =
    typeof document !== 'undefined'
      ? document.querySelector('.status-indicator')
      : null;
  if (!el) return null;
  try {
    return animate(el, {
      scale: [1, 1.3, 1],
      opacity: [0.7, 1, 0.7],
      duration: 2000,
      ease: 'inOutSine',
      loop: true,
    });
  } catch {
    return null;
  }
}

// ─── Risk score count‑up ─────────────────────────────────────────────
export function animateRiskScore(element, targetScore) {
  if (!element) return null;
  element.textContent = String(targetScore);
  if (prefersReducedMotion()) return null;
  try {
    const obj = { val: 0 };
    return animate(obj, {
      val: [0, targetScore],
      duration: 1200,
      ease: 'outExpo',
      onUpdate: () => {
        element.textContent = Math.round(obj.val);
      },
      onComplete: () => {
        element.textContent = typeof targetScore === 'number'
          ? (Number.isInteger(targetScore) ? targetScore : targetScore.toFixed(1))
          : targetScore;
      },
    });
  } catch {
    element.textContent = String(targetScore);
    return null;
  }
}

// ─── SVG gauge arc draw ──────────────────────────────────────────────
export function animateRiskGauge(pathElement, targetPercent) {
  if (!pathElement) return null;
  const final = Math.max(0, Math.min(100, targetPercent));
  if (prefersReducedMotion()) {
    pathElement.setAttribute('stroke-dasharray', `${final}, 100`);
    return null;
  }
  try {
    const obj = { val: 0 };
    return animate(obj, {
      val: [0, final],
      duration: 1400,
      ease: 'outCubic',
      onUpdate: () => {
        pathElement.setAttribute('stroke-dasharray', `${obj.val}, 100`);
      },
    });
  } catch {
    pathElement.setAttribute('stroke-dasharray', `${final}, 100`);
    return null;
  }
}

// ─── Panel entrance ──────────────────────────────────────────────────
export function animatePanelIn(element) {
  if (!element || prefersReducedMotion()) return null;
  try {
    return animate(element, {
      translateY: [30, 0],
      opacity: [0, 1],
      duration: 600,
      ease: 'outCubic',
    });
  } catch {
    return null;
  }
}

// ─── Stagger‑in for child elements ───────────────────────────────────
export function animateStaggerIn(elements) {
  if (!elements || !elements.length || prefersReducedMotion()) return null;
  try {
    return animate(elements, {
      translateY: [20, 0],
      opacity: [0, 1],
      duration: 500,
      ease: 'outCubic',
      delay: stagger(80),
    });
  } catch {
    return null;
  }
}

// ─── Evidence cards stagger ──────────────────────────────────────────
export function animateEvidenceStagger(elements) {
  if (!elements || !elements.length || prefersReducedMotion()) return null;
  try {
    return animate(elements, {
      translateX: [-15, 0],
      opacity: [0, 1],
      duration: 400,
      ease: 'outCubic',
      delay: stagger(60),
    });
  } catch {
    return null;
  }
}

// ─── Network node pulse ──────────────────────────────────────────────
// intensity scales subtly with real risk severity (1 = nominal, up to ~1.5 = high risk)
export function animateNodePulse(nodes, intensity = 1) {
  if (!nodes || !nodes.length || prefersReducedMotion()) return null;
  const safeIntensity = Math.max(1, Math.min(1.5, intensity));
  const peakScale = 1 + 0.08 * safeIntensity;
  const duration = 2400 / safeIntensity;
  try {
    return animate(nodes, {
      scale: [1, peakScale, 1],
      opacity: [0.85, 1, 0.85],
      duration,
      ease: 'inOutSine',
      loop: true,
      delay: stagger(300),
    });
  } catch {
    return null;
  }
}

// ─── Data particle along SVG path ────────────────────────────────────
export function animateDataParticle(particleEl, pathEl) {
  if (!particleEl || !pathEl || prefersReducedMotion()) return null;
  try {
    const len = pathEl.getTotalLength();
    const obj = { t: 0 };
    return animate(obj, {
      t: [0, 1],
      duration: 2000 + Math.random() * 1000,
      ease: 'linear',
      loop: true,
      onUpdate: () => {
        const pt = pathEl.getPointAtLength(obj.t * len);
        particleEl.setAttribute('cx', pt.x);
        particleEl.setAttribute('cy', pt.y);
      },
    });
  } catch {
    return null;
  }
}

// ─── Loading spinner ─────────────────────────────────────────────────
export function animateLoadingSpinner(element) {
  if (!element || prefersReducedMotion()) return null;
  try {
    return animate(element, {
      rotate: [0, 360],
      duration: 1200,
      ease: 'linear',
      loop: true,
    });
  } catch {
    return null;
  }
}

// ─── Investigation timeline (orchestrate result appearance) ──────────
export function createInvestigationTimeline(refs) {
  if (prefersReducedMotion()) {
    Object.values(refs).forEach((el) => {
      if (el) {
        el.style.opacity = '1';
        el.style.transform = 'none';
      }
    });
    return null;
  }

  try {
    const tl = createTimeline({ defaults: { ease: 'outCubic' } });

    if (refs.complete) {
      refs.complete.style.opacity = '0';
      tl.add(refs.complete, { opacity: [0, 1], scale: [0.98, 1], duration: 350 }, 0);
    }
    if (refs.banner) {
      refs.banner.style.opacity = '0';
      tl.add(refs.banner, { translateY: [24, 0], opacity: [0, 1], duration: 450 }, 100);
    }
    if (refs.gauge) {
      refs.gauge.style.opacity = '0';
      tl.add(refs.gauge, { scale: [0.92, 1], opacity: [0, 1], duration: 550 }, 250);
    }
    if (refs.metrics) {
      refs.metrics.style.opacity = '0';
      tl.add(refs.metrics, { translateY: [16, 0], opacity: [0, 1], duration: 400 }, 400);
    }
    if (refs.network) {
      refs.network.style.opacity = '0';
      tl.add(refs.network, { translateY: [20, 0], opacity: [0, 1], duration: 500 }, 500);
    }
    if (refs.signals) {
      refs.signals.style.opacity = '0';
      tl.add(refs.signals, { translateY: [16, 0], opacity: [0, 1], duration: 400 }, 700);
    }
    if (refs.evidence) {
      refs.evidence.style.opacity = '0';
      tl.add(refs.evidence, { translateY: [16, 0], opacity: [0, 1], duration: 400 }, 850);
    }
    if (refs.explanation) {
      refs.explanation.style.opacity = '0';
      tl.add(refs.explanation, { translateY: [16, 0], opacity: [0, 1], duration: 400 }, 1000);
    }
    if (refs.audit) {
      refs.audit.style.opacity = '0';
      tl.add(refs.audit, { translateY: [10, 0], opacity: [0, 1], duration: 300 }, 1150);
    }
    return tl;
  } catch {
    Object.values(refs).forEach((el) => {
      if (el) { el.style.opacity = '1'; el.style.transform = 'none'; }
    });
    return null;
  }
}

// ─── Scroll section reveal ───────────────────────────────────────────
export function animateSectionReveal(element) {
  if (!element || prefersReducedMotion()) return null;
  try {
    return animate(element, {
      translateY: [28, 0],
      opacity: [0, 1],
      scale: [0.97, 1],
      duration: 700,
      ease: 'outCubic',
    });
  } catch {
    return null;
  }
}

// ─── Network graph sequential build ──────────────────────────────────
export function animateNetworkBuild(container, nodeEls, edgeEls) {
  if (prefersReducedMotion()) {
    [container, ...nodeEls, ...edgeEls].forEach((el) => {
      if (el) { el.style.opacity = '1'; el.style.strokeDashoffset = '0'; }
    });
    return null;
  }
  try {
    const tl = createTimeline({ defaults: { ease: 'outCubic' } });
    if (container) {
      container.style.opacity = '0';
      tl.add(container, { opacity: [0, 1], duration: 300 }, 0);
    }
    if (nodeEls?.length) {
      nodeEls.forEach((el, i) => { if (el) el.style.opacity = '0'; });
      tl.add(nodeEls.filter(Boolean), {
        scale: [0.6, 1],
        opacity: [0, 1],
        duration: 400,
        delay: stagger(120),
      }, 200);
    }
    if (edgeEls?.length) {
      edgeEls.forEach((el) => {
        if (el) {
          const len = el.getTotalLength?.() || 100;
          el.style.strokeDasharray = len;
          el.style.strokeDashoffset = len;
        }
      });
      edgeEls.forEach((el, i) => {
        if (!el) return;
        const len = el.getTotalLength?.() || 100;
        tl.add(el, { strokeDashoffset: [len, 0], duration: 500, ease: 'outQuad' }, 350 + i * 150);
      });
    }
    return tl;
  } catch {
    return null;
  }
}

// ─── Form field update flash ─────────────────────────────────────────
export function animateFieldUpdate(elements) {
  if (!elements?.length || prefersReducedMotion()) return null;
  try {
    return animate(elements, {
      backgroundColor: ['rgba(99,102,241,0.15)', 'rgba(99,102,241,0)'],
      duration: 600,
      ease: 'outQuad',
      delay: stagger(40),
    });
  } catch {
    return null;
  }
}

// ─── Latency number pulse ────────────────────────────────────────────
export function animateLatency(element, newValue) {
  if (!element) return null;
  element.textContent = newValue;
  if (prefersReducedMotion()) return null;
  try {
    return animate(element, {
      scale: [1.15, 1],
      opacity: [0.5, 1],
      duration: 400,
      ease: 'outCubic',
    });
  } catch {
    return null;
  }
}

// ─── Text reveal (explanation) ───────────────────────────────────────
export function animateTextReveal(element) {
  if (!element || prefersReducedMotion()) return null;
  try {
    return animate(element, {
      opacity: [0, 1],
      translateY: [8, 0],
      duration: 600,
      ease: 'outCubic',
    });
  } catch {
    return null;
  }
}

// ─── Scan line on loading button ─────────────────────────────────────
export function animateScanLine(element) {
  if (!element || prefersReducedMotion()) return null;
  try {
    return animate(element, {
      translateX: ['-100%', '200%'],
      duration: 1800,
      ease: 'linear',
      loop: true,
    });
  } catch {
    return null;
  }
}
