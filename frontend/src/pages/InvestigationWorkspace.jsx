import React, { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  RefreshCw,
  FileText,
  ShieldCheck,
  ClipboardList,
  Globe,
  MessageCircle,
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  Search,
} from "lucide-react";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import DocumentUploader from "../components/DocumentUploader";
import { apiRequest } from "../services/api";

function displayValue(value) {
  if (value === null || value === undefined || value === "") {
    return "Not available";
  }

  if (typeof value === "object") {
    return JSON.stringify(value, null, 2);
  }

  return String(value);
}

function Section({ icon: Icon, title, children }) {
  return (
    <section className="rounded-2xl border border-white/10 bg-[#101B30]/70 p-5 sm:p-6">
      <div className="mb-5 flex items-center gap-3">
        <div className="rounded-xl border border-cyan-300/20 bg-cyan-300/10 p-2.5 text-cyan-300">
          <Icon size={19} />
        </div>
        <h2 className="font-semibold text-white">{title}</h2>
      </div>
      {children}
    </section>
  );
}

function EmptyState({ children }) {
  return (
    <p className="rounded-xl border border-white/10 bg-[#0B1324] p-4 text-sm leading-6 text-slate-400">
      {children}
    </p>
  );
}

export default function InvestigationWorkspace() {
  const { investigationId } = useParams();

  const [investigation, setInvestigation] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [documentsLoaded, setDocumentsLoaded] = useState(false);
const [uploadInProgress, setUploadInProgress] = useState(false);
const [processingInProgress, setProcessingInProgress] = useState(false);
  const [findings, setFindings] = useState([]);
  const [checklist, setChecklist] = useState(null);
  const [sources, setSources] = useState([]);
  const [sectionErrors, setSectionErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const [pageError, setPageError] = useState("");

  const [question, setQuestion] = useState("");
  const [answerResult, setAnswerResult] = useState(null);
  const [asking, setAsking] = useState(false);

  const [verifying, setVerifying] = useState(false);
  const [verificationResult, setVerificationResult] = useState(null);
  const [actionError, setActionError] = useState("");
  const handleUploadStateChange = useCallback((active) => {
  setUploadInProgress(active);
}, []);

const handleProcessingStateChange = useCallback((active) => {
  setProcessingInProgress(active);
}, []);

  const loadDocuments = useCallback(async () => {
  try {
    const response = await apiRequest(
      `/investigations/${encodeURIComponent(investigationId)}/documents`
    );

    if (!Array.isArray(response)) {
      throw new Error("Documents endpoint returned an unexpected response.");
    }

    setDocuments(response);
    setDocumentsLoaded(true);

    setSectionErrors((current) => ({
      ...current,
      documents: "",
    }));

    return response;
  } catch (error) {
    setDocumentsLoaded(false);

    setSectionErrors((current) => ({
      ...current,
      documents: error.message || "Unable to load documents.",
    }));

    throw error;
  }
}, [investigationId]);

  const loadWorkspace = useCallback(async () => {
    setLoading(true);
setPageError("");
setSectionErrors({});
setDocumentsLoaded(false);

    const results = await Promise.allSettled([
      apiRequest("/investigations"),
      apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/documents`
      ),
      apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/findings`
      ),
      apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/checklist`
      ),
      apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/sources`
      ),
    ]);

    const [investigationsResult, documentsResult, findingsResult, checklistResult, sourcesResult] = results;

    if (investigationsResult.status === "fulfilled") {
      const records = investigationsResult.value;

      if (!Array.isArray(records)) {
        setPageError("The investigations endpoint returned an unexpected response.");
      } else {
        const current = records.find(
          (item) => item.id === investigationId
        );

        if (current) {
          setInvestigation(current);
        } else {
          setPageError(
            "This investigation was not found in your available investigation records."
          );
        }
      }
    } else {
      setPageError(investigationsResult.reason?.message || "Unable to load investigation details.");
    }

    const errors = {};

    if (documentsResult.status === "fulfilled") {
  if (Array.isArray(documentsResult.value)) {
    setDocuments(documentsResult.value);
    setDocumentsLoaded(true);
  } else {
    setDocumentsLoaded(false);
    errors.documents = "Unexpected documents response.";
  }
} else {
  setDocumentsLoaded(false);
  errors.documents =
    documentsResult.reason?.message || "Unable to load documents.";
}

    if (findingsResult.status === "fulfilled") {
      const value = findingsResult.value;
      setFindings(Array.isArray(value?.findings) ? value.findings : []);
    } else {
      errors.findings = findingsResult.reason?.message || "Unable to load findings.";
    }

    if (checklistResult.status === "fulfilled") {
      setChecklist(checklistResult.value);
    } else {
      errors.checklist = checklistResult.reason?.message || "Unable to load checklist.";
    }

    if (sourcesResult.status === "fulfilled") {
      const value = sourcesResult.value;
      setSources(Array.isArray(value?.sources) ? value.sources : []);
    } else {
      errors.sources = sourcesResult.reason?.message || "Unable to load sources.";
    }

    setSectionErrors(errors);
    setLoading(false);
  }, [investigationId]);

  useEffect(() => {
    loadWorkspace();
  }, [loadWorkspace]);

  const hasProcessingDocuments = documents.some(
  (document) => document.processing_status === "processing"
);

