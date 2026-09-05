import React from 'react';

export default function HeroBackground() {
  return (
    <div
      className="fixed inset-0 -z-10 overflow-hidden pointer-events-none bg-[#050711]"
      aria-hidden="true"
    >
      {/* Subtle Indigo / Cyan Ambient Glows */}
      <div
        className="absolute -top-32 left-1/4 w-[600px] h-[400px] rounded-full bg-indigo-600/10 blur-[130px]"
      />
      <div
        className="absolute top-1/3 right-10 w-[500px] h-[350px] rounded-full bg-cyan-600/[0.07] blur-[120px]"
      />
      <div
        className="absolute bottom-10 left-10 w-[450px] h-[300px] rounded-full bg-violet-600/[0.06] blur-[110px]"
      />

      {/* Subtle Technical Grid */}
      <div
        className="absolute inset-0 opacity-20"
        style={{
          backgroundImage: `
            linear-gradient(rgba(99, 102, 241, 0.12) 1px, transparent 1px),
            linear-gradient(90deg, rgba(99, 102, 241, 0.12) 1px, transparent 1px)
          `,
          backgroundSize: '36px 36px',
        }}
      />
    </div>
  );
}