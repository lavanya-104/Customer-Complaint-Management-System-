import React, { useState } from 'react';
import { X, Sparkles, AlertCircle, CheckCircle2 } from 'lucide-react';
import Button from '../common/Button';
import { COMPLAINT_CATEGORIES, COMPLAINT_PRIORITIES, SENTIMENTS } from '../../utils/constants';
import { aiService } from '../../services/aiService';
import { complaintsService } from '../../services/complaintsService';
import { useApp } from '../../context/AppContext';

export default function NewComplaintModal({ isOpen, onClose, onCreated }) {
  const { isDemoMode, refreshData } = useApp();

  const [customerName, setCustomerName] = useState('');
  const [customerEmail, setCustomerEmail] = useState('');
  const [complaintText, setComplaintText] = useState('');
  const [category, setCategory] = useState('Delivery');
  const [priority, setPriority] = useState('Medium');
  const [sentiment, setSentiment] = useState('Neutral');

  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [aiSuggestions, setAiSuggestions] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  if (!isOpen) return null;

  const handleAiPreTriage = async () => {
    if (!complaintText.trim() || complaintText.length < 10) {
      setError('Please provide at least 10 characters of complaint text for AI pre-triage.');
      return;
    }
    setError('');
    setIsAnalyzing(true);
    try {
      const result = await aiService.analyzeComplaint(complaintText, isDemoMode);
      setAiSuggestions(result);
      if (result.suggestedCategory && COMPLAINT_CATEGORIES.includes(result.suggestedCategory)) {
        setCategory(result.suggestedCategory);
      }
      if (result.predictedPriority && COMPLAINT_PRIORITIES.includes(result.predictedPriority)) {
        setPriority(result.predictedPriority);
      }
      if (result.sentiment && SENTIMENTS.includes(result.sentiment)) {
        setSentiment(result.sentiment);
      }
    } catch {
      setError('AI pre-triage encountered an issue. You can still assign categories manually.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!customerName.trim() || !complaintText.trim()) {
      setError('Customer name and complaint description are required.');
      return;
    }

    setIsSubmitting(true);
    setError('');

    try {
      await complaintsService.createComplaint(
        {
          customerName,
          customerEmail: customerEmail || 'customer@example.com',
          complaintText,
          category,
          priority,
          sentiment,
        },
        isDemoMode
      );

      refreshData();
      if (onCreated) onCreated();
      onClose();
    } catch (err) {
      setError(err.message || 'Failed to submit complaint.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="bg-white rounded-3xl shadow-2xl border border-lavender w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="p-6 border-b border-lavender flex items-center justify-between bg-bg-subtle/50">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-berry">
              Inbound Case Intake
            </span>
            <h2 className="text-lg font-bold text-forest">Log New Customer Complaint</h2>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-xl text-gray-400 hover:text-forest hover:bg-lavender-light transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="p-6 space-y-5">
          {error && (
            <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center space-x-2">
              <AlertCircle className="w-4 h-4 shrink-0 text-rose-600" />
              <span>{error}</span>
            </div>
          )}

          {/* Customer info */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Customer Name *
              </label>
              <input
                type="text"
                required
                placeholder="e.g. Rachel Adams"
                value={customerName}
                onChange={(e) => setCustomerName(e.target.value)}
                className="w-full px-3.5 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 text-gray-900"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Customer Email
              </label>
              <input
                type="email"
                placeholder="rachel.adams@example.com"
                value={customerEmail}
                onChange={(e) => setCustomerEmail(e.target.value)}
                className="w-full px-3.5 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 text-gray-900"
              />
            </div>
          </div>

          {/* Complaint Text */}
          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="block text-xs font-semibold text-gray-700">
                Customer Complaint Narrative *
              </label>
              <button
                type="button"
                onClick={handleAiPreTriage}
                disabled={isAnalyzing || !complaintText.trim()}
                className="inline-flex items-center space-x-1 text-[11px] font-semibold text-berry hover:text-berry-700 disabled:opacity-50"
              >
                <Sparkles className="w-3.5 h-3.5" />
                <span>{isAnalyzing ? 'Analyzing NLP...' : 'AI Auto-Detect & Triage'}</span>
              </button>
            </div>
            <textarea
              rows={4}
              required
              placeholder="Describe the complaint in full detail (e.g., 'Order delayed 6 days, damaged outer packaging, requesting urgent replacement...')"
              value={complaintText}
              onChange={(e) => setComplaintText(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 text-gray-900 leading-relaxed"
            />
          </div>

          {/* AI Pre-Triage Suggestion Box */}
          {aiSuggestions && (
            <div className="p-3.5 rounded-xl bg-berry-50/60 border border-berry-200 text-xs space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-berry flex items-center space-x-1.5">
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>AI Pre-Triage Recommendation ({aiSuggestions.isSimulated ? 'Simulated Model' : 'Live NLP'})</span>
                </span>
                <span className="text-[10px] text-gray-500 font-mono">
                  Confidence: {Math.round((aiSuggestions.confidenceScore || 0.85) * 100)}%
                </span>
              </div>
              <p className="text-gray-700 text-[11px] italic">
                "{aiSuggestions.recommendedResolution || aiSuggestions.summary}"
              </p>
            </div>
          )}

          {/* Triage Selectors */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Category
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-3 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-gray-800"
              >
                {COMPLAINT_CATEGORIES.map(cat => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Priority
              </label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
                className="w-full px-3 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-gray-800"
              >
                {COMPLAINT_PRIORITIES.map(p => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Sentiment
              </label>
              <select
                value={sentiment}
                onChange={(e) => setSentiment(e.target.value)}
                className="w-full px-3 py-2 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none text-gray-800"
              >
                {SENTIMENTS.map(s => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Actions */}
          <div className="pt-4 border-t border-lavender flex items-center justify-end space-x-3">
            <Button variant="outline" size="sm" onClick={onClose} disabled={isSubmitting}>
              Cancel
            </Button>
            <Button
              type="submit"
              variant="primary"
              size="sm"
              loading={isSubmitting}
              icon={CheckCircle2}
            >
              Submit & Dispatch
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
