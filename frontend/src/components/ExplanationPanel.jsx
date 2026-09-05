import React, { useEffect, useRef } from 'react';
import { animateTextReveal } from '../utils/animations';

export default function ExplanationPanel({ explanation }) {
  const panelRef = useRef(null);
  const textRef = useRef(null);

  useEffect(() => {
    if (panelRef.current) animateTextReveal(panelRef.current);
    if (textRef.current && typeof explanation === 'string') animateTextReveal(textRef.current);
  }, [explanation]);

  return (
    <div ref={panelRef} className="relative h-full flex flex-col justify-between p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden">
      <div>
        <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15 mb-4">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-violet-400 shadow-[0_0_8px_rgba(167,139,250,0.8)]" />
            <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
              AI Investigator Briefing
            </h3>
          </div>
          <span className="text-[9px] font-mono text-cyan-400 uppercase tracking-wider">
            SANDBOXED EXPLANATION
          </span>
        </div>

        <div ref={textRef} className="bg-[#030712] p-4 rounded-xl text-xs sm:text-sm text-gray-200 border border-indigo-500/20 leading-relaxed shadow-inner min-h-[140px] flex items-center">
          {explanation ? (
            typeof explanation === 'object' ? (
              <pre className="text-xs font-mono text-indigo-300 overflow-x-auto break-words max-w-full">
                {JSON.stringify(explanation, null, 2)}
              </pre>
            ) : (
              <p className="leading-relaxed font-sans">{explanation}</p>
            )
          ) : (
            <div className="text-center w-full py-4 text-gray-500 font-mono text-xs">
              Awaiting transaction analysis to generate contextual AI narrative explanation.
            </div>
          )}
        </div>
      </div>

      <div className="pt-3 border-t border-indigo-500/15">
        <p className="text-[9.5px] text-gray-500 italic border-l-2 border-indigo-500/40 pl-2.5 font-mono">
          <strong className="text-gray-400 font-semibold not-italic">SAFETY GUARDRAIL:</strong> AI-generated explanation is downstream of the authoritative risk engine and does not determine or alter the final decision.
        </p>
      </div>
    </div>
  );
}
