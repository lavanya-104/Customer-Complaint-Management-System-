import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { analyticsService } from '../services/analyticsService';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import {
  Sparkles,
  Brain,
  MessageSquareHeart,
  TrendingUp,
  AlertTriangle,
  Lightbulb,
  Tag,
  Info,
  Layers,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react';

export default function VoiceOfCustomerPage() {
  const { isDemoMode } = useApp();

  const [vocData, setVocData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedKeyword, setSelectedKeyword] = useState(null);

  const loadVoC = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await analyticsService.getVoCData(isDemoMode);
      setVocData(res.data);
    } catch (err) {
      setError(err.message || 'Failed to generate Voice of Customer synthesis.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadVoC();
  }, [isDemoMode]);

  if (loading && !vocData) {
    return (
      <div className="py-24">
        <LoadingSpinner message="Clustering sentiment signals & parsing Voice of Customer NLP..." size="lg" />
      </div>
    );
  }

  if (error && !vocData) {
    return (
      <ErrorAlert
        title="VoC Engine Error"
        message={error}
        onRetry={loadVoC}
      />
    );
  }

  const safeVoc = vocData || {};
  const sentimentSnapshot = safeVoc.sentimentSnapshot || {
    netSentimentScore: -0.34,
    sentimentTrend: '+0.08 over past 7 days',
    positiveRatio: 18.3,
    neutralRatio: 33.8,
    negativeRatio: 47.9
  };
  const frequentKeywords = safeVoc.frequentKeywords || [];
  const trendingTopics = safeVoc.trendingTopics || [];
  const dissatisfactionPatterns = safeVoc.dissatisfactionPatterns || [];
  const aiExecutiveSummary = safeVoc.aiExecutiveSummary || {
    headline: 'Logistics SLA friction and transit packaging drive 57% of customer escalations.',
    synthesis: 'Customer sentiment is heavily polarized around fulfillment reliability and transit fractures on fragile ceramics. Resolving logistics handling and checkout idempotency will resolve 52% of tier-1 support tickets.',
    confidenceScore: 0.94,
    clusterCount: 4,
    analyzedDocumentsCount: 142
  };
  const modelDescriptor = safeVoc.modelDescriptor || 'ResolveAI VoC Extraction Pipeline';

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <div className="flex items-center space-x-2">
            <h2 className="text-xl sm:text-2xl font-display font-bold text-forest">
              Voice of Customer (VoC) Intelligence
            </h2>
            <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-berry-50 text-berry border border-berry-200">
              NLP Synthesis
            </span>
          </div>
          <p className="text-xs sm:text-sm text-gray-500 mt-0.5">
            Transforming unstructured customer complaints into root-cause diagnostics and operational playbooks.
          </p>
        </div>

        {/* Live NLP Model Badge */}
        <div className="flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs font-semibold">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span>Live NLP Model Inference</span>
        </div>
      </div>

      {/* AI Executive Problem Summary Banner */}
      <div className="rounded-3xl p-6 bg-gradient-to-br from-forest via-forest to-forest-surface text-white shadow-xl border border-forest-border relative overflow-hidden">
        <div className="absolute right-0 top-0 w-96 h-96 bg-berry/10 rounded-full blur-3xl pointer-events-none" />

        <div className="relative z-10 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2 text-berry-200 text-xs font-bold uppercase tracking-wider">
              <Sparkles className="w-4 h-4 text-berry-accent" />
              <span>AI Executive Synthesis & Diagnosis</span>
            </div>
            <span className="text-xs font-mono text-gray-400">
              Analyzed {aiExecutiveSummary.analyzedDocumentsCount || 142} cases &bull; {Math.round((aiExecutiveSummary.confidenceScore || 0.94) * 100)}% Confidence
            </span>
          </div>

          <h3 className="text-lg sm:text-xl font-display font-bold text-white leading-tight">
            "{aiExecutiveSummary.headline || 'Systemic Customer Sentiment Synthesis'}"
          </h3>

          <p className="text-xs sm:text-sm text-gray-300 leading-relaxed max-w-4xl font-normal">
            {aiExecutiveSummary.synthesis || 'Processing multi-modal complaint clusters.'}
          </p>

          <div className="pt-2 flex flex-wrap items-center gap-4 text-xs text-gray-400">
            <span>Model: {modelDescriptor}</span>
            <span>&bull;</span>
            <span>Identified {aiExecutiveSummary.clusterCount || 4} Problem Clusters</span>
            <span>&bull;</span>
            <span className="text-berry-200">Recommendation: Deploy Idempotency Fix + Midwest Carrier SLA buffer</span>
          </div>
        </div>
      </div>

      {/* Sentiment Snapshot & Keywords Cloud Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sentiment Snapshot Card */}
        <div className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col justify-between">
          <div>
            <h3 className="font-display font-bold text-base text-forest mb-1">
              Customer Sentiment Index
            </h3>
            <p className="text-xs text-gray-400 mb-4">
              Composite score from NLP polarity analysis
            </p>

            <div className="p-4 rounded-xl bg-bg-subtle/80 border border-lavender/60 text-center mb-4">
              <span className="text-xs font-semibold uppercase text-gray-400 block">
                Net Sentiment Score
              </span>
              <span className="text-3xl font-display font-bold text-forest block my-1">
                {sentimentSnapshot.netSentimentScore}
              </span>
              <span className="text-xs text-emerald-600 font-semibold inline-flex items-center">
                <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" />
                {sentimentSnapshot.sentimentTrend}
              </span>
            </div>

            <div className="space-y-2 text-xs">
              <div className="flex justify-between font-medium">
                <span className="text-gray-600">Negative Sentiment:</span>
                <span className="font-bold text-rose-600">{sentimentSnapshot.negativeRatio}%</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-2 overflow-hidden">
                <div className="bg-rose-500 h-2 rounded-full" style={{ width: `${sentimentSnapshot.negativeRatio}%` }} />
              </div>

              <div className="flex justify-between font-medium pt-1">
                <span className="text-gray-600">Neutral Sentiment:</span>
                <span className="font-bold text-gray-700">{sentimentSnapshot.neutralRatio}%</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-2 overflow-hidden">
                <div className="bg-gray-400 h-2 rounded-full" style={{ width: `${sentimentSnapshot.neutralRatio}%` }} />
              </div>

              <div className="flex justify-between font-medium pt-1">
                <span className="text-gray-600">Positive Sentiment:</span>
                <span className="font-bold text-emerald-600">{sentimentSnapshot.positiveRatio}%</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-2 overflow-hidden">
                <div className="bg-emerald-500 h-2 rounded-full" style={{ width: `${sentimentSnapshot.positiveRatio}%` }} />
              </div>
            </div>
          </div>
        </div>

        {/* Frequent Keywords & Semantic Cloud */}
        <div className="lg:col-span-2 bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <div>
                <h3 className="font-display font-bold text-base text-forest">
                  Frequently Occurring Keywords & Phrases
                </h3>
                <p className="text-xs text-gray-400">
                  Extracted customer complaints vocabularies weighted by frequency & sentiment
                </p>
              </div>
              <span className="text-xs text-gray-400">Click a keyword to inspect</span>
            </div>

            <div className="flex flex-wrap gap-2.5 pt-3">
              {frequentKeywords.map((kw, i) => {
                const isNegative = kw.sentiment === 'negative';
                const isPositive = kw.sentiment === 'positive';
                const isSelected = selectedKeyword?.text === kw.text;

                const bgClasses = isSelected
                  ? 'bg-berry text-white ring-2 ring-berry ring-offset-1'
                  : isNegative
                  ? 'bg-rose-50 hover:bg-rose-100 text-rose-800 border-rose-200'
                  : isPositive
                  ? 'bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border-emerald-200'
                  : 'bg-gray-100 hover:bg-gray-200 text-gray-800 border-gray-200';

                return (
                  <button
                    key={i}
                    onClick={() => setSelectedKeyword(kw)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all duration-150 inline-flex items-center space-x-1.5 ${bgClasses}`}
                  >
                    <span>#{kw.text}</span>
                    <span className="text-[10px] opacity-75 font-mono">({kw.weight})</span>
                  </button>
                );
              })}
            </div>
          </div>

          {selectedKeyword && (
            <div className="mt-4 p-3 rounded-xl bg-bg-subtle border border-lavender flex items-center justify-between text-xs animate-in fade-in">
              <div>
                <span className="font-bold text-forest">#{selectedKeyword.text}</span>
                <span className="text-gray-500 ml-2">Appeared {selectedKeyword.weight} times in category: <strong>{selectedKeyword.category}</strong></span>
              </div>
              <button
                onClick={() => setSelectedKeyword(null)}
                className="text-gray-400 hover:text-gray-700 text-xs"
              >
                Clear
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Trending Topics Grid */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="font-display font-bold text-base text-forest">
            Trending Complaint Topics & Affected Products
          </h3>
          <span className="text-xs text-gray-400">Ranked by rate of acceleration over 7 days</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {trendingTopics.map((topic) => {
            const urgencyStyle =
              topic.urgency === 'Urgent'
                ? 'bg-rose-50 text-rose-700 border-rose-200'
                : topic.urgency === 'High'
                ? 'bg-orange-50 text-orange-700 border-orange-200'
                : 'bg-amber-50 text-amber-700 border-amber-200';

            return (
              <div
                key={topic.id}
                className="bg-white rounded-2xl p-5 border border-lavender/60 shadow-subtle hover:shadow-card transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400">
                        {topic.primaryCategory}
                      </span>
                      <h4 className="font-display font-bold text-sm text-forest mt-0.5">
                        {topic.topic}
                      </h4>
                    </div>

                    <div className="flex items-center space-x-1.5">
                      <span className="text-xs font-bold text-rose-600 bg-rose-50 px-2 py-0.5 rounded-md">
                        {topic.changePercent}
                      </span>
                      <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${urgencyStyle}`}>
                        {topic.urgency}
                      </span>
                    </div>
                  </div>

                  <p className="text-xs text-gray-600 leading-relaxed mb-2.5">
                    {topic.summary}
                  </p>

                  {topic.representativeQuote && (
                    <div className="p-2.5 rounded-xl bg-bg-subtle/80 border border-lavender/50 text-[11px] text-gray-700 italic mb-3">
                      <span className="font-semibold text-forest not-italic">Representative Signal: </span>
                      "{topic.representativeQuote}"
                    </div>
                  )}

                  {topic.affectedCollections && (
                    <div className="flex flex-wrap items-center gap-1.5 mb-2">
                      <span className="text-[10px] font-bold uppercase text-gray-400">Collections:</span>
                      {(topic.affectedCollections || []).map((col) => (
                        <span key={col} className="text-[10px] font-semibold px-2 py-0.5 rounded-md bg-berry-50 text-berry border border-berry-200">
                          {col}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="pt-3 border-t border-lavender/40 flex items-center justify-between text-xs">
                  <div className="flex items-center space-x-1 text-gray-500">
                    <span className="text-[11px] font-medium">Impacted SKUs:</span>
                    <span className="font-semibold text-gray-800 truncate max-w-[200px]">
                      {(topic.impactedSKUs || []).join(', ') || 'Storewide'}
                    </span>
                  </div>
                  <span className="text-gray-400 text-[11px] font-mono">
                    {topic.mentions} cases logged
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Customer Dissatisfaction Patterns */}
      <div className="bg-white rounded-2xl p-6 border border-lavender/60 shadow-subtle space-y-4">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 rounded-xl bg-berry-50 text-berry flex items-center justify-center">
            <Lightbulb className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-display font-bold text-base text-forest">
              Systemic Dissatisfaction Patterns & Recommended Interventions
            </h3>
            <p className="text-xs text-gray-400">
              Correlated root causes and high-leverage product/operations improvements
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
          {dissatisfactionPatterns.map((pat, idx) => (
            <div key={idx} className="p-4 rounded-xl bg-bg-subtle/70 border border-lavender/60 space-y-2.5 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between">
                  <h4 className="font-bold text-xs text-forest">{pat.driver}</h4>
                  <span className="text-[10px] font-bold text-rose-600 bg-rose-50 px-1.5 py-0.5 rounded">
                    {pat.complaintShare}
                  </span>
                </div>

                <div className="mt-2 text-xs">
                  <span className="text-[10px] font-semibold uppercase text-gray-400 block mb-0.5">
                    Friction Trigger:
                  </span>
                  <p className="text-gray-700 leading-relaxed">{pat.frictionPoint}</p>
                </div>
              </div>

              <div className="pt-2 border-t border-lavender/60 text-xs">
                <span className="text-[10px] font-semibold uppercase text-emerald-800 block mb-0.5">
                  Recommended Action:
                </span>
                <p className="text-emerald-900 font-medium leading-relaxed bg-emerald-50 p-2 rounded-lg border border-emerald-200">
                  {pat.recommendedAction}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
