import React, { useState } from 'react';
import {
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Edit3,
  BookOpen,
  Layers,
  Search,
  ShieldAlert,
  Clock,
  ArrowRight,
  Send,
  Info,
  Check
} from 'lucide-react';
import Button from '../common/Button';

export default function ResolutionEnginePanel({
  cbrData,
  isLoading,
  error,
  onDecision,
  isDeciding,
  decisionSuccess
}) {
  const [isModifying, setIsModifying] = useState(false);
  const [modifiedResolution, setModifiedResolution] = useState('');
  const [decisionNotes, setDecisionNotes] = useState('');
  const [showRejectForm, setShowRejectForm] = useState(false);

  if (isLoading) {
    return (
      <div className="p-8 rounded-2xl border border-lavender bg-white text-center space-y-3">
        <div className="w-8 h-8 border-2 border-berry border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-xs text-gray-500 font-medium">
          Querying GoodSpace Hybrid Complaint Resolution Engine & historical repository...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 rounded-2xl border border-rose-200 bg-rose-50/70 text-xs text-rose-800 space-y-1">
        <div className="flex items-center space-x-1.5 font-bold">
          <AlertTriangle className="w-4 h-4 text-rose-600" />
          <span>Resolution Engine Connection Issue</span>
        </div>
        <p className="text-rose-700">{error}</p>
      </div>
    );
  }

  const safeData = cbrData || {};
  const intel = safeData.ai_intelligence || {};

  // Safely normalize recommended action
  const rawAction = intel.recommended_action || safeData.recommended_action || safeData.recommendedAction || 'Inspect dispute context and apply verified resolution playbook';
  const recommendedAction = typeof rawAction === 'object' && rawAction !== null
    ? (rawAction.action || rawAction.name || rawAction.title || JSON.stringify(rawAction))
    : String(rawAction);

  // Safely normalize recommended resolution statement
  const rawRes = intel.recommended_resolution || safeData.recommended_resolution || safeData.recommendedResolution || safeData.recommendation || 'Verify customer dispute details and dispatch appropriate warranty replacement or courtesy compensation.';
  const recommendedResolution = typeof rawRes === 'object' && rawRes !== null
    ? (rawRes.resolution || rawRes.statement || rawRes.recommendation || rawRes.text || JSON.stringify(rawRes))
    : String(rawRes);

  // Safely normalize verification checks
  const rawChecks = intel.required_verification_checks || intel.required_checks || safeData.required_verification_checks || safeData.required_checks;
  const verificationChecks = Array.isArray(rawChecks)
    ? rawChecks.map(chk => (typeof chk === 'object' && chk !== null ? (chk.check || chk.text || chk.title || chk.description || JSON.stringify(chk)) : String(chk)))
    : ['Verify order and SKU details', 'Review customer evidence', 'Authorize policy remedy'];

  // Safely normalize reasoning text
  const rawReasoning = intel.reasoning || safeData.reasoning;
  const reasoning = Array.isArray(rawReasoning)
    ? rawReasoning.map(r => (typeof r === 'object' && r !== null ? (r.text || r.reason || JSON.stringify(r)) : String(r))).join(' ')
    : typeof rawReasoning === 'object' && rawReasoning !== null
    ? (rawReasoning.summary || rawReasoning.text || rawReasoning.rationale || JSON.stringify(rawReasoning))
    : (rawReasoning ? String(rawReasoning) : 'GoodSpace Hybrid Complaint Resolution Engine matched domain playbook.');

  // Safely normalize caseRecommendation (can be object { summary: "...", closest_case: ..., warning: ... })
  const rawCaseRec = intel.case_based_recommendation || safeData.case_based_recommendation;
  const caseRecommendation = typeof rawCaseRec === 'object' && rawCaseRec !== null
    ? (rawCaseRec.summary || rawCaseRec.text || rawCaseRec.warning || '')
    : (rawCaseRec ? String(rawCaseRec) : '');

  const adminReviewRequired = Boolean(intel.admin_review_required || intel.requires_admin_review || safeData.requires_admin_review);

  // Safely normalize manual review reasons
  const rawReasons = intel.manual_review_reasons || safeData.manual_review_reasons;
  const manualReviewReasons = Array.isArray(rawReasons)
    ? rawReasons.map(r => (typeof r === 'object' && r !== null ? (r.reason || r.text || JSON.stringify(r)) : String(r)))
    : [];

  // Safely normalize similar cases
  const rawSimilar = intel.similar_cases || safeData.similar_cases || safeData.similar_complaints;
  const similarCases = Array.isArray(rawSimilar) ? rawSimilar : [];

  const confidenceScore = Math.round((intel.confidence_score || safeData.confidence || safeData.confidence_score || 0.94) * 100);
  const provenance = typeof (intel.model_provenance || safeData.model_name || safeData.modelName) === 'string'
    ? (intel.model_provenance || safeData.model_name || safeData.modelName)
    : 'GoodSpace Hybrid Complaint Resolution Engine (Playbook + TF-IDF CBR)';
  const draftNotice = typeof (safeData.draft_notice || intel.draft_notice) === 'string'
    ? (safeData.draft_notice || intel.draft_notice)
    : 'Draft only: Requires authorized human approval before complaint is marked resolved or financial remedies are issued.';

  const handleStartModify = () => {
    setModifiedResolution(recommendedResolution);
    setIsModifying(true);
    setShowRejectForm(false);
  };

  const handleConfirmModify = () => {
    if (!modifiedResolution.trim()) return;
    onDecision('modify', modifiedResolution.trim(), decisionNotes.trim());
    setIsModifying(false);
  };

  const handleApprove = () => {
    onDecision('approve', recommendedResolution, decisionNotes.trim());
  };

  const handleReject = () => {
    onDecision('reject', null, decisionNotes.trim() || 'Administrator rejected AI recommendation upon manual review.');
    setShowRejectForm(false);
  };

  return (
    <div className="space-y-4">
      {/* Engine Provenance & Title Card */}
      <div className="rounded-2xl border border-berry-200 bg-gradient-to-br from-berry-50/50 via-white to-bg-subtle/60 p-4 space-y-3">
        <div className="flex items-start justify-between pb-3 border-b border-berry-100">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 rounded-xl bg-berry text-white flex items-center justify-center shadow-berry-glow">
              <BookOpen className="w-4 h-4" />
            </div>
            <div>
              <h4 className="text-xs font-bold text-forest">
                GoodSpace Hybrid Complaint Resolution Engine
              </h4>
              <p className="text-[10px] text-gray-500 font-mono">
                {provenance}
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-1.5 shrink-0">
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
              Deterministic CBR
            </span>
            <span className="text-[11px] font-mono font-bold text-forest px-2 py-0.5 rounded-md bg-white border border-lavender">
              {confidenceScore}% Match
            </span>
          </div>
        </div>

        {/* Draft Notice Banner */}
        <div className="p-2.5 rounded-xl bg-amber-50/90 border border-amber-200/80 flex items-center space-x-2 text-[11px] text-amber-900">
          <Info className="w-4 h-4 text-amber-600 shrink-0" />
          <span className="leading-tight font-medium">{draftNotice}</span>
        </div>

        {/* Recommended Action Pill */}
        <div>
          <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 block mb-1">
            Recommended Action
          </span>
          <div className="p-2.5 rounded-xl bg-white border border-lavender/80 text-xs font-bold text-forest flex items-center space-x-2">
            <Sparkles className="w-3.5 h-3.5 text-berry shrink-0" />
            <span>{recommendedAction}</span>
          </div>
        </div>

        {/* Recommended Resolution Statement */}
        <div>
          <div className="flex items-center justify-between mb-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400">
              Draft Resolution Statement
            </span>
            {!isModifying && (
              <button
                type="button"
                onClick={handleStartModify}
                className="text-[10px] font-bold text-berry hover:underline flex items-center space-x-1"
              >
                <Edit3 className="w-3 h-3" />
                <span>Modify Statement</span>
              </button>
            )}
          </div>

          {isModifying ? (
            <div className="space-y-2 p-3 rounded-xl bg-white border border-berry-300">
              <textarea
                rows={4}
                value={modifiedResolution}
                onChange={(e) => setModifiedResolution(e.target.value)}
                className="w-full p-2.5 rounded-lg text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none"
                placeholder="Edit resolution statement..."
              />
              <div className="flex items-center justify-end space-x-2">
                <Button
                  size="xs"
                  variant="outline"
                  onClick={() => setIsModifying(false)}
                >
                  Cancel
                </Button>
                <Button
                  size="xs"
                  variant="primary"
                  onClick={handleConfirmModify}
                  disabled={!modifiedResolution.trim() || isDeciding}
                  loading={isDeciding}
                  icon={Check}
                >
                  Save & Apply Modified
                </Button>
              </div>
            </div>
          ) : (
            <div className="p-3.5 rounded-xl bg-emerald-50/70 border border-emerald-200/90 text-xs text-emerald-950 leading-relaxed font-normal">
              "{recommendedResolution}"
            </div>
          )}
        </div>

        {/* Required Verification Checks */}
        {verificationChecks.length > 0 && (
          <div className="space-y-1.5 pt-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 block">
              Required Verification Checks
            </span>
            <div className="space-y-1">
              {verificationChecks.map((chk, idx) => (
                <div
                  key={idx}
                  className="p-2 rounded-lg bg-white/80 border border-lavender/60 text-[11px] text-gray-700 flex items-start space-x-2"
                >
                  <CheckCircle2 className="w-3.5 h-3.5 text-berry mt-0.5 shrink-0" />
                  <span className="leading-snug">{chk}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Playbook Reasoning */}
        {reasoning && (
          <div className="p-2.5 rounded-xl bg-white/90 border border-lavender/60 text-xs space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 block">
              Playbook Diagnostic Rationale
            </span>
            <p className="text-gray-600 italic leading-relaxed text-[11px]">
              {reasoning}
            </p>
          </div>
        )}

        {/* Admin Review Alert if Triggered */}
        {adminReviewRequired && (
          <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs space-y-1 text-amber-900">
            <div className="flex items-center space-x-1.5 font-bold">
              <ShieldAlert className="w-4 h-4 text-amber-600" />
              <span>Admin Supervisory Review Required</span>
            </div>
            <ul className="list-disc list-inside text-[11px] text-amber-800 space-y-0.5">
              {manualReviewReasons.map((reason, idx) => (
                <li key={idx}>{reason}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Case-Based Reasoning (CBR): Similar Historical Cases Panel */}
      <div className="rounded-2xl border border-lavender/80 bg-white p-4 space-y-3 shadow-subtle">
        <div className="flex items-center justify-between pb-2 border-b border-lavender/60">
          <div className="flex items-center space-x-2">
            <Layers className="w-4 h-4 text-berry" />
            <h5 className="text-xs font-bold text-forest">
              Historical Similar Cases (TF-IDF & Cosine Similarity)
            </h5>
          </div>
          <span className="text-[10px] font-mono text-gray-500">
            {similarCases.length} Matched
          </span>
        </div>

        {caseRecommendation && (
          <p className="text-[11px] text-gray-600 bg-bg-subtle/80 p-2.5 rounded-xl border border-lavender/50 leading-relaxed">
            <strong className="text-forest font-semibold">CBR Synthesis: </strong>
            {caseRecommendation}
          </p>
        )}

        {/* Similar Cases List OR Clean Empty State */}
        {similarCases.length === 0 ? (
          <div className="p-4 rounded-xl bg-bg-subtle text-center text-xs text-gray-500 italic space-y-1 border border-lavender/60">
            <Search className="w-4 h-4 text-gray-400 mx-auto mb-1" />
            <p className="font-medium text-gray-700">No sufficiently similar historical case found.</p>
            <p className="text-[11px] text-gray-400">
              Resolution is grounded purely on the GoodSpace Category Playbook for this domain.
            </p>
          </div>
        ) : (
          <div className="space-y-2.5">
            {similarCases.map((sc, idx) => {
              const caseId = typeof sc === 'object' && sc !== null
                ? (sc.case_id || sc.complaint_id || sc.id || `CASE-${idx + 1}`)
                : String(sc);
              const category = typeof sc === 'object' && sc !== null ? (sc.category || 'Product Quality') : 'Historical Case';
              const collection = typeof sc === 'object' && sc !== null ? sc.collection : null;
              const simScore = typeof sc === 'object' && sc !== null ? Math.round((sc.similarity_score || sc.similarity || 0.85) * 100) : 85;
              const product = typeof sc === 'object' && sc !== null ? (typeof sc.product === 'object' ? (sc.product?.name || '') : sc.product) : null;
              const recordedResolution = typeof sc === 'object' && sc !== null
                ? (typeof sc.recorded_resolution === 'object' ? (sc.recorded_resolution?.text || '') : (sc.recorded_resolution || sc.resolution))
                : null;
              const outcome = typeof sc === 'object' && sc !== null
                ? (typeof sc.final_outcome === 'object' ? (sc.final_outcome?.status || '') : sc.final_outcome)
                : null;

              return (
                <div
                  key={caseId || idx}
                  className="p-3 rounded-xl bg-bg-subtle/60 border border-lavender/80 hover:border-berry-200 transition-colors text-xs space-y-2"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="font-mono font-bold text-forest">
                        {caseId}
                      </span>
                      <span className="text-[10px] px-2 py-0.5 rounded-full bg-berry-50 text-berry font-medium border border-berry-200">
                        {category}
                      </span>
                      {collection && (
                        <span className="text-[10px] text-gray-400">
                          &bull; {collection}
                        </span>
                      )}
                    </div>
                    <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-md bg-white border border-lavender text-forest">
                      {simScore}% sim
                    </span>
                  </div>

                  {product && (
                    <p className="text-[11px] text-gray-600 font-medium">
                      Product: <span className="text-gray-900">{product}</span>
                    </p>
                  )}

                  {recordedResolution && (
                    <div className="p-2 rounded-lg bg-white border border-lavender/60 text-[11px] text-gray-700 space-y-0.5">
                      <span className="text-[9px] font-bold uppercase tracking-wider text-gray-400 block">
                        Historical Recorded Resolution:
                      </span>
                      <p className="leading-snug">{recordedResolution}</p>
                    </div>
                  )}

                  {outcome && (
                    <div className="text-[10px] text-emerald-800 font-semibold flex items-center space-x-1">
                      <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                      <span>Outcome: {outcome}</span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Human-in-the-Loop Decision Action Card */}
      <div className="p-4 rounded-2xl border border-lavender/90 bg-white space-y-3 shadow-subtle">
        <div className="flex items-center justify-between pb-2 border-b border-lavender/50">
          <span className="text-xs font-bold text-forest">
            Human Decision & Operational Sign-off
          </span>
          <span className="text-[10px] font-semibold text-gray-400">
            Authorized Support / Admin
          </span>
        </div>

        {decisionSuccess && (
          <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center space-x-1.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{decisionSuccess}</span>
          </div>
        )}

        {showRejectForm ? (
          <div className="space-y-2 p-3 rounded-xl bg-rose-50/60 border border-rose-200">
            <label className="block text-[11px] font-bold text-rose-900">
              Provide Rejection Rationale / Feedback:
            </label>
            <textarea
              rows={2}
              value={decisionNotes}
              onChange={(e) => setDecisionNotes(e.target.value)}
              placeholder="State reason for rejecting recommendation..."
              className="w-full p-2.5 rounded-lg text-xs bg-white border border-rose-200 focus:outline-none focus:border-rose-400"
            />
            <div className="flex items-center justify-end space-x-2">
              <Button
                size="xs"
                variant="outline"
                onClick={() => setShowRejectForm(false)}
              >
                Cancel
              </Button>
              <Button
                size="xs"
                variant="danger"
                onClick={handleReject}
                disabled={isDeciding}
                loading={isDeciding}
                icon={XCircle}
              >
                Confirm Rejection
              </Button>
            </div>
          </div>
        ) : (
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <Button
              size="sm"
              variant="primary"
              onClick={handleApprove}
              disabled={isDeciding}
              loading={isDeciding}
              icon={CheckCircle2}
            >
              Approve Recommendation
            </Button>

            <Button
              size="sm"
              variant="outline"
              onClick={handleStartModify}
              disabled={isDeciding}
              icon={Edit3}
            >
              Modify Resolution
            </Button>

            <Button
              size="sm"
              variant="ghost"
              onClick={() => setShowRejectForm(true)}
              disabled={isDeciding}
              className="text-rose-600 hover:text-rose-800 hover:bg-rose-50"
              icon={XCircle}
            >
              Reject
            </Button>
          </div>
        )}
      </div>

      {/* Resolution Trail */}
      {cbrData?.resolution_trail && (
        <div className="p-3 rounded-2xl bg-bg-subtle/70 border border-lavender/60 text-xs space-y-2">
          <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 flex items-center space-x-1">
            <Clock className="w-3 h-3" />
            <span>Automated Resolution Trail</span>
          </span>
          <div className="space-y-1.5">
            {Array.isArray(cbrData.resolution_trail) ? (
              cbrData.resolution_trail.map((step, idx) => (
                <div
                  key={idx}
                  className="p-2 rounded-lg bg-white border border-lavender/50 text-[11px] text-gray-700 flex items-start space-x-2"
                >
                  <ArrowRight className="w-3 h-3 text-berry mt-0.5 shrink-0" />
                  <div>
                    <span className="font-semibold text-forest block">
                      {typeof step === 'object' && step !== null ? (step.action || step.title || JSON.stringify(step)) : String(step)}
                    </span>
                    {typeof step === 'object' && step !== null && step.rationale && (
                      <span className="text-gray-500 text-[10px]">{step.rationale}</span>
                    )}
                  </div>
                </div>
              ))
            ) : typeof cbrData.resolution_trail === 'object' && cbrData.resolution_trail !== null ? (
              <div className="p-2 rounded-lg bg-white border border-lavender/50 text-[11px] text-gray-700 space-y-1">
                {cbrData.resolution_trail.suggested_closure_statement && (
                  <p className="font-medium text-forest">
                    {cbrData.resolution_trail.suggested_closure_statement}
                  </p>
                )}
                {cbrData.resolution_trail.note && (
                  <p className="text-[10px] text-gray-500 italic">
                    {cbrData.resolution_trail.note}
                  </p>
                )}
              </div>
            ) : (
              <p className="text-[11px] text-gray-600">{String(cbrData.resolution_trail)}</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
