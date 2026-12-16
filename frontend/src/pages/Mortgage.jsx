import React, { useState } from "react";
import {
  Landmark,
  MapPin,
  Upload,
  FileSearch,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function Mortgage() {
  const [form, setForm] = useState({
    location: "",
    surveyNumber: "",
    district: "",
    mandal: "",
    village: "",
    ownerName: "",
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

    // Actual mortgage and encumbrance API integration is pending.
    alert(
      "Property details captured. Mortgage verification will be connected after the backend API contract is confirmed."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400";

  return (
    <InvestigationLayout
      title="Mortgage & Encumbrance Check"
      description="Provide property identifiers and supporting records to prepare for checking registered encumbrances."
      icon={Landmark}
      submitLabel="Submit for Mortgage Check"
      onSubmit={() =>
        document
          .getElementById("mortgage-form")
          ?.requestSubmit()
      }
    >
      <form
        id="mortgage-form"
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
              placeholder="Enter complete property location"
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
            Recorded Owner Name (optional)
          </label>

          <input
            className={inputClass}
            name="ownerName"
            value={form.ownerName}
            onChange={handleChange}
            placeholder="Enter owner name if available"
          />
        </div>

        <div>
          <label className="text-sm font-medium text-slate-300">
            Upload Encumbrance Certificate (optional)
          </label>

          <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-white/15 bg-[#0B1324] p-7 text-center transition hover:border-cyan-400/50">
            <Upload size={26} className="text-cyan-400" />

            <span className="mt-3 text-sm font-medium text-white">
              {form.document
                ? form.document.name
                : "Choose an EC or supporting document"}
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
            <FileSearch size={17} className="text-cyan-400" />

            <p className="text-sm font-medium text-white">
              Encumbrance verification notice
            </p>
          </div>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            An Encumbrance Certificate covers the records available
            within its scope and period. It may not reveal every
            possible claim, dispute or unregistered interest.
            Missing records are not proof that a property is
            mortgage-free.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}