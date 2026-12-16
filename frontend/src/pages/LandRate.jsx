import React, { useState } from "react";
import {
  ChartNoAxesCombined,
  MapPin,
  Ruler,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";

export default function LandRate() {
  const [form, setForm] = useState({
    location: "",
    district: "",
    mandal: "",
    village: "",
    propertyType: "",
    area: "",
    areaUnit: "Square Yards",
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

    // Actual land-rate API integration is pending.
    alert(
      "Property details captured. Land rate analysis will be connected after the backend API contract is confirmed."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400";

  return (
    <InvestigationLayout
      title="Land Rate Analysis"
      description="Provide property details to prepare for a location-based land rate analysis."
      icon={ChartNoAxesCombined}
      submitLabel="Analyse Land Rate"
      onSubmit={() =>
        document
          .getElementById("land-rate-form")
          ?.requestSubmit()
      }
    >
      <form
        id="land-rate-form"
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
              placeholder="Enter property address or location"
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
              Village / Locality
            </label>
            <input
              className={inputClass}
              name="village"
              value={form.village}
              onChange={handleChange}
              placeholder="Enter village or locality"
            />
          </div>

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
              <option value="Agricultural Land">
                Agricultural Land
              </option>
              <option value="Residential Plot">
                Residential Plot
              </option>
              <option value="Commercial Land">
                Commercial Land
              </option>
              <option value="Industrial Land">
                Industrial Land
              </option>
              <option value="Other">Other</option>
            </select>
          </div>
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-300">
              Property Area *
            </label>
            <div className="relative">
              <Ruler
                size={18}
                className="absolute left-4 top-5 text-slate-500"
              />
              <input
                className={`${inputClass} pl-11`}
                type="number"
                min="0.01"
                step="any"
                name="area"
                value={form.area}
                onChange={handleChange}
                placeholder="Enter area"
                required
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-slate-300">
              Area Unit *
            </label>
            <select
              className={inputClass}
              name="areaUnit"
              value={form.areaUnit}
              onChange={handleChange}
            >
              <option value="Square Yards">Square Yards</option>
              <option value="Square Feet">Square Feet</option>
              <option value="Acres">Acres</option>
              <option value="Cents">Cents</option>
              <option value="Hectares">Hectares</option>
            </select>
          </div>
        </div>

        <div className="rounded-xl border border-cyan-400/15 bg-cyan-400/5 p-4">
          <p className="text-sm leading-6 text-slate-400">
            Analysis results depend on available location-specific
            evidence and applicable records. An estimated value is
            not a guaranteed transaction price or official valuation.
          </p>
        </div>
      </form>
    </InvestigationLayout>
  );
}