useEffect(() => {
  if (!processingInProgress && !hasProcessingDocuments) {
    return;
  }

  let active = true;
  let requestInProgress = false;

  const refreshDocuments = async () => {
    if (!active || requestInProgress) return;

    requestInProgress = true;

    try {
      await loadDocuments();
    } catch {
      // The loadDocuments function already records the error.
    } finally {
      requestInProgress = false;
    }
  };

  refreshDocuments();

  const interval = setInterval(refreshDocuments, 3000);

  return () => {
    active = false;
    clearInterval(interval);
  };
}, [processingInProgress, hasProcessingDocuments, loadDocuments]);

  async function handleAskQuestion(event) {
    event.preventDefault();

    const cleanQuestion = question.trim();

    if (!cleanQuestion || asking) return;

    setAsking(true);
    setActionError("");
    setAnswerResult(null);

    try {
      const response = await apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/ask`,
        {
          method: "POST",
          body: JSON.stringify({ question: cleanQuestion }),
        }
      );

      setAnswerResult(response);
    } catch (error) {
      setActionError(error.message || "Unable to submit your question.");
    } finally {
      setAsking(false);
    }
  }

  async function handleVerify() {
    if (verifying) return;

    setVerifying(true);
    setActionError("");
    setVerificationResult(null);

    try {
      const response = await apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/verify`,
        { method: "POST" }
      );

      setVerificationResult(response);

      const findingsResponse = await apiRequest(
        `/investigations/${encodeURIComponent(investigationId)}/findings`
      );

      setFindings(
        Array.isArray(findingsResponse?.findings)
          ? findingsResponse.findings
          : []
      );
    } catch (error) {
      setActionError(error.message || "Unable to complete the verification request.");
    } finally {
      setVerifying(false);
    }
  }

  const property = investigation?.submitted_inputs?.property_snapshot;

  const propertyLocation = [
    property?.village,
    property?.district,
    property?.state,
  ].filter(Boolean).join(", ");

  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar />

      <div className="min-h-screen lg:ml-[270px]">
        <Navbar />

        <main className="mx-auto max-w-[1400px] space-y-6 px-4 py-8 sm:px-7 lg:px-9">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <Link
                to="/history"
                className="inline-flex items-center gap-2 text-sm text-cyan-300 transition hover:text-cyan-200"
              >
                <ArrowLeft size={16} />
                Back to History
              </Link>

              <p className="mt-5 text-sm text-cyan-400">
                Workspace / Investigation
              </p>

              <h1 className="mt-2 text-3xl font-semibold tracking-tight sm:text-4xl">
                Investigation Workspace
              </h1>

              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
                Review uploaded documents, extracted information, findings and available verification sources.
              </p>
            </div>

            <button
              type="button"
              onClick={loadWorkspace}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-4 py-3 text-sm text-slate-200 transition hover:bg-white/[0.08] disabled:opacity-50"
            >
              <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
              Refresh
            </button>
          </div>

          {loading && (
            <div className="flex items-center gap-3 rounded-xl border border-cyan-300/10 bg-cyan-300/[0.04] p-5 text-sm text-cyan-200">
              <LoaderCircle size={19} className="animate-spin" />
              Loading investigation workspace...
            </div>
          )}

          {pageError && (
            <div role="alert" className="rounded-xl border border-red-400/20 bg-red-400/[0.06] p-4 text-sm text-red-300">
              {pageError}
            </div>
          )}

          {investigation && (
            <>
              <section className="rounded-2xl border border-cyan-300/15 bg-gradient-to-br from-[#10223A] to-[#0B1324] p-5 sm:p-6">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <p className="text-xs font-medium uppercase tracking-wider text-cyan-300">
                      Property under investigation
                    </p>
                    <h2 className="mt-2 text-2xl font-semibold text-white">
                      {property?.property_name || "Unnamed property"}
                    </h2>
                    <p className="mt-2 text-sm text-slate-400">
                      {propertyLocation || "Property location not available"}
                    </p>
                  </div>

                  <span className="rounded-full border border-white/10 bg-white/[0.05] px-3 py-1.5 text-xs text-slate-300">
                    {String(investigation.status || "Status unavailable").replaceAll("_", " ")}
                  </span>
                </div>

                <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                  <div>
                    <p className="text-xs text-slate-500">Investigation type</p>
                    <p className="mt-1 text-sm text-slate-200">
                      {String(investigation.investigation_type || "Not available").replaceAll("_", " ")}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Survey number</p>
                    <p className="mt-1 text-sm text-slate-200">
                      {property?.survey_number || "Not provided"}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Extent</p>
                    <p className="mt-1 text-sm text-slate-200">
                      {property?.extent ?? "Not provided"}{" "}
                      {property?.extent_unit
                        ? String(property.extent_unit).replaceAll("_", " ")
                        : ""}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-500">Progress</p>
                    <p className="mt-1 text-sm text-slate-200">
                      {investigation.progress ?? "Not available"}
                    </p>
                  </div>
                </div>

                <div className="mt-5 border-t border-white/10 pt-4">
                  <p className="text-xs text-slate-500">Investigation ID</p>
                  <p className="mt-1 break-all font-mono text-xs text-cyan-200">
                    {investigation.id}
                  </p>
                </div>
              </section>

              <Section icon={FileText} title="Property Documents">
                {sectionErrors.documents && (
                  <p className="mb-3 text-sm text-amber-300">
                    {sectionErrors.documents}
                  </p>
                )}

                {documents.length === 0 ? (
                  <EmptyState>
                    No uploaded documents are currently listed for this investigation.
                  </EmptyState>
                ) : (
                  <div className="space-y-3">
                    {documents.map((document, index) => (
                      <article
                        key={document.document_id || document.id || index}
                        className="rounded-xl border border-white/10 bg-[#0B1324] p-4"
                      >
                        <p className="break-all text-sm font-medium text-white">
                          {document.file_name || document.original_filename || document.name || `Document ${index + 1}`}
                        </p>
                        <p className="mt-2 text-xs text-slate-400">
                          Status: {document.processing_status || document.status || "Not available"}
                        </p>
                        {document.created_at && (
                          <p className="mt-1 text-xs text-slate-500">
                            Added: {new Date(document.created_at).toLocaleString()}
                          </p>
                        )}
                        {(document.document_id || document.id) && (
                          <p className="mt-2 break-all font-mono text-[11px] text-slate-500">
                            ID: {document.document_id || document.id}
                          </p>
                        )}
                      </article>
                    ))}
                  </div>
                )}

                <div className="mt-5 border-t border-white/10 pt-5">
                  <DocumentUploader
  investigationId={investigationId}
  onUploadStateChange={handleUploadStateChange}
  onProcessingStateChange={handleProcessingStateChange}
  onUploadComplete={() => {
    loadDocuments().catch((error) => {
      setSectionErrors((current) => ({
        ...current,
        documents: error.message || "Unable to refresh documents.",
      }));
    });
  }}
/>
                </div>
              </Section>

              <Section icon={ShieldCheck} title="Investigation Findings">
                {sectionErrors.findings && (
                  <p className="mb-3 text-sm text-amber-300">
                    {sectionErrors.findings}
                  </p>
                )}

                {findings.length === 0 ? (
                  <EmptyState>
                    No findings are currently available. This does not mean the property has passed verification.
                  </EmptyState>
                ) : (
                  <div className="space-y-3">
                    {findings.map((finding, index) => (
                      <article
                        key={finding.id || index}
                        className="rounded-xl border border-white/10 bg-[#0B1324] p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <p className="font-medium text-white">
                            {finding.title || finding.field || `Finding ${index + 1}`}
                          </p>
                          <span className="rounded-full border border-white/10 px-2.5 py-1 text-xs text-slate-300">
                            {finding.status || "Status unavailable"}
                          </span>
                        </div>
                        <p className="mt-2 text-xs text-slate-500">
                          {finding.category || "Category unavailable"}
                          {finding.severity ? ` · ${finding.severity} severity` : ""}
                        </p>
                        {finding.explanation && (
                          <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-300">
                            {finding.explanation}
                          </p>
                        )}
                        {finding.recommended_action && (
                          <p className="mt-3 text-sm leading-6 text-cyan-200">
                            Suggested next step: {finding.recommended_action}
                          </p>
                        )}
                        {finding.details && (
                          <details className="mt-3">
                            <summary className="cursor-pointer text-xs text-slate-400 hover:text-cyan-300">
                              View supporting details
                            </summary>
                            <pre className="mt-2 overflow-x-auto whitespace-pre-wrap break-words rounded-lg bg-black/20 p-3 text-xs leading-5 text-slate-400">
                              {displayValue(finding.details)}
                            </pre>
                          </details>
                        )}
                      </article>
                    ))}
                  </div>
                )}
              </Section>

              <Section icon={ClipboardList} title="Property Checklist">
                {sectionErrors.checklist && (
                  <p className="mb-3 text-sm text-amber-300">
                    {sectionErrors.checklist}
                  </p>
                )}

                {checklist ? (
                  <div className="space-y-3">
                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="rounded-xl bg-[#0B1324] p-3">
                        <p className="text-xs text-slate-500">Property type</p>
                        <p className="mt-1 text-sm text-slate-200">
                          {checklist.property_type || "Not specified"}
                        </p>
                      </div>
                      <div className="rounded-xl bg-[#0B1324] p-3">
                        <p className="text-xs text-slate-500">Checklist items</p>
                        <p className="mt-1 text-sm text-slate-200">
                          {checklist.total_items ?? checklist.checklist?.length ?? "Not specified"}
                        </p>
                      </div>
                    </div>

                    {Array.isArray(checklist.checklist) && checklist.checklist.length > 0 ? (
                      <div className="space-y-2">
                        {checklist.checklist.map((item, index) => (
                          <div key={item.id || index} className="rounded-xl border border-white/10 bg-[#0B1324] p-3">
                            <p className="text-sm text-slate-200">
                              {item.title || item.name || item.label || displayValue(item)}
                            </p>
                            {item.description && (
                              <p className="mt-1 text-xs leading-5 text-slate-400">
                                {item.description}
                              </p>
                            )}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <EmptyState>
                        The checklist response does not contain any checklist items.
                      </EmptyState>
                    )}

                    {checklist.disclaimer && (
                      <p className="text-xs leading-5 text-amber-200">
                        {checklist.disclaimer}
                      </p>
                    )}
                  </div>
                ) : (
                  <EmptyState>Checklist information is not available.</EmptyState>
                )}
              </Section>

              <Section icon={Globe} title="Verification Sources">
                {sectionErrors.sources && (
                  <p className="mb-3 text-sm text-amber-300">
                    {sectionErrors.sources}
                  </p>
                )}

                {sources.length === 0 ? (
                  <EmptyState>
                    No live retrieval sources are currently listed. You may need to consult the relevant official government portal directly. No government record has been confirmed by this empty list.
                  </EmptyState>
                ) : (
                  <div className="space-y-3">
                    {sources.map((source, index) => (
                      <article key={source.id || index} className="rounded-xl border border-white/10 bg-[#0B1324] p-4">
                        <p className="text-sm font-medium text-white">
                          {source.title || source.name || source.label || `Source ${index + 1}`}
                        </p>
                        {source.description && (
                          <p className="mt-2 text-xs leading-5 text-slate-400">
                            {source.description}
                          </p>
                        )}
                        {source.url && (
                          <a
                            href={source.url}
                            target="_blank"
                            rel="noreferrer"
                            className="mt-3 inline-block break-all text-xs text-cyan-300 underline"
                          >
                            Open source
                          </a>
                        )}
                      </article>
                    ))}
                  </div>
                )}
              </Section>

              <Section icon={MessageCircle} title="Ask About Your Documents">
                <p className="mb-4 text-sm leading-6 text-slate-400">
                  Ask a question about the documents attached to this investigation. Answers depend on the available extracted evidence.
                </p>

                <form onSubmit={handleAskQuestion} className="space-y-3">
                  <textarea
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    rows={3}
                    maxLength={1000}
                    placeholder="Example: Who is named as the owner in the uploaded deed?"
                    className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-300"
                  />
                  <button
                    type="submit"
                    disabled={!question.trim() || asking}
                    className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 px-5 py-3 text-sm font-semibold text-[#06111E] transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-40 sm:w-auto"
                  >
                    {asking ? (
                      <LoaderCircle size={17} className="animate-spin" />
                    ) : (
                      <Search size={17} />
                    )}
                    {asking ? "Finding an answer..." : "Ask question"}
                  </button>
                </form>

                {answerResult && (
                  <div className="mt-5 space-y-4 rounded-xl border border-cyan-300/15 bg-[#0B1324] p-4">
                    <h3 className="text-sm font-semibold text-cyan-200">
                      AI response
                    </h3>
                    <p className="whitespace-pre-wrap text-sm leading-6 text-slate-200">
                      {answerResult.answer || "No answer was returned."}
                    </p>

                    {answerResult.insufficient_evidence && (
                      <p className="rounded-lg border border-amber-400/20 bg-amber-400/5 p-3 text-xs leading-5 text-amber-200">
                        The available documents may not contain enough evidence to answer this question reliably.
                      </p>
                    )}

                    {Array.isArray(answerResult.citations) && answerResult.citations.length > 0 && (
                      <div>
                        <p className="mb-2 text-xs font-semibold text-slate-300">
                          Document citations
                        </p>
                        {answerResult.citations.map((citation, index) => (
                          <div key={citation.chunk_id || index} className="mb-2 rounded-lg border border-white/10 p-3">
                            <p className="text-xs text-cyan-300">
                              Page {citation.page_number ?? "Not specified"}
                            </p>
                            <p className="mt-2 text-xs leading-5 text-slate-300">
                              {citation.quote || "No supporting quote supplied."}
                            </p>
                          </div>
                        ))}
                      </div>
                    )}

                    {Array.isArray(answerResult.limitations) && answerResult.limitations.length > 0 && (
                      <div className="text-xs leading-5 text-amber-200">
                        Limitations: {answerResult.limitations.map(displayValue).join(" · ")}
                      </div>
                    )}
                  </div>
                )}
              </Section>

              

<Section icon={CheckCircle2} title="Run Investigation Verification">
  <p className="mb-4 text-sm leading-6 text-slate-400">
    Request the backend verification process for the documents and information available in this investigation.
  </p>

  <button
    type="button"
    onClick={handleVerify}
    disabled={!canRunVerification}
    className="inline-flex w-full items-center justify-center gap-2 rounded-xl border border-cyan-300/20 bg-cyan-300/10 px-5 py-3 text-sm font-semibold text-cyan-200 transition hover:bg-cyan-300/15 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
  >
    {verifying ? (
      <LoaderCircle size={17} className="animate-spin" />
    ) : (
      <ShieldCheck size={17} />
    )}
    {verifying ? "Submitting verification..." : "Run verification"}
  </button>

  <p className="mt-3 text-xs leading-5 text-slate-400">
    {!documentsLoaded
      ? "Waiting for document information to load."
      : sectionErrors.documents
        ? "Unable to confirm document readiness. Refresh the workspace."
        : documents.length === 0
          ? "Upload at least one document before verification."
          : documents.length > 10
            ? "Verification supports a maximum of 10 documents."
            : uploadInProgress
              ? "Document upload is in progress."
              : processingInProgress ||
                  documents.some(
                    (document) =>
                      document.processing_status !== "completed"
                  )
                ? "Verification becomes available when every document has completed processing."
                : verifying
                  ? "Verification is in progress."
                  : "All documents are ready for verification."}
  </p>

  {verificationResult && (
    <div className="mt-5 space-y-4">
      <div className="rounded-xl border border-white/10 bg-[#0B1324] p-4">
        <h3 className="text-sm font-semibold text-white">
          Verification response
        </h3>
        <p className="mt-2 text-xs leading-5 text-slate-400">
          Results are based on the available documents and backend verification. They are not a legal ownership clearance.
        </p>
      </div>

      {verificationResult.valuation ? (
        <div className="rounded-xl border border-cyan-300/15 bg-[#0B1324] p-4">
          <h3 className="text-base font-semibold text-cyan-200">
            Land Valuation Analysis
          </h3>

          <p className="mt-2 text-xs text-slate-400">
            Status: {displayValue(verificationResult.valuation.status)}
          </p>

          {verificationResult.valuation.status === "not_calculated" ? (
            <div className="mt-4 rounded-lg border border-amber-400/20 bg-amber-400/5 p-3">
              <p className="text-sm font-medium text-amber-200">
                Valuation not calculated
              </p>
              <p className="mt-2 text-sm leading-6 text-slate-300">
                {displayValue(verificationResult.valuation.reason)}
              </p>
            </div>
          ) : (
            <>
              {verificationResult.valuation.result ? (
                <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  {[
                    ["Property area", "area"],
                    ["Area unit", "area_unit"],
                    ["Area in square yards", "area_sq_yards"],
                    ["Currency", "currency"],
                    ["Asking price", "asking_price"],
                    ["Asking rate per square yard", "asking_rate_per_sq_yard"],
                    ["Guideline value", "guideline_value"],
                    ["Estimated market value", "estimated_market_value"],
                  ].map(([label, key]) => (
                    <div
                      key={key}
                      className="rounded-lg border border-white/10 bg-white/[0.03] p-3"
                    >
                      <p className="text-xs text-slate-400">{label}</p>
                      <p className="mt-2 break-words text-sm font-semibold text-white">
                        {displayValue(
                          verificationResult.valuation.result[key]
                        )}
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="mt-4 text-sm text-slate-400">
                  Valuation result details were not included in the response.
                </p>
              )}

              {verificationResult.valuation.result?.limitations && (
                <div className="mt-4 rounded-lg border border-amber-400/20 bg-amber-400/5 p-3">
                  <h4 className="text-sm font-semibold text-amber-200">
                    Valuation limitations
                  </h4>
                  <div className="mt-2 text-xs leading-5 text-slate-300">
                    {Array.isArray(
                      verificationResult.valuation.result.limitations
                    )
                      ? verificationResult.valuation.result.limitations.map(
                          (item, index) => (
                            <p key={index} className="mb-1">
                              • {displayValue(item)}
                            </p>
                          )
                        )
                      : displayValue(
                          verificationResult.valuation.result.limitations
                        )}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      ) : (
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <p className="text-sm text-amber-200">
            Valuation details were not included in the verification response.
          </p>
        </div>
      )}
    </div>
  )}
</Section>


            </>
          )}

          {actionError && (
            <div role="alert" className="flex items-start gap-2 rounded-xl border border-red-400/20 bg-red-400/[0.06] p-4 text-sm text-red-300">
              <AlertCircle size={17} className="mt-0.5 shrink-0" />
              {actionError}
            </div>
          )}

          <div className="rounded-xl border border-amber-400/15 bg-amber-400/[0.04] p-4">
            <p className="text-xs leading-6 text-amber-100/80">
              Important: AI-extracted information, findings, checklist items and verification responses are informational evidence only. They do not independently establish legal ownership, title clearance, government approval or the absence of disputes. Confirm material details with the relevant official authorities and qualified professionals.
            </p>
          </div>
        </main>
      </div>
    </div>
  );
}
