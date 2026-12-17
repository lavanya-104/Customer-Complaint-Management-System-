import React, { useState, useEffect } from 'react';
import {
  X,
  User,
  Clock,
  Calendar,
  Tag,
  AlertCircle,
  CheckCircle2,
  Send,
  MessageSquare,
  ShieldCheck,
  History,
  Mail,
  ChevronDown,
  ArrowRight
} from 'lucide-react';
import Button from '../common/Button';
import AiTriageCard from './AiTriageCard';
import ResolutionEnginePanel from './ResolutionEnginePanel';
import {
  COMPLAINT_STATUSES,
  COMPLAINT_PRIORITIES,
  COMPLAINT_CATEGORIES,
  STATUS_COLORS,
  PRIORITY_COLORS,
  SENTIMENT_COLORS
} from '../../utils/constants';
import { formatDate, formatTimeAgo } from '../../utils/formatters';
import { complaintsService } from '../../services/complaintsService';
import { aiService } from '../../services/aiService';
import { useApp } from '../../context/AppContext';
import { useAuth } from '../../context/AuthContext';

export default function ComplaintDrawer({ complaint, onClose, onUpdated }) {
  const { isDemoMode, refreshData } = useApp();
  const { user } = useAuth();

  const [activeTab, setActiveTab] = useState('details'); // 'details' | 'ai' | 'notes' | 'resolution'
  const [status, setStatus] = useState(complaint?.status || 'Open');
  const [priority, setPriority] = useState(complaint?.priority || 'Medium');
  const [category, setCategory] = useState(complaint?.category || 'Delivery');
  const [resolutionText, setResolutionText] = useState(complaint?.resolution || '');
  const [noteInput, setNoteInput] = useState('');

  const [isUpdating, setIsUpdating] = useState(false);
  const [isAddingNote, setIsAddingNote] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState('');

  // CBR Resolution Engine State
  const [cbrData, setCbrData] = useState(null);
  const [isLoadingCbr, setIsLoadingCbr] = useState(false);
  const [cbrError, setCbrError] = useState(null);
  const [isDeciding, setIsDeciding] = useState(false);
  const [decisionSuccess, setDecisionSuccess] = useState('');

  useEffect(() => {
    let isMounted = true;
    if (complaint?.id) {
      setIsLoadingCbr(true);
      setCbrError(null);
      setDecisionSuccess('');
      aiService.getRecommendedResolution(complaint.id, complaint)
        .then((data) => {
          if (isMounted) setCbrData(data);
        })
        .catch((err) => {
          if (isMounted) setCbrError(err?.message || 'Failed to load resolution recommendation.');
        })
        .finally(() => {
          if (isMounted) setIsLoadingCbr(false);
        });
    }
    return () => { isMounted = false; };
  }, [complaint?.id]);

  if (!complaint) return null;

  const handleStatusChange = async (newStatus) => {
    setStatus(newStatus);
    setIsUpdating(true);
    try {
      await complaintsService.updateComplaint(complaint.id, { status: newStatus }, isDemoMode);
      setFeedbackMsg(`Status updated to "${newStatus}"`);
      refreshData();
      if (onUpdated) onUpdated();
    } catch {
      setFeedbackMsg('Failed to update status.');
    } finally {
      setIsUpdating(false);
      setTimeout(() => setFeedbackMsg(''), 3000);
    }
  };

  const handlePriorityChange = async (newPriority) => {
    setPriority(newPriority);
    setIsUpdating(true);
    try {
      await complaintsService.updateComplaint(complaint.id, { priority: newPriority }, isDemoMode);
      setFeedbackMsg(`Priority updated to "${newPriority}"`);
      refreshData();
      if (onUpdated) onUpdated();
    } catch {
      setFeedbackMsg('Failed to update priority.');
    } finally {
      setIsUpdating(false);
      setTimeout(() => setFeedbackMsg(''), 3000);
    }
  };

  const handleCategoryChange = async (newCategory) => {
    setCategory(newCategory);
    setIsUpdating(true);
    try {
      await complaintsService.updateComplaint(complaint.id, { category: newCategory }, isDemoMode);
      setFeedbackMsg(`Category updated to "${newCategory}"`);
      refreshData();
      if (onUpdated) onUpdated();
    } catch {
      setFeedbackMsg('Failed to update category.');
    } finally {
      setIsUpdating(false);
      setTimeout(() => setFeedbackMsg(''), 3000);
    }
  };

  const handleSaveResolution = async () => {
    setIsUpdating(true);
    try {
      const newStatus = status === 'Open' || status === 'In Progress' ? 'Resolved' : status;
      await complaintsService.updateComplaint(
        complaint.id,
        { resolution: resolutionText, status: newStatus },
        isDemoMode
      );
      setStatus(newStatus);
      setFeedbackMsg('Resolution saved & case marked Resolved.');
      refreshData();
      if (onUpdated) onUpdated();
    } catch {
      setFeedbackMsg('Failed to save resolution.');
    } finally {
      setIsUpdating(false);
      setTimeout(() => setFeedbackMsg(''), 3000);
    }
  };

  const handleAddNote = async (e) => {
    e.preventDefault();
    if (!noteInput.trim()) return;

    setIsAddingNote(true);
    try {
      await complaintsService.addInternalNote(
        complaint.id,
        noteInput,
        user?.name || 'Ananya Mehta',
        isDemoMode
      );
      setNoteInput('');
      setFeedbackMsg('Internal note appended to audit trail.');
      refreshData();
      if (onUpdated) onUpdated();
    } catch {
      setFeedbackMsg('Failed to add note.');
    } finally {
      setIsAddingNote(false);
      setTimeout(() => setFeedbackMsg(''), 3000);
    }
  };

  const handleCbrDecision = async (decision, customResolution, feedbackNotes) => {
    setIsDeciding(true);
    setDecisionSuccess('');
    try {
      await aiService.recordRecommendationDecision(
        complaint.id,
        {
          decision,
          modifiedResolution: customResolution,
          notes: feedbackNotes,
          decidedBy: user?.name || 'Ananya Mehta'
        },
        isDemoMode
      );

      if (decision === 'approve' || decision === 'modify') {
        const finalRes = customResolution || cbrData?.ai_intelligence?.recommended_resolution || cbrData?.recommended_resolution || '';
        setStatus('Resolved');
        setResolutionText(finalRes);
        setDecisionSuccess(`Recommendation ${decision.toUpperCase()}D: Case marked Resolved.`);
        setFeedbackMsg(`Complaint ${complaint.id} marked Resolved with approved resolution.`);
      } else {
        setDecisionSuccess('Recommendation REJECTED. Case left for manual triage.');
        setFeedbackMsg(`Recommendation rejected for ${complaint.id}.`);
      }

      refreshData();
      if (onUpdated) onUpdated();
    } catch (err) {
      setFeedbackMsg(err?.message || 'Failed to record decision.');
    } finally {
      setIsDeciding(false);
      setTimeout(() => setFeedbackMsg(''), 4000);
    }
  };

  const statusStyle = STATUS_COLORS[status] || STATUS_COLORS.Open;
  const priorityStyle = PRIORITY_COLORS[priority] || PRIORITY_COLORS.Medium;
  const sentimentStyle = SENTIMENT_COLORS[complaint.sentiment] || SENTIMENT_COLORS.Neutral;

  return (
    <div className="fixed inset-0 z-50 overflow-hidden bg-black/50 backdrop-blur-xs flex justify-end animate-in fade-in duration-200">
      <div className="w-full max-w-2xl bg-white h-full shadow-2xl border-l border-lavender flex flex-col transform transition-transform duration-300 ease-in-out">
        {/* Drawer Header */}
        <div className="p-5 border-b border-lavender/70 bg-bg-subtle/50 flex items-start justify-between">
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-mono text-base font-bold text-forest">{complaint.id}</span>
              <span className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full border ${statusStyle.bg} ${statusStyle.text} ${statusStyle.border}`}>
                {status}
              </span>
              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-md border ${priorityStyle.bg} ${priorityStyle.text} ${priorityStyle.border}`}>
                {priority} Priority
              </span>
            </div>

            <div className="flex items-center space-x-3 mt-1.5 text-xs text-gray-500">
              <span className="flex items-center">
                <Clock className="w-3.5 h-3.5 mr-1 text-gray-400" />
                Created {formatDate(complaint.createdTimestamp)}
              </span>
              <span>&bull;</span>
              <span className="flex items-center text-gray-700 font-medium">
                <User className="w-3.5 h-3.5 mr-1 text-gray-400" />
                {complaint.customerName}
              </span>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-xl text-gray-400 hover:text-forest hover:bg-lavender-light transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Feedback Alert if any */}
        {feedbackMsg && (
          <div className="px-5 py-2 bg-emerald-50 border-b border-emerald-200 text-emerald-800 text-xs font-semibold flex items-center space-x-2 animate-in fade-in">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            <span>{feedbackMsg}</span>
          </div>
        )}

        {/* Navigation Tabs */}
        <div className="flex items-center px-5 border-b border-lavender bg-white">
          <button
            onClick={() => setActiveTab('details')}
            className={`py-3 px-3 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'details'
                ? 'border-berry text-berry'
                : 'border-transparent text-gray-500 hover:text-gray-900'
            }`}
          >
            Complaint Overview
          </button>
          <button
            onClick={() => setActiveTab('ai')}
            className={`py-3 px-3 text-xs font-semibold border-b-2 flex items-center space-x-1.5 transition-all ${
              activeTab === 'ai'
                ? 'border-berry text-berry'
                : 'border-transparent text-gray-500 hover:text-gray-900'
            }`}
          >
            <span>AI Intelligence</span>
          </button>
          <button
            onClick={() => setActiveTab('notes')}
            className={`py-3 px-3 text-xs font-semibold border-b-2 flex items-center space-x-1.5 transition-all ${
              activeTab === 'notes'
                ? 'border-berry text-berry'
                : 'border-transparent text-gray-500 hover:text-gray-900'
            }`}
          >
            <span>Internal Notes</span>
            <span className="text-[10px] px-1.5 rounded-full bg-gray-100 text-gray-600">
              {complaint.internalNotes?.length || 0}
            </span>
          </button>
          <button
            onClick={() => setActiveTab('resolution')}
            className={`py-3 px-3 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'resolution'
                ? 'border-berry text-berry'
                : 'border-transparent text-gray-500 hover:text-gray-900'
            }`}
          >
            Resolution Trail
          </button>
        </div>

        {/* Drawer Body Area */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {/* TAB 1: DETAILS */}
          {activeTab === 'details' && (
            <div className="space-y-5">
              {/* Complaint Text Box */}
              <div className="p-4 rounded-2xl bg-bg-subtle/80 border border-lavender/60">
                <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 block mb-1">
                  Customer Narrative
                </span>
                <p className="text-xs sm:text-sm text-gray-800 leading-relaxed font-normal">
                  "{complaint.complaintText}"
                </p>
              </div>

              {/* Triage Status Control Bars */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 p-4 rounded-2xl bg-white border border-lavender/60 shadow-subtle">
                <div>
                  <label className="block text-[11px] font-semibold text-gray-500 mb-1">
                    Update Status
                  </label>
                  <select
                    value={status}
                    onChange={(e) => handleStatusChange(e.target.value)}
                    disabled={isUpdating}
                    className="w-full px-2.5 py-1.5 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none"
                  >
                    {COMPLAINT_STATUSES.map(s => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold text-gray-500 mb-1">
                    Update Priority
                  </label>
                  <select
                    value={priority}
                    onChange={(e) => handlePriorityChange(e.target.value)}
                    disabled={isUpdating}
                    className="w-full px-2.5 py-1.5 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none"
                  >
                    {COMPLAINT_PRIORITIES.map(p => (
                      <option key={p} value={p}>{p}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold text-gray-500 mb-1">
                    Update Category
                  </label>
                  <select
                    value={category}
                    onChange={(e) => handleCategoryChange(e.target.value)}
                    disabled={isUpdating}
                    className="w-full px-2.5 py-1.5 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none"
                  >
                    {COMPLAINT_CATEGORIES.map(c => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Customer 360 Box */}
              <div className="p-4 rounded-2xl bg-white border border-lavender/60 shadow-subtle space-y-3">
                <div className="flex items-center justify-between pb-2 border-b border-lavender/40">
                  <span className="text-xs font-bold text-forest">Customer Profile</span>
                  <span className="text-[10px] font-mono text-gray-400">{complaint.customerId}</span>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <span className="text-gray-400 text-[10px] block">Customer Name</span>
                    <span className="font-semibold text-gray-900">{complaint.customerName}</span>
                  </div>
                  <div>
                    <span className="text-gray-400 text-[10px] block">Contact Email</span>
                    <span className="text-gray-700 font-medium truncate block">{complaint.customerEmail}</span>
                  </div>
                  <div>
                    <span className="text-gray-400 text-[10px] block">Detected Sentiment</span>
                    <span className={`inline-flex items-center space-x-1 font-semibold ${sentimentStyle.text}`}>
                      <span className="w-2 h-2 rounded-full" style={{ backgroundColor: sentimentStyle.color }} />
                      <span>{complaint.sentiment}</span>
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-400 text-[10px] block">Assigned Handler</span>
                    <span className="font-semibold text-gray-900">{complaint.assignedTo || 'Unassigned'}</span>
                  </div>
                </div>
              </div>

              {/* Product & Order Information */}
              <div className="p-4 rounded-2xl bg-white border border-lavender/60 shadow-subtle space-y-3">
                <div className="flex items-center justify-between pb-2 border-b border-lavender/40">
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-bold text-forest">Product & Order Details</span>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-berry-50 text-berry border border-berry-200">
                      {complaint.collection || complaint.product_category || 'Home & Living'}
                    </span>
                  </div>
                  <span className="text-[10px] font-mono text-gray-500 font-semibold">{complaint.orderId || complaint.order_id || 'ORD-GS-8821'}</span>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <span className="text-gray-400 text-[10px] block">Product Name</span>
                    <span className="font-semibold text-gray-900">{complaint.productName || complaint.product_name || 'Home & Living SKU'}</span>
                  </div>
                  <div>
                    <span className="text-gray-400 text-[10px] block">Product ID / SKU</span>
                    <span className="font-mono text-gray-700">{complaint.productId || complaint.product_id || 'prod-gs-01'}</span>
                  </div>
                  <div>
                    <span className="text-gray-400 text-[10px] block">Home Collection</span>
                    <span className="font-semibold text-forest">{complaint.collection || complaint.product_category || 'General'}</span>
                  </div>
                  <div>
                    <span className="text-gray-400 text-[10px] block">Order Reference</span>
                    <span className="font-mono font-medium text-berry">{complaint.orderId || complaint.order_id || 'ORD-GS-8821'}</span>
                  </div>
                </div>
              </div>

              {/* Resolution Preview if already resolved */}
              {complaint.resolution && (
                <div className="p-4 rounded-2xl bg-emerald-50/70 border border-emerald-200 text-xs">
                  <div className="flex items-center space-x-1.5 text-emerald-900 font-bold mb-1">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                    <span>Resolution on Record</span>
                  </div>
                  <p className="text-emerald-800 leading-relaxed">{complaint.resolution}</p>
                </div>
              )}
            </div>
          )}

          {/* TAB 2: AI INTELLIGENCE */}
          {activeTab === 'ai' && (
            <div className="space-y-5">
              <ResolutionEnginePanel
                cbrData={cbrData}
                isLoading={isLoadingCbr}
                error={cbrError}
                onDecision={handleCbrDecision}
                isDeciding={isDeciding}
                decisionSuccess={decisionSuccess}
              />

              <AiTriageCard
                aiTriage={
                  complaint.aiTriage ||
                  complaint.ai_triage || {
                    suggestedCategory: complaint.category,
                    predictedPriority: complaint.priority,
                    confidenceScore: 0.94,
                    summary: complaint.complaintText || complaint.complaint_text || 'Inbound dispute requiring operational triage.',
                    recommendedResolution: cbrData?.recommended_resolution || cbrData?.recommendation,
                    rootCauseCluster: `${complaint.category || 'Quality'} Operational Friction`,
                    keywords: [complaint.category?.toLowerCase() || 'inquiry', 'resolution triage', 'cbr match'],
                    extractedEntities: [
                      { text: complaint.productName || complaint.product_name || 'Home Catalog Item', type: 'PRODUCT' },
                      { text: complaint.collection || 'General Home', type: 'COLLECTION' }
                    ]
                  }
                }
                onApplyRecommendation={(rec) => {
                  setResolutionText(rec);
                  setActiveTab('resolution');
                }}
              />
            </div>
          )}

          {/* TAB 3: INTERNAL NOTES */}
          {activeTab === 'notes' && (
            <div className="space-y-4">
              {/* Add Note Form */}
              <form onSubmit={handleAddNote} className="space-y-2">
                <label className="block text-xs font-semibold text-gray-700">
                  Add Internal Investigation Note
                </label>
                <textarea
                  rows={3}
                  placeholder="Record internal findings, communication with 3PL carrier, or warehouse inspection..."
                  value={noteInput}
                  onChange={(e) => setNoteInput(e.target.value)}
                  className="w-full p-3 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200"
                />
                <div className="flex justify-end">
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    loading={isAddingNote}
                    disabled={!noteInput.trim()}
                    icon={Send}
                  >
                    Post Note
                  </Button>
                </div>
              </form>

              {/* Notes Timeline */}
              <div className="space-y-3 pt-3 border-t border-lavender/60">
                <span className="text-[11px] font-bold uppercase tracking-wider text-gray-400 block">
                  Audit History ({complaint.internalNotes?.length || 0})
                </span>

                {(!complaint.internalNotes || complaint.internalNotes.length === 0) ? (
                  <p className="text-xs text-gray-400 italic">No internal notes posted for this case yet.</p>
                ) : (
                  complaint.internalNotes.map((note) => (
                    <div key={note.id} className="p-3.5 rounded-xl bg-bg-subtle/70 border border-lavender/60 space-y-1">
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="font-bold text-forest">{note.author}</span>
                        <span className="text-gray-400">{formatTimeAgo(note.timestamp)}</span>
                      </div>
                      <p className="text-xs text-gray-700 leading-relaxed">{note.text}</p>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* TAB 4: RESOLUTION */}
          {activeTab === 'resolution' && (
            <div className="space-y-4">
              <div className="p-4 rounded-2xl bg-white border border-lavender/60 shadow-subtle space-y-3">
                <label className="block text-xs font-bold text-forest">
                  Official Resolution & Customer Closure Statement
                </label>
                <textarea
                  rows={5}
                  placeholder="Enter concrete resolution steps (e.g. 'Customer refunded ₹3,400 via UPI ARN 49102. Replacement express dispatched with BlueDart tracking #9821.')"
                  value={resolutionText}
                  onChange={(e) => setResolutionText(e.target.value)}
                  className="w-full p-3.5 rounded-xl text-xs bg-bg-subtle border border-lavender focus:bg-white focus:border-berry focus:outline-none focus:ring-2 focus:ring-berry-200 leading-relaxed"
                />

                <div className="flex items-center justify-between pt-2">
                  <span className="text-[11px] text-gray-400">
                    Saving will mark this complaint as <strong>Resolved</strong>.
                  </span>
                  <Button
                    variant="primary"
                    size="sm"
                    loading={isUpdating}
                    disabled={!resolutionText.trim()}
                    onClick={handleSaveResolution}
                    icon={CheckCircle2}
                  >
                    Commit Resolution
                  </Button>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Drawer Footer */}
        <div className="p-4 border-t border-lavender/70 bg-bg-subtle/50 flex items-center justify-between text-xs">
          <span className="text-gray-400 text-[11px]">
            Last updated {formatTimeAgo(complaint.updatedTimestamp)}
          </span>
          <Button variant="outline" size="sm" onClick={onClose}>
            Close Drawer
          </Button>
        </div>
      </div>
    </div>
  );
}
