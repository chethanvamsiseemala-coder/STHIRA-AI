
import React, { useEffect, useRef, useState } from "react";
import {
  Upload,
  FileText,
  Image as ImageIcon,
  X,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
  RefreshCw,
  FileSearch,
} from "lucide-react";

import { apiRequest, apiUpload } from "../services/api";

const ACCEPTED_EXTENSIONS = [
  ".pdf",
  ".jpg",
  ".jpeg",
  ".png",
  ".webp",
];

const ACCEPTED_TYPES = [
  "application/pdf",
  "image/jpeg",
  "image/png",
  "image/webp",
];

function formatSize(bytes) {
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function displayValue(value) {
  if (value === null || value === undefined || value === "") {
    return "Not provided";
  }

  if (typeof value === "object") {
    return JSON.stringify(value, null, 2);
  }

  return String(value);
}

function toArray(value) {
  return Array.isArray(value) ? value : [];
}

export default function DocumentUploader({
  investigationId,
  maxFileSizeMB = 20,
  onUploadComplete,
  onUploadStateChange,
  onProcessingStateChange,
}) {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [consent, setConsent] = useState(false);

  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const [documentId, setDocumentId] = useState(null);
  const [uploadResponse, setUploadResponse] = useState(null);

  const [processing, setProcessing] = useState(false);
  const [processingStatus, setProcessingStatus] = useState("");
  const [processingStage, setProcessingStage] = useState("");
  const [processingReason, setProcessingReason] = useState("");
  const [ocrUsed, setOcrUsed] = useState(false);

  const [facts, setFacts] = useState([]);
  const [warnings, setWarnings] = useState([]);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const inputRef = useRef(null);
  const processingLock = useRef(false);

  useEffect(() => {
  onProcessingStateChange?.(processing);
}, [processing, onProcessingStateChange]);

  const maxBytes =
    Math.min(Number(maxFileSizeMB) || 20, 20) * 1024 * 1024;

  const isBusy = uploading || processing;

  function validateFile(selectedFile) {
    if (!selectedFile) {
      return "Please select a file.";
    }

    const extension = `.${selectedFile.name
      .split(".")
      .pop()
      .toLowerCase()}`;

    if (!ACCEPTED_EXTENSIONS.includes(extension)) {
      return "Unsupported file type. Upload PDF, JPG, JPEG, PNG or WEBP.";
    }

    if (
      selectedFile.type &&
      !ACCEPTED_TYPES.includes(selectedFile.type)
    ) {
      return "The selected file type is not supported.";
    }

    if (selectedFile.size > maxBytes) {
      return `File is too large. Maximum allowed size is ${Math.min(
        Number(maxFileSizeMB) || 20,
        20
      )} MB.`;
    }

    if (selectedFile.size === 0) {
      return "The selected file is empty.";
    }

    return "";
  }

  function selectFile(selectedFile) {
    setError("");
    setSuccess("");

    if (isBusy || documentId) return;

    const validationError = validateFile(selectedFile);

    if (validationError) {
      setFile(null);
      setError(validationError);
      return;
    }

    setFile(selectedFile);
    setConsent(false);
  }

  function handleInputChange(event) {
    selectFile(event.target.files?.[0]);
    event.target.value = "";
  }

  function handleDrop(event) {
    event.preventDefault();
    setDragging(false);

    if (isBusy || documentId) return;

    selectFile(event.dataTransfer.files?.[0]);
  }

  function removeFile() {
    if (isBusy) return;

    setFile(null);
    setConsent(false);
    setError("");
    setSuccess("");
    setUploadProgress(0);
  }

  async function handleUpload() {
    if (!investigationId) {
      setError(
        "A valid investigation ID is required before uploading."
      );
      return;
    }

    if (!file || isBusy || documentId) return;

    const validationError = validateFile(file);

    if (validationError) {
      setError(validationError);
      return;
    }

    setError("");
setSuccess("");
setUploading(true);
onUploadStateChange?.(true);
setUploadProgress(0);

    try {
      const formData = new FormData();

      formData.append("investigation_id", investigationId);
      formData.append("file", file);

      const response = await apiUpload(
        "/documents/upload",
        formData,
        setUploadProgress
      );

      if (!response?.document_id) {
        throw new Error(
          "Upload response did not contain document_id."
        );
      }

      setDocumentId(response.document_id);
      setUploadResponse(response);
      setProcessingStatus(
        response.processing_status || "uploaded"
      );
      setSuccess("Document uploaded successfully.");

      onUploadComplete?.(response.document_id, response);
    } catch (uploadError) {
      setError(
        uploadError.message || "Document upload failed."
      );
    } finally {
  setUploading(false);
  onUploadStateChange?.(false);
}
  }

  async function startProcessing(consentAlreadyConfirmed = false) {
    if (
      !documentId ||
      (!consent && !consentAlreadyConfirmed) ||
      processingLock.current
    ) {
      return;
    }

    processingLock.current = true;

    setError("");
    setSuccess("");
    setProcessingReason("");
    setProcessingStage("");

    try {
      const response = await apiRequest(
        `/documents/${encodeURIComponent(documentId)}/process`,
        { method: "POST" }
      );

      setProcessingStatus(
        response?.processing_status || "processing"
      );

      setProcessing(true);
    } catch (processingError) {
      processingLock.current = false;
      setProcessing(false);
      setProcessingStatus("failed");

      setError(
        `Could not start document processing: ${processingError.message}`
      );
    }
  }

  // Poll the processing-status endpoint every 3 seconds.
  useEffect(() => {
    if (!documentId || !processing) {
      return undefined;
    }

    let active = true;
    let requestInProgress = false;

    async function checkStatus() {
      if (!active || requestInProgress) return;

      requestInProgress = true;

      try {
        const response = await apiRequest(
          `/documents/${encodeURIComponent(
            documentId
          )}/processing-status`
        );

        if (!active) return;

        const status = String(
          response?.processing_status || ""
        ).toLowerCase();

        setProcessingStage(response?.stage || "");
        setProcessingReason(response?.reason || "");
        setOcrUsed(Boolean(response?.ocr_used));
        setWarnings(toArray(response?.warnings));

        if (status === "completed") {
          setProcessingStatus("completed");

          try {
            const factsResponse = await apiRequest(
              `/documents/${encodeURIComponent(documentId)}/facts`
            );

            if (!active) return;

            if (!Array.isArray(factsResponse)) {
              throw new Error(
                "The facts endpoint returned an unexpected response."
              );
            }

            setFacts(factsResponse);
            setSuccess("Document processing completed.");
            setError("");
          } catch (factsError) {
            if (!active) return;

            setError(
              `Processing completed, but extracted facts could not be loaded: ${factsError.message}`
            );
          }

          if (!active) return;

          setProcessing(false);
          processingLock.current = false;
        } else if (status === "failed") {
          setProcessingStatus("failed");
          setProcessing(false);
          processingLock.current = false;

          setError(
            response?.reason ||
              "Document processing failed. Please review the details and retry if appropriate."
          );
        } else if (status === "ocr_required") {
          setProcessingStatus("ocr_required");
          setProcessing(false);
          processingLock.current = false;

          setError(
            response?.reason ||
              "Additional OCR processing is required. This document has not completed extraction."
          );
        } else if (
          status === "uploaded" ||
          status === "processing"
        ) {
          setProcessingStatus(status);
          setError("");
        } else {
          // Unknown status: keep polling instead of declaring failure.
          setError(
            `Unexpected processing status received: ${
              status || "empty"
            }. Checking again automatically.`
          );
        }
      } catch (statusError) {
        if (!active) return;

        // A temporary status request error does not prove that
        // document processing itself has failed.
        setError(
          `Unable to retrieve processing status. Retrying automatically: ${statusError.message}`
        );
      } finally {
        requestInProgress = false;
      }
    }

    checkStatus();

    const interval = setInterval(checkStatus, 3000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [documentId, processing]);

  async function resetForRetry() {
    if (!documentId || processing || processingLock.current) {
      return;
    }

    setError("");
    setSuccess("");
    setFacts([]);
    setWarnings([]);
    setProcessingReason("");
    setProcessingStage("");
    setConsent(true);

    await startProcessing(true);
  }

  function resetUploader() {
    if (isBusy) return;

    setFile(null);
    setConsent(false);
    setDocumentId(null);
    setUploadResponse(null);
    setUploadProgress(0);

    setProcessingStatus("");
    setProcessingStage("");
    setProcessingReason("");
    setOcrUsed(false);

    setFacts([]);
    setWarnings([]);

    setError("");
    setSuccess("");

    processingLock.current = false;
  }

  return (
    <section className="space-y-5 rounded-2xl border border-white/10 bg-[#101B30]/70 p-5 text-white sm:p-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl border border-cyan-300/20 bg-cyan-300/10 p-3 text-cyan-300">
          <FileText size={21} />
        </div>

        <div>
          <h3 className="font-semibold">
            Property Document Upload
          </h3>
          <p className="mt-1 text-xs text-slate-400">
            Upload a supporting document for this investigation.
          </p>
        </div>
      </div>

      {!documentId && (
        <div
          onDragOver={(event) => {
            event.preventDefault();
            if (!isBusy) setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          onClick={() => {
            if (!isBusy) inputRef.current?.click();
          }}
          onKeyDown={(event) => {
            if (
              !isBusy &&
              (event.key === "Enter" || event.key === " ")
            ) {
              event.preventDefault();
              inputRef.current?.click();
            }
          }}
          role="button"
          tabIndex={isBusy ? -1 : 0}
          className={`cursor-pointer rounded-2xl border-2 border-dashed p-7 text-center transition sm:p-10 ${
            dragging
              ? "border-cyan-300 bg-cyan-300/10"
              : "border-white/15 bg-[#0B1324]/70 hover:border-cyan-300/50"
          } ${isBusy ? "cursor-not-allowed opacity-60" : ""}`}
        >
          <Upload
            className="mx-auto text-cyan-300"
            size={30}
          />

          <p className="mt-4 text-sm font-semibold">
            Drag and drop your document here
          </p>

          <p className="mt-2 text-xs text-slate-400">
            or click to browse files
          </p>

          <p className="mt-4 text-xs text-slate-500">
            PDF, JPG, JPEG, PNG, WEBP · Maximum{" "}
            {Math.min(Number(maxFileSizeMB) || 20, 20)} MB
          </p>

          <input
            ref={inputRef}
            type="file"
            onClick={(event) => event.stopPropagation()}
            accept=".pdf,.jpg,.jpeg,.png,.webp,application/pdf,image/jpeg,image/png,image/webp"
            className="hidden"
            onChange={handleInputChange}
            disabled={isBusy}
          />
        </div>
      )}

      {file && !documentId && (
        <div className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#0B1324] p-4">
          <div className="flex min-w-0 items-center gap-3">
            {file.type === "application/pdf" ? (
              <FileText className="shrink-0 text-cyan-300" />
            ) : (
              <ImageIcon className="shrink-0 text-cyan-300" />
            )}

            <div className="min-w-0">
              <p className="truncate text-sm font-medium">
                {file.name}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {formatSize(file.size)}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={removeFile}
            disabled={isBusy}
            aria-label="Remove selected file"
            className="rounded-lg p-2 text-slate-400 hover:bg-white/10 hover:text-red-300 disabled:opacity-40"
          >
            <X size={18} />
          </button>
        </div>
      )}

      {file && !documentId && (
        <button
          type="button"
          onClick={handleUpload}
          disabled={!investigationId || uploading}
          className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 px-5 py-3 text-sm font-semibold text-[#06111E] transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-40"
        >
          {uploading ? (
            <>
              <LoaderCircle
                size={17}
                className="animate-spin"
              />
              Uploading...
            </>
          ) : (
            <>
              <Upload size={17} />
              Upload Document
            </>
          )}
        </button>
      )}

      {uploading && (
        <div className="space-y-2">
          <div className="flex justify-between text-xs text-slate-400">
            <span>Uploading document...</span>
            <span>{uploadProgress}%</span>
          </div>

          <div className="h-2 overflow-hidden rounded-full bg-white/10">
            <div
              className="h-full rounded-full bg-cyan-300 transition-all"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
        </div>
      )}

      {documentId && (
        <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/5 p-4">
          <div className="flex items-center gap-2 text-emerald-300">
            <CheckCircle2 size={18} />
            <span className="text-sm font-semibold">
              Document uploaded
            </span>
          </div>

          <p className="mt-2 break-all text-xs text-slate-400">
            Document ID: {documentId}
          </p>

          {uploadResponse?.file_name && (
            <p className="mt-2 text-xs text-slate-400">
              File: {uploadResponse.file_name}
            </p>
          )}
        </div>
      )}

      {documentId &&
        !["completed", "ocr_required"].includes(processingStatus) && (
          <div className="rounded-xl border border-white/10 bg-[#0B1324] p-4">
            <label className="flex cursor-pointer items-start gap-3">
              <input
                type="checkbox"
                checked={consent}
                onChange={(event) =>
                  setConsent(event.target.checked)
                }
                disabled={processing}
                className="mt-1 accent-cyan-300"
              />

              <span>
                <span className="block text-sm font-medium text-white">
                  I consent to AI document processing
                </span>

                <span className="mt-1 block text-xs leading-5 text-slate-400">
                  I authorize this document to be processed by STHIRA AI
                  for extracting relevant information for this investigation.
                </span>
              </span>
            </label>

            <button
              type="button"
              onClick={startProcessing}
              disabled={!consent || processing}
              className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 px-4 py-3 text-sm font-semibold text-[#06111E] hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {processing ? (
                <>
                  <LoaderCircle
                    className="animate-spin"
                    size={17}
                  />
                  Processing document...
                </>
              ) : (
                <>
                  <FileSearch size={17} />
                  Start AI processing
                </>
              )}
            </button>
          </div>
        )}

      {processing && (
        <div className="flex items-center gap-3 rounded-xl border border-blue-400/20 bg-blue-400/5 p-4 text-sm text-blue-200">
          <LoaderCircle
            className="animate-spin"
            size={19}
          />

          <div>
            <p className="font-medium">Processing document</p>
            <p className="mt-1 text-xs text-slate-400">
              Status: {processingStatus}
            </p>

            {processingStage && (
              <p className="mt-1 text-xs text-slate-400">
                Stage: {processingStage}
              </p>
            )}
          </div>
        </div>
      )}

      {processingStatus === "failed" && (
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <p className="text-sm font-semibold text-amber-300">
            Processing could not be completed.
          </p>

          {processingReason && (
            <p className="mt-2 text-xs leading-5 text-slate-400">
              {processingReason}
            </p>
          )}

          <button
            type="button"
            onClick={resetForRetry}
            className="mt-3 inline-flex items-center gap-2 rounded-lg border border-amber-300/20 px-3 py-2 text-xs text-amber-200 hover:bg-amber-300/10"
          >
            <RefreshCw size={14} />
            Retry processing
          </button>
        </div>
      )}

      {processingStatus === "ocr_required" && (
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <p className="text-sm font-semibold text-amber-300">
            Additional OCR processing required
          </p>

          <p className="mt-2 text-xs leading-5 text-slate-400">
            The backend has indicated that this document needs additional
            OCR handling. Extraction is not marked as completed.
          </p>

          {processingReason && (
            <p className="mt-2 text-xs leading-5 text-slate-400">
              Details: {processingReason}
            </p>
          )}
        </div>
      )}

      {processingStatus === "completed" && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-400/20 bg-emerald-400/5 p-4 text-sm text-emerald-300">
          <CheckCircle2 size={18} />
          Document processing completed.
        </div>
      )}

      {processingStatus === "completed" && (
        <div className="rounded-xl border border-white/10 bg-[#0B1324] p-4">
          <p className="text-sm font-medium text-white">
            Processing information
          </p>

          <p className="mt-2 text-xs text-slate-400">
            OCR used: {ocrUsed ? "Yes" : "No"}
          </p>

          {processingStage && (
            <p className="mt-1 text-xs text-slate-400">
              Final stage: {processingStage}
            </p>
          )}
        </div>
      )}

      {facts.length > 0 && (
        <div className="space-y-4">
          <h4 className="font-semibold text-white">
            Extracted information
          </h4>

          {facts.map((fact, index) => (
            <article
              key={`${fact.field_name || "fact"}-${index}`}
              className="rounded-xl border border-white/10 bg-[#0B1324] p-4"
            >
              <p className="text-sm font-semibold text-cyan-200">
                {fact.field_name || `Fact ${index + 1}`}
              </p>

              <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-200">
                {displayValue(fact.raw_value)}
              </p>

              <div className="mt-3 space-y-2 border-t border-white/10 pt-3">
                {fact.page_number !== null &&
                  fact.page_number !== undefined && (
                    <p className="text-xs text-cyan-300">
                      Page {fact.page_number}
                    </p>
                  )}

                {fact.supporting_quote && (
                  <blockquote className="border-l-2 border-cyan-300/50 pl-3 text-xs italic leading-5 text-slate-400">
                    {fact.supporting_quote}
                  </blockquote>
                )}

                {fact.extraction_method && (
                  <p className="text-xs text-slate-500">
                    Extraction method: {fact.extraction_method}
                  </p>
                )}
              </div>
            </article>
          ))}
        </div>
      )}

      {warnings.length > 0 && (
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <h4 className="text-sm font-semibold text-amber-300">
            Processing warnings
          </h4>

          <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-slate-300">
            {warnings.map((item, index) => (
              <li key={index}>{displayValue(item)}</li>
            ))}
          </ul>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-xl border border-red-400/20 bg-red-400/5 p-4 text-sm text-red-300"
        >
          <AlertCircle
            className="mt-0.5 shrink-0"
            size={17}
          />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <p className="text-sm text-emerald-300">{success}</p>
      )}

      {uploadResponse && documentId && (
        <button
          type="button"
          onClick={resetUploader}
          disabled={isBusy}
          className="text-xs text-slate-400 underline underline-offset-4 hover:text-cyan-300 disabled:opacity-40"
        >
          Upload another document
        </button>
      )}
    </section>
  );
}
