import React, { useState } from "react";
import {
  ReceiptText,
  MapPin,
  Upload,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function TaxDetails() {
  const [form, setForm] = useState({
    propertyId: "",
    location: "",
    district: "",
    ownerName: "",
    taxYear: "",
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

    // Actual property-tax API integration is pending.
    alert(
      "Tax details captured. Verification will be connected after the backend API contract is confirmed."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400";

  return (
    <InvestigationLayout
      title="Property Tax Details"
      description="Provide property identification and tax information for a future property-tax record review."
      icon={ReceiptText}
      submitLabel="Submit Tax Details"
      onSubmit={() =>
        document
          .getElementById("tax-form")
          ?.requestSubmit()
      }
    >
      <form
        id="tax-form"
        onSubmit={handleSubmit}
        className="space-y-5"
      >
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-300">
              Property ID / Assessment Number *
            </label>

            <input
              className={inputClass}
              name="propertyId"
              value={form.propertyId}
              onChange={handleChange}
              placeholder="Enter property ID"
              required
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Tax Year *
            </label>

            <input
              className={inputClass}
              name="taxYear"
              value={form.taxYear}
              onChange={handleChange}
              placeholder="e.g. 2025-26"
              required
            />
          </div>
        </div>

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
              placeholder="Enter property address"
              required
            />
          </div>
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
              Owner Name (as per tax record)
            </label>

            <input
              className={inputClass}
              name="ownerName"
              value={form.ownerName}
              onChange={handleChange}
              placeholder="Enter recorded owner name"
            />
          </div>
        </div>

        <div>
          <label className="text-sm font-medium text-slate-300">
            Upload Property Tax Receipt (optional)
          </label>

          <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-[#0B1324] p-7 text-center transition hover:border-cyan-400/50">
            <Upload size={26} className="text-cyan-400" />

            <span className="mt-3 text-sm font-medium text-white">
              {form.document
                ? form.document.name
                : "Choose a tax receipt"}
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
          <p className="text-sm leading-6 text-slate-400">
            Tax payment receipts alone do not establish ownership
            or legal title. Tax status must be checked against
            relevant records, including the applicable authority
            and assessment period.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}