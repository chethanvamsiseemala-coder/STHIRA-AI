
import React from "react";
import {
  MapPinned,
  Search,
  Info,
  Map,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function LandCredibility() {
  function handleSubmit(event) {
    event.preventDefault();

    // Connect to the government verification API
    // after the backend contract is confirmed.
    alert(
      "Land credibility form is ready. Government verification integration is pending."
    );
  }

  return (
    <InvestigationLayout
      title="Verify Land Credibility"
      description="Provide the property's location and survey details to prepare a land-record verification request."
      icon={MapPinned}
      submitLabel="Verify Land Details"
      onSubmit={() => {
        document
          .getElementById("land-credibility-form")
          ?.requestSubmit();
      }}
    >
      <form
        id="land-credibility-form"
        onSubmit={handleSubmit}
        className="space-y-6"
      >
        <div>
          <label className="mb-2 block text-sm font-medium text-slate-200">
            State
          </label>
          <input
            type="text"
            value="Andhra Pradesh"
            readOnly
            className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-slate-300 outline-none"
          />
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-200">
              District *
            </label>
            <input
              name="district"
              type="text"
              placeholder="Enter district"
              required
              className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-white outline-none transition focus:border-cyan-400"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-200">
              Mandal *
            </label>
            <input
              name="mandal"
              type="text"
              placeholder="Enter mandal"
              required
              className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-white outline-none transition focus:border-cyan-400"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-200">
              Village *
            </label>
            <input
              name="village"
              type="text"
              placeholder="Enter village"
              required
              className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-white outline-none transition focus:border-cyan-400"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-200">
              Survey Number *
            </label>
            <input
              name="surveyNumber"
              type="text"
              placeholder="Enter survey number"
              required
              className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-white outline-none transition focus:border-cyan-400"
            />
          </div>
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium text-slate-200">
            Sub-division Number (if applicable)
          </label>
          <input
            name="subdivisionNumber"
            type="text"
            placeholder="Enter sub-division number"
            className="w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-white outline-none transition focus:border-cyan-400"
          />
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium text-slate-200">
            Additional Property Details
          </label>
          <textarea
            name="additionalDetails"
            rows={3}
            placeholder="Enter any additional location or property details..."
            className="w-full resize-y rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-white outline-none transition focus:border-cyan-400"
          />
        </div>

        <div className="flex gap-3 rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <Info className="mt-0.5 shrink-0 text-amber-400" size={19} />
          <p className="text-sm leading-6 text-slate-400">
            These details are user-provided and have not yet been
            verified against official land records. A missing record
            or unavailable source does not establish ownership or
            prove that a property is safe.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}