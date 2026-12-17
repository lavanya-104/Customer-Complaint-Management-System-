import React from 'react';
import {
  HelpCircle,
  Terminal,
  Cpu,
  Database,
  ExternalLink,
  Code,
  Sparkles,
  BookOpen,
  CheckCircle2
} from 'lucide-react';
import { APP_INFO } from '../utils/constants';

export default function HelpPage() {
  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header */}
      <div>
        <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
          Help & System Documentation
        </h2>
        <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
          Architecture overview, NLP model plug-in guidelines, and developer quickstart reference.
        </p>
      </div>

      {/* Quickstart Terminal Commands */}
      <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-4">
        <div className="flex items-center space-x-2.5 pb-3 border-b border-lavender/60">
          <Terminal className="w-5 h-5 text-forest" />
          <h3 className="font-display font-bold text-sm text-forest">
            Running Frontend & Backend Independently
          </h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="p-4 rounded-xl bg-forest text-white font-mono space-y-2">
            <span className="text-berry-200 font-bold block text-[11px] font-sans">
              1. Frontend (React + Vite)
            </span>
            <div className="text-gray-300">
              <p>cd ResolveAI/frontend</p>
              <p>npm install</p>
              <p className="text-emerald-400">npm run dev</p>
            </div>
            <p className="text-[10px] text-gray-400 font-sans pt-1">
              Runs at <span className="text-white">http://localhost:5173</span>
            </p>
          </div>

          <div className="p-4 rounded-xl bg-forest text-white font-mono space-y-2">
            <span className="text-emerald-400 font-bold block text-[11px] font-sans">
              2. Backend (FastAPI + SQLAlchemy)
            </span>
            <div className="text-gray-300">
              <p>cd ResolveAI/backend</p>
              <p>pip install -r requirements.txt</p>
              <p className="text-emerald-400">python -m app.main</p>
            </div>
            <p className="text-[10px] text-gray-400 font-sans pt-1">
              Runs at <span className="text-white">http://localhost:8000</span> (Swagger docs at <span className="text-white">/docs</span>)
            </p>
          </div>
        </div>
      </div>

      {/* How to Connect Your Trained NLP Model */}
      <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-4">
        <div className="flex items-center space-x-2.5 pb-3 border-b border-lavender/60">
          <Cpu className="w-5 h-5 text-berry" />
          <div>
            <h3 className="font-display font-bold text-sm text-forest">
              Connecting Your Trained NLP Model
            </h3>
            <p className="text-[11px] text-gray-400">
              Clean, modular service interface designed for seamless student/researcher model integration
            </p>
          </div>
        </div>

        <div className="space-y-3 text-xs text-gray-700 leading-relaxed">
          <p>
            ResolveAI frontend is already configured with a clean adapter inside{' '}
            <code className="px-1.5 py-0.5 rounded bg-bg-subtle text-berry font-mono text-[11px]">
              src/services/aiService.js
            </code>
            . When you deploy your trained model to the FastAPI backend or an external API, you don't have to redesign any UI components.
          </p>

          <div className="p-4 rounded-xl bg-bg-subtle/80 border border-lavender/60 font-mono text-[11px] space-y-2">
            <p className="text-gray-400 font-sans font-semibold">// Expected NLP Model API Response Contract (POST /api/ai/analyze):</p>
            <pre className="text-forest overflow-x-auto">
{`{
  "suggestedCategory": "Delivery",
  "sentiment": "Negative",
  "sentimentScore": -0.84,
  "predictedPriority": "High",
  "confidenceScore": 0.94,
  "extractedEntities": [
    { "text": "linen bedding set", "type": "PRODUCT" },
    { "text": "Chicago Hub", "type": "LOCATION" }
  ],
  "keywords": ["delayed delivery", "label created", "express refund"],
  "recommendedResolution": "Issue express reshipment and refund express fee.",
  "rootCauseCluster": "Carrier Sorting Latency",
  "summary": "Express order delayed 9 days due to pre-shipment bottleneck."
}`}
            </pre>
          </div>

          <div className="flex items-start space-x-2 text-[11px] text-gray-600 bg-emerald-50 p-3 rounded-xl border border-emerald-200">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
            <span>
              <strong>Confidence Score Safety Rule:</strong> AI predictions and confidence scores are computed via the ResolveAI NLP inference pipeline.
            </span>
          </div>
        </div>
      </div>

      {/* Architecture & Monorepo Layout */}
      <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-3 text-xs">
        <div className="flex items-center space-x-2.5 pb-2 border-b border-lavender/60">
          <BookOpen className="w-5 h-5 text-forest" />
          <h3 className="font-display font-bold text-sm text-forest">
            Goodspace Ecosystem Monorepo Layout
          </h3>
        </div>

        <p className="text-gray-600 leading-relaxed">
          The project is structured according to enterprise monorepo standards. The customer-facing e-commerce storefront lives in <code className="font-mono text-berry font-bold">GoodSpace/</code>, and this administrative complaint intelligence platform lives in <code className="font-mono text-berry font-bold">ResolveAI/</code>. Shared contracts and data types can be maintained in <code className="font-mono text-berry font-bold">shared/</code>.
        </p>
      </div>
    </div>
  );
}
