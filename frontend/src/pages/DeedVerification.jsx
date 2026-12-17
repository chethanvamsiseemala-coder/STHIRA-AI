import React, { useState } from "react";
import {
  FileCheck2,
  Upload,
  FileText,
  MapPin,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function DeedVerification() {
  const [form, setForm] = useState({
    deedType: "",
    documentNumber: "",
    registrationYear: "",
    registrationOffice: "",
    district: "",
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

    // Actual deed verification API integration is pending.
    alert(
      "Deed details captured. Verification will be connected after the backend API contract is confirmed."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400";

  return (
    <InvestigationLayout
      title="Sale / Agreement Deed Verification"
      description="Provide registration details and a supporting deed document for verification preparation."
      icon={FileCheck2}
      submitLabel="Submit Deed for Verification"
      onSubmit={() =>
        document
          .getElementById("deed-form")
          ?.requestSubmit()
      }
    >
      <form
        id="deed-form"
        onSubmit={handleSubmit}
        className="space-y-5"
      >
        <div>
          <label className="text-sm font-medium text-slate-300">
            Document Type *
          </label>

          <select
            className={inputClass}
            name="deedType"
            value={form.deedType}
            onChange={handleChange}
            required
          >
            <option value="">Select document type</option>
            <option value="Sale Deed">Sale Deed</option>
            <option value="Agreement of Sale">
              Agreement of Sale
            </option>
            <option value="Gift Deed">Gift Deed</option>
            <option value="Partition Deed">Partition Deed</option>
            <option value="Settlement Deed">Settlement Deed</option>
            <option value="Other">Other</option>
          </select>
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-300">
              Document Number *
            </label>

            <input
              className={inputClass}
              name="documentNumber"
              value={form.documentNumber}
              onChange={handleChange}
              placeholder="Enter document number"
              required
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Registration Year *
            </label>

            <input
              className={inputClass}
              type="number"
              min="1900"
              max={new Date().getFullYear()}
              name="registrationYear"
              value={form.registrationYear}
              onChange={handleChange}
              placeholder="e.g. 2024"
              required
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Registration Office *
            </label>

            <input
              className={inputClass}
              name="registrationOffice"
              value={form.registrationOffice}
              onChange={handleChange}
              placeholder="Enter Sub-Registrar Office"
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
        </div>

        <div>
          <label className="text-sm font-medium text-slate-300">
            Upload Deed Document *
          </label>

          <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-[#0B1324] p-7 text-center transition hover:border-cyan-400/50">
            <Upload size={26} className="text-cyan-400" />

            <span className="mt-3 text-sm font-medium text-white">
              {form.document
                ? form.document.name
                : "Choose your deed document"}
            </span>

            <span className="mt-1 text-xs text-slate-500">
              PDF, JPG or PNG · Maximum 10 MB
            </span>

            <input
              type="file"
              accept=".pdf,.jpg,.jpeg,.png"
              className="hidden"
              required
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
            <MapPin size={17} className="text-cyan-400" />
            <p className="text-sm font-medium text-white">
              Document verification notice
            </p>
          </div>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            Uploaded documents must be checked against available
            registration evidence. Document submission alone does
            not establish authenticity or legal validity.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}