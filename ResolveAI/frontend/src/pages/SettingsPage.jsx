import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import Button from '../components/common/Button';
import {
  Sliders,
  Database,
  Cpu,
  Bell,
  Users,
  Palette,
  CheckCircle2,
  Shield,
  Save
} from 'lucide-react';

export default function SettingsPage() {
  const { isDemoMode, setIsDemoMode, backendConnected } = useApp();
  const { user } = useAuth();

  const [confidenceThreshold, setConfidenceThreshold] = useState(85);
  const [autoDispatchHighPriority, setAutoDispatchHighPriority] = useState(true);
  const [emailAlerts, setEmailAlerts] = useState(true);
  const [slackWebhook, setSlackWebhook] = useState('https://hooks.slack.com/services/T00/B00/XXXX');
  const [savedSuccess, setSavedSuccess] = useState(false);

  const handleSave = (e) => {
    e.preventDefault();
    setSavedSuccess(true);
    setTimeout(() => setSavedSuccess(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header */}
      <div>
        <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
          Platform Configuration & AI Parameters
        </h2>
        <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
          Tune automated NLP confidence thresholds, database connectivity, and administrative alerts.
        </p>
      </div>

      {savedSuccess && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold flex items-center space-x-2 animate-in fade-in">
          <CheckCircle2 className="w-4 h-4 text-emerald-600" />
          <span>Configuration parameters updated and stored in memory.</span>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* Section 1: AI Triage Engine Settings */}
        <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-4">
          <div className="flex items-center space-x-2.5 pb-3 border-b border-lavender/60">
            <Cpu className="w-5 h-5 text-berry" />
            <div>
              <h3 className="font-display font-bold text-sm text-forest">
                AI NLP Confidence & Auto-Triage Parameters
              </h3>
              <p className="text-[11px] text-gray-400">
                Control the threshold required for automated category and priority routing
              </p>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-xs font-semibold text-gray-700 mb-1">
                <span>Minimum Confidence Score for Automated Categorization</span>
                <span className="font-mono text-berry font-bold">{confidenceThreshold}%</span>
              </div>
              <input
                type="range"
                min="50"
                max="98"
                value={confidenceThreshold}
                onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
                className="w-full accent-berry cursor-pointer"
              />
              <p className="text-[11px] text-gray-400 mt-1">
                Predictions below {confidenceThreshold}% will be marked as "Pending Review" and routed to triage queue.
              </p>
            </div>

            <div className="flex items-center justify-between p-3.5 rounded-xl bg-bg-subtle/80 border border-lavender/60 text-xs">
              <div>
                <span className="font-bold text-forest block">Auto-Escalate High-Priority SLA Cases</span>
                <span className="text-gray-500 text-[11px]">
                  Instantly ping senior complaint officer when urgent payment duplicate or high-risk defect is predicted.
                </span>
              </div>
              <input
                type="checkbox"
                checked={autoDispatchHighPriority}
                onChange={(e) => setAutoDispatchHighPriority(e.target.checked)}
                className="w-4 h-4 accent-berry rounded cursor-pointer"
              />
            </div>
          </div>
        </div>

        {/* Section 2: Environment & Backend Integration */}
        <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-4">
          <div className="flex items-center space-x-2.5 pb-3 border-b border-lavender/60">
            <Database className="w-5 h-5 text-forest" />
            <div>
              <h3 className="font-display font-bold text-sm text-forest">
                Backend API & PostgreSQL Service
              </h3>
              <p className="text-[11px] text-gray-400">
                Connection status with the ResolveAI FastAPI microservice
              </p>
            </div>
          </div>

          <div className="space-y-3 text-xs">
            <div className="flex items-center justify-between p-3.5 rounded-xl bg-bg-subtle/80 border border-lavender/60">
              <div>
                <span className="font-semibold text-forest block">Service Status</span>
                <span className="text-gray-500 text-[11px]">
                  {backendConnected
                    ? 'Connected to FastAPI backend'
                    : 'FastAPI microservice unreachable'}
                </span>
              </div>
              <span
                className={`px-3 py-1.5 rounded-xl font-bold text-xs border flex items-center space-x-1.5 ${
                  backendConnected
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                    : 'bg-gray-100 text-gray-700 border-gray-300'
                }`}
              >
                <span className={`w-2 h-2 rounded-full ${backendConnected ? 'bg-emerald-500 animate-pulse' : 'bg-gray-400'}`}></span>
                <span>{backendConnected ? 'Online (Active)' : 'Standby'}</span>
              </span>
            </div>

            <div>
              <label className="block font-semibold text-gray-700 mb-1">
                FastAPI Base URL
              </label>
              <input
                type="text"
                readOnly
                value={
                  import.meta.env.VITE_API_BASE_URL ||
                  (import.meta.env.PROD ? `${window.location.origin}/api` : 'http://localhost:8000/api')
                }
                className="w-full px-3 py-2 rounded-xl bg-gray-50 border border-lavender text-gray-600 font-mono text-xs"
              />
            </div>
          </div>
        </div>

        {/* Section 3: Brand Identity Tokens */}
        <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-4">
          <div className="flex items-center space-x-2.5 pb-3 border-b border-lavender/60">
            <Palette className="w-5 h-5 text-mauve" />
            <div>
              <h3 className="font-display font-bold text-sm text-forest">
                Brand Palette Verification
              </h3>
              <p className="text-[11px] text-gray-400">
                Official GoodSpace Ecosystem & ResolveAI color tokens
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div className="p-3 rounded-xl border border-lavender flex items-center space-x-2">
              <span className="w-6 h-6 rounded-lg bg-[#A04668] shrink-0 border" />
              <div>
                <span className="font-bold block">Primary Berry</span>
                <span className="font-mono text-[10px] text-gray-500">#A04668</span>
              </div>
            </div>

            <div className="p-3 rounded-xl border border-lavender flex items-center space-x-2">
              <span className="w-6 h-6 rounded-lg bg-[#AB4967] shrink-0 border" />
              <div>
                <span className="font-bold block">Accent Berry</span>
                <span className="font-mono text-[10px] text-gray-500">#AB4967</span>
              </div>
            </div>

            <div className="p-3 rounded-xl border border-lavender flex items-center space-x-2">
              <span className="w-6 h-6 rounded-lg bg-[#0C1713] shrink-0 border" />
              <div>
                <span className="font-bold block">Dark Forest</span>
                <span className="font-mono text-[10px] text-gray-500">#0C1713</span>
              </div>
            </div>

            <div className="p-3 rounded-xl border border-lavender flex items-center space-x-2">
              <span className="w-6 h-6 rounded-lg bg-[#F8F6F8] shrink-0 border" />
              <div>
                <span className="font-bold block">Primary Bg</span>
                <span className="font-mono text-[10px] text-gray-500">#F8F6F8</span>
              </div>
            </div>
          </div>
        </div>

        {/* Save button */}
        <div className="flex justify-end">
          <Button type="submit" variant="primary" icon={Save}>
            Save Preferences
          </Button>
        </div>
      </form>
    </div>
  );
}
