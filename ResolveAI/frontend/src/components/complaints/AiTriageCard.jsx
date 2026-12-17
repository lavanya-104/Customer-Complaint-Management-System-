import React from 'react';
import { Sparkles, Brain, CheckCircle, Tag, Link2, ShieldAlert, FileText, Info } from 'lucide-react';

export default function AiTriageCard({ aiTriage, onApplyRecommendation }) {
  if (!aiTriage) {
    return (
      <div className="p-4 rounded-xl bg-bg-subtle text-gray-500 text-xs italic text-center">
        No NLP intelligence analysis available for this complaint yet.
      </div>
    );
  }

  // Safely extract string / number primitives
  const rawConfidence = aiTriage.confidenceScore ?? aiTriage.confidence_score ?? 0.88;
  const confidenceScore = typeof rawConfidence === 'number' ? rawConfidence : parseFloat(rawConfidence) || 0.88;
  const confidencePercent = Math.round(confidenceScore * 100);

  const rawSummary = aiTriage.summary || aiTriage.complaint_summary || '';
  const summary = typeof rawSummary === 'object' && rawSummary !== null
    ? (rawSummary.text || rawSummary.summary || JSON.stringify(rawSummary))
    : String(rawSummary);

  const rawRec = aiTriage.recommendedResolution || aiTriage.recommended_resolution || '';
  const recommendedResolution = typeof rawRec === 'object' && rawRec !== null
    ? (rawRec.resolution || rawRec.recommendation || rawRec.statement || JSON.stringify(rawRec))
    : String(rawRec);

  const rawRootCause = aiTriage.rootCauseCluster || aiTriage.root_cause_cluster || 'Operational Inquiry';
  const rootCauseCluster = typeof rawRootCause === 'object' && rawRootCause !== null
    ? (rawRootCause.name || rawRootCause.cluster || JSON.stringify(rawRootCause))
    : String(rawRootCause);

  const rawCat = aiTriage.suggestedCategory || aiTriage.suggested_category || 'Customer Support';
  const suggestedCategory = typeof rawCat === 'object' && rawCat !== null
    ? (rawCat.category || rawCat.name || JSON.stringify(rawCat))
    : String(rawCat);

  const rawPriority = aiTriage.predictedPriority || aiTriage.predicted_priority || 'Medium';
  const predictedPriority = typeof rawPriority === 'object' && rawPriority !== null
    ? (rawPriority.priority || rawPriority.name || JSON.stringify(rawPriority))
    : String(rawPriority);

  const rawEntities = aiTriage.extractedEntities || aiTriage.extracted_entities;
  const extractedEntities = Array.isArray(rawEntities) ? rawEntities : [];

  const rawKeywords = aiTriage.keywords;
  const keywords = Array.isArray(rawKeywords) ? rawKeywords : [];

  const rawSimilar = aiTriage.similarComplaints || aiTriage.similar_complaints || aiTriage.similar_cases;
  const similarComplaints = Array.isArray(rawSimilar) ? rawSimilar : [];

  return (
    <div className="rounded-2xl border border-berry-200 bg-gradient-to-br from-berry-50/40 via-white to-bg-subtle/50 p-4 space-y-4">
      {/* Top Header */}
      <div className="flex items-center justify-between pb-3 border-b border-berry-100">
        <div className="flex items-center space-x-2">
          <div className="w-7 h-7 rounded-lg bg-berry text-white flex items-center justify-center shadow-berry-glow">
            <Sparkles className="w-3.5 h-3.5" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-forest">AI Complaint Intelligence</h4>
            <span className="text-[10px] text-gray-400">
              Automated NLP Triage & Diagnostic Extraction
            </span>
          </div>
        </div>

        <div className="flex items-center space-x-1.5">
          <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200 flex items-center space-x-1">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
            <span>NLP Triage</span>
          </span>
          <span className="text-[11px] font-mono font-bold text-forest px-2 py-0.5 rounded-md bg-white border border-lavender">
            {confidencePercent}% Conf.
          </span>
        </div>
      </div>

      {/* AI Summary */}
      {summary && (
        <div className="p-3 rounded-xl bg-white/90 border border-lavender/60 shadow-subtle">
          <div className="flex items-center space-x-1.5 text-xs font-semibold text-gray-700 mb-1">
            <FileText className="w-3.5 h-3.5 text-berry" />
            <span>AI Executive Summary</span>
          </div>
          <p className="text-xs text-gray-600 leading-relaxed italic">
            "{summary}"
          </p>
        </div>
      )}

      {/* Recommended Resolution */}
      {recommendedResolution && (
        <div className="p-3.5 rounded-xl bg-emerald-50/80 border border-emerald-200">
          <div className="flex items-center justify-between mb-1">
            <div className="flex items-center space-x-1.5 text-xs font-bold text-emerald-900">
              <CheckCircle className="w-3.5 h-3.5 text-emerald-600" />
              <span>Recommended Resolution Playbook</span>
            </div>
            {onApplyRecommendation && (
              <button
                onClick={() => onApplyRecommendation(recommendedResolution)}
                className="text-[10px] font-bold text-emerald-800 hover:underline bg-emerald-100/80 px-2 py-0.5 rounded-md"
              >
                Use Suggestion
              </button>
            )}
          </div>
          <p className="text-xs text-emerald-800 leading-relaxed">
            {recommendedResolution}
          </p>
        </div>
      )}

      {/* Root cause and predictions grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
        <div className="p-2.5 rounded-xl bg-white border border-lavender/60">
          <span className="text-[10px] font-semibold uppercase text-gray-400 block mb-0.5">
            Root Cause Cluster
          </span>
          <span className="font-semibold text-gray-800 flex items-center space-x-1">
            <ShieldAlert className="w-3.5 h-3.5 text-amber-500 shrink-0" />
            <span>{rootCauseCluster}</span>
          </span>
        </div>

        <div className="p-2.5 rounded-xl bg-white border border-lavender/60">
          <span className="text-[10px] font-semibold uppercase text-gray-400 block mb-0.5">
            Predicted Classification
          </span>
          <span className="font-semibold text-gray-800">
            {suggestedCategory} &bull; {predictedPriority} Priority
          </span>
        </div>
      </div>

      {/* Extracted Entities & Keywords */}
      {(extractedEntities.length > 0 || keywords.length > 0) && (
        <div>
          <span className="text-[10px] font-semibold uppercase text-gray-400 block mb-1.5">
            Extracted Entities & Keywords
          </span>
          <div className="flex flex-wrap gap-1.5">
            {extractedEntities.map((ent, idx) => {
              const entText = typeof ent === 'object' && ent !== null
                ? (ent.text || ent.name || ent.entity || ent.value || JSON.stringify(ent))
                : String(ent);
              const entType = typeof ent === 'object' && ent !== null ? ent.type : null;
              return (
                <span
                  key={idx}
                  className="inline-flex items-center text-[11px] px-2 py-0.5 rounded-md bg-berry-50 text-berry-800 border border-berry-200"
                >
                  <Tag className="w-3 h-3 mr-1 text-berry" />
                  {entText}
                  {entType && (
                    <span className="ml-1 text-[9px] opacity-70 uppercase font-mono">({entType})</span>
                  )}
                </span>
              );
            })}

            {keywords.map((kw, idx) => {
              const kwText = typeof kw === 'object' && kw !== null
                ? (kw.keyword || kw.text || JSON.stringify(kw))
                : String(kw);
              return (
                <span
                  key={`kw-${idx}`}
                  className="inline-flex items-center text-[11px] px-2 py-0.5 rounded-md bg-gray-100 text-gray-700 border border-gray-200"
                >
                  #{kwText}
                </span>
              );
            })}
          </div>
        </div>
      )}

      {/* Similar Complaints */}
      {similarComplaints.length > 0 && (
        <div className="pt-2 border-t border-berry-100">
          <span className="text-[10px] font-semibold uppercase text-gray-400 block mb-1">
            Historical Similar Incidents
          </span>
          <div className="flex flex-wrap items-center gap-2">
            {similarComplaints.map((sim, idx) => {
              const simId = typeof sim === 'object' && sim !== null
                ? (sim.id || sim.complaint_id || sim.case_id || JSON.stringify(sim))
                : String(sim);
              return (
                <span
                  key={idx}
                  className="inline-flex items-center space-x-1 text-xs font-mono font-medium text-forest hover:text-berry bg-white px-2.5 py-1 rounded-lg border border-lavender shadow-xs cursor-pointer"
                >
                  <Link2 className="w-3 h-3 text-gray-400" />
                  <span>{simId}</span>
                </span>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
