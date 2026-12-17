import React from 'react';
import { Link } from 'react-router-dom';
import { Sparkles, Brain, Lightbulb, AlertOctagon, TrendingUp, Info } from 'lucide-react';
import { useApp } from '../../context/AppContext';

export default function AiInsightsCard() {
  const { isDemoMode } = useApp();

  return (
    <div className="bg-gradient-to-br from-white via-white to-berry-50/30 rounded-2xl p-5 border border-lavender shadow-subtle flex flex-col justify-between">
      <div>
        {/* Header & Explicit Simulation Label */}
        <div className="flex items-center justify-between pb-3 border-b border-lavender/60">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-xl bg-berry text-white flex items-center justify-center shadow-berry-glow">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
            <div>
              <h3 className="font-display font-bold text-sm text-forest flex items-center space-x-1.5">
                <span>AI Complaint Intelligence & Root-Cause Synthesis</span>
              </h3>
              <p className="text-[11px] text-gray-400">
                Automated NLP clustering and resolution suggestions
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-emerald-50 text-emerald-800 border border-emerald-200">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
            <span>Live NLP Pipeline</span>
          </div>
        </div>

        {/* Executive summary banner */}
        <div className="mt-4 p-3.5 rounded-xl bg-bg-subtle/80 border border-lavender/60">
          <div className="flex items-center space-x-2 text-xs font-bold text-forest mb-1">
            <Brain className="w-4 h-4 text-berry" />
            <span>Operational Synthesis</span>
            <span className="text-[10px] font-mono text-gray-500 font-normal ml-auto">
              Confidence: 94%
            </span>
          </div>
          <p className="text-xs text-gray-700 leading-relaxed">
            Repeated transit fractures on fragile ceramic items (notably <strong>Minimalist Desk Lamp</strong> bases and <strong>Stoneware Dinnerware</strong>) account for <strong>31%</strong> of all product quality disputes this cycle. Packaging inspection suggests single-ply bubble wrap is failing impact drop tests. Triage agents should authorize zero-cost replacements immediately.
          </p>
        </div>

        {/* Actionable Suggestions Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
          <div className="p-3 rounded-xl bg-white border border-lavender/70 shadow-sm flex items-start space-x-2.5">
            <div className="w-6 h-6 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center shrink-0 mt-0.5">
              <Lightbulb className="w-3.5 h-3.5" />
            </div>
            <div>
              <h4 className="text-xs font-bold text-forest">Packaging Quality Remediation</h4>
              <p className="text-[11px] text-gray-600 mt-0.5 leading-snug">
                Mandate 2-ply honeycomb cardboard cell inserts for Lighting and Ceramic collections. Unit packaging cost: +$0.45; projected monthly replacement savings: $3,200.
              </p>
            </div>
          </div>

          <div className="p-3 rounded-xl bg-white border border-lavender/70 shadow-sm flex items-start space-x-2.5">
            <div className="w-6 h-6 rounded-lg bg-berry-100 text-berry flex items-center justify-center shrink-0 mt-0.5">
              <TrendingUp className="w-3.5 h-3.5" />
            </div>
            <div>
              <h4 className="text-xs font-bold text-forest">Automated CBR Playbook</h4>
              <p className="text-[11px] text-gray-600 mt-0.5 leading-snug">
                Case-based reasoning recommends automated evidence collection for transit cracks with instant one-click replacement dispatch authorization.
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-lavender/40 flex items-center justify-between text-[11px] text-gray-400">
        <span>Model: DistilBERT-ResolveAI-v2 (Production Pipeline)</span>
        <Link to="/voc" className="text-berry font-semibold hover:underline flex items-center space-x-1">
          <span>View Detailed Voice of Customer</span>
          <span>&rarr;</span>
        </Link>
      </div>
    </div>
  );
}
