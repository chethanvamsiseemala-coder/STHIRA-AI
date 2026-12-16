import React, { useState } from "react";
import {
  Scale,
  MapPin,
  FileText,
  Upload,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function LegalStatus() {
  const [form, setForm] = useState({
    location: "",
    surveyNumber: "",
    district: "",
    mandal: "",
    village: "",
    document: null,
  });

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  function handleSubmit(event) {
    event.preventDefault();

    // Backend legal-status integration is pending.
    alert(
      "Property details captured. Legal status investigation will be connected after the backend API contract is confirmed."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400";

  return (
    <InvestigationLayout
      title="Legal Status Verification"
      description="Submit property identifiers and supporting documents to prepare for a legal-status review."
      icon={Scale}
      submitLabel="Submit for Legal Review"
      onSubmit={() =>
        document
          .getElementById("legal-status-form")
          ?.requestSubmit()
      }
    >
      <form
        id="legal-status-form"
        onSubmit={handleSubmit}
        className="space-y-5"
      >
        <div>
          <label className="text-sm font-medium text-slate-300">
            Property Location *
          </label>

          <div className="relative">
            <MapPin
              size={18}
              className="absolute left-4 top-5 text-slate-500"
            />

            <input
              className={`${inputClass} pl-11`}
              name="location"
              value={form.location}
              onChange={handleChange}
              placeholder="Enter complete property address"
              required
            />
          </div>
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-300">
              Survey Number *
            </label>

            <input
              className={inputClass}
              name="surveyNumber"
              value={form.surveyNumber}
              onChange={handleChange}
              placeholder="Enter survey number"
              required
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              District *
            </label>

            <input
              className={inputClass}
              name="district"
              value={form.district}
              onChange={handleChange}
              placeholder="Enter district"
              required
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Mandal
            </label>

            <input
              className={inputClass}
              name="mandal"
              value={form.mandal}
              onChange={handleChange}
              placeholder="Enter mandal"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Village
            </label>

            <input
              className={inputClass}
              name="village"
              value={form.village}
              onChange={handleChange}
              placeholder="Enter village"
            />
          </div>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-300">
            Supporting Document
          </label>

          <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-[#0B1324] p-7 text-center transition hover:border-cyan-400/50">
            <Upload size={25} className="text-cyan-400" />

            <span className="mt-3 text-sm font-medium text-white">
              {form.document
                ? form.document.name
                : "Choose a document to upload"}
            </span>

            <span className="mt-1 text-xs text-slate-500">
              PDF, JPG or PNG · Maximum 10 MB
            </span>

            <input
              type="file"
              accept=".pdf,.jpg,.jpeg,.png"
              className="hidden"
              onChange={(event) =>
                setForm((previous) => ({
                  ...previous,
                  document: event.target.files?.[0] || null,
                }))
              }
            />
          </label>
        </div>

        <div className="rounded-xl border border-cyan-400/15 bg-cyan-400/5 p-4">
          <div className="flex items-center gap-2">
            <FileText size={17} className="text-cyan-400" />
            <p className="text-sm font-medium text-white">
              Evidence-based verification
            </p>
          </div>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            A missing or inaccessible record does not establish
            that a property is legally clear. Findings must be
            supported by available records and evidence.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}