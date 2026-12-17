import React, { useState } from "react";
import {
  ClipboardCheck,
  Upload,
  Building2,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function Approvals() {
  const [form, setForm] = useState({
    propertyType: "",
    location: "",
    district: "",
    approvalType: "",
    authority: "",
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

    // Actual approvals verification API integration is pending.
    alert(
      "Approval details captured. Verification will be connected after the backend API contract is confirmed."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400";

  return (
    <InvestigationLayout
      title="Approvals & Permissions"
      description="Provide property and approval details to prepare for checking applicable permissions."
      icon={ClipboardCheck}
      submitLabel="Submit for Approval Review"
      onSubmit={() =>
        document
          .getElementById("approvals-form")
          ?.requestSubmit()
      }
    >
      <form
        id="approvals-form"
        onSubmit={handleSubmit}
        className="space-y-5"
      >
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-300">
              Property Type *
            </label>

            <select
              className={inputClass}
              name="propertyType"
              value={form.propertyType}
              onChange={handleChange}
              required
            >
              <option value="">Select property type</option>
              <option value="Residential">Residential</option>
              <option value="Commercial">Commercial</option>
              <option value="Agricultural">Agricultural</option>
              <option value="Industrial">Industrial</option>
              <option value="Other">Other</option>
            </select>
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Approval Type *
            </label>

            <select
              className={inputClass}
              name="approvalType"
              value={form.approvalType}
              onChange={handleChange}
              required
            >
              <option value="">Select approval type</option>
              <option value="Layout Approval">Layout Approval</option>
              <option value="Building Permission">
                Building Permission
              </option>
              <option value="Land Conversion">
                Land Conversion
              </option>
              <option value="Environmental Clearance">
                Environmental Clearance
              </option>
              <option value="Other">Other</option>
            </select>
          </div>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-300">
            Property Location *
          </label>

          <input
            className={inputClass}
            name="location"
            value={form.location}
            onChange={handleChange}
            placeholder="Enter complete property location"
            required
          />
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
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
              Issuing Authority (if known)
            </label>

            <input
              className={inputClass}
              name="authority"
              value={form.authority}
              onChange={handleChange}
              placeholder="Enter authority name"
            />
          </div>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-300">
            Upload Approval Document (optional)
          </label>

          <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-[#0B1324] p-7 text-center transition hover:border-cyan-400/50">
            <Upload size={26} className="text-cyan-400" />

            <span className="mt-3 text-sm font-medium text-white">
              {form.document
                ? form.document.name
                : "Choose an approval document"}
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
            <Building2 size={17} className="text-cyan-400" />
            <p className="text-sm font-medium text-white">
              Approval verification
            </p>
          </div>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            Required permissions depend on the property type,
            location and applicable regulations. An unavailable
            approval record must not be treated as proof that
            approval was never granted.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}