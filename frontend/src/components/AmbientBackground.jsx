// src/components/AmbientBackground.jsx — Continuous ambient motion layer
import React, { useEffect, useRef } from 'react';
import { animate, prefersReducedMotion } from '../utils/animations';

export default function AmbientBackground() {
  const glowRef = useRef(null);
  const gridRef = useRef(null);
  const particlesRef = useRef([]);
  const animsRef = useRef([]);

  useEffect(() => {
    if (prefersReducedMotion()) return;

    const anims = [];

    if (glowRef.current) {
      const a = animate(glowRef.current, {
        translateX: ['-5%', '5%'],
        translateY: ['-3%', '3%'],
        duration: 12000,
        ease: 'inOutSine',
        alternate: true,
        loop: true,
      });
      if (a) anims.push(a);
    }

    if (gridRef.current) {
      const a = animate(gridRef.current, {
        backgroundPosition: ['0px 0px', '40px 40px'],
        duration: 20000,
        ease: 'linear',
        loop: true,
      });
      if (a) anims.push(a);
    }

    particlesRef.current.forEach((el, i) => {
      if (!el) return;
      const a = animate(el, {
        translateY: [0, -8, 0],
        opacity: [0.15, 0.35, 0.15],
        duration: 4000 + i * 800,
        ease: 'inOutSine',
        loop: true,
        delay: i * 600,
      });
      if (a) anims.push(a);
    });

    animsRef.current = anims;
    return () => {
      anims.forEach((a) => {
        try { if (a?.pause) a.pause(); } catch {}
      });
    };
  }, []);

  return (
    <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none" aria-hidden="true">
      <div
        ref={gridRef}
        className="absolute inset-0 ambient-grid opacity-60"
      />
      <div
        ref={glowRef}
        className="absolute inset-0"
        style={{
          background:
            'radial-gradient(ellipse 50% 40% at 30% 40%, rgba(99,102,241,0.08), transparent 70%), radial-gradient(ellipse 40% 35% at 70% 60%, rgba(6,182,212,0.06), transparent 70%)',
        }}
      />
      {[...Array(6)].map((_, i) => (
        <div
          key={i}
          ref={(el) => { particlesRef.current[i] = el; }}
          className="absolute w-1 h-1 rounded-full bg-indigo-400/30"
          style={{
            left: `${12 + i * 15}%`,
            top: `${20 + (i % 3) * 25}%`,
          }}
        />
      ))}
    </div>
  );
}
