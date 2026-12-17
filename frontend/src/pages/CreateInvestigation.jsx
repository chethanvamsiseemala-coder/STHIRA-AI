
import React, { useState } from "react";
import {
  Building2,
  MapPin,
  FileText,
  AlertCircle,
  CheckCircle2,
} from "lucide-react";

import InvestigationLayout from "../components/InvestigationLayout";
import DocumentUploader from "../components/DocumentUploader";
import { apiRequest } from "../services/api";

const propertyTypes = [
  { value: "agricultural_land", label: "Agricultural Land" },
  { value: "open_plot", label: "Open Plot" },
  { value: "apartment", label: "Apartment" },
  { value: "independent_house", label: "Independent House" },
  { value: "commercial", label: "Commercial Property" },
];

const investigationTypes = [
  { value: "full_investigation", label: "Full Investigation" },
  { value: "land_credibility", label: "Land Credibility" },
  { value: "land_rate", label: "Land Rate" },
  { value: "legal_status", label: "Legal Status" },
  { value: "deed_verification", label: "Deed Verification" },
  { value: "approvals", label: "Approvals" },
  { value: "tax", label: "Tax Details" },
  { value: "mortgage", label: "Mortgage Check" },
];

const extentUnits = [
  { value: "square_yards", label: "Square Yards" },
  { value: "square_feet", label: "Square Feet" },
  { value: "square_metres", label: "Square Metres" },
  { value: "acres", label: "Acres" },
  { value: "cents", label: "Cents" },
  { value: "hectares", label: "Hectares" },
];

const inputClass =
  "w-full rounded-xl border border-white/10 bg-[#0B1324] px-4 py-3 text-sm text-white outline-none transition focus:border-cyan-400 disabled:cursor-not-allowed disabled:opacity-60";

const labelClass =
  "mb-2 block text-sm font-medium text-slate-200";

export default function CreateInvestigation() {
  const [form, setForm] = useState({
    property_name: "",
    property_type: "open_plot",
    state: "Andhra Pradesh",
    district: "",
    village: "",
    survey_number: "",
    extent: "",
    extent_unit: "",
    investigation_type: "full_investigation",
  });

  const [propertyId, setPropertyId] = useState(null);
  const [investigationId, setInvestigationId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const updateField = (event) => {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  };

  async function handleSubmit(event) {
    event.preventDefault();

    if (loading || investigationId) return;

    setError("");

    const hasExtent = form.extent.trim() !== "";
    const hasExtentUnit = form.extent_unit !== "";

    // Extent and unit must either both be provided or both omitted.
    if (hasExtent !== hasExtentUnit) {
      setError(
        "Please provide both property extent and extent unit, or leave both empty."
      );
      return;
    }

    let extentValue;

    if (hasExtent && hasExtentUnit) {
      extentValue = Number(form.extent);

      if (!Number.isFinite(extentValue) || extentValue <= 0) {
        setError(
          "Property extent must be a valid number greater than zero."
        );
        return;
      }
    }

    setLoading(true);

    try {
      let currentPropertyId = propertyId;

      // Step 1: Create the property only once.
      if (!currentPropertyId) {
        const propertyPayload = {
          property_name: form.property_name.trim(),
          property_type: form.property_type,
          state: form.state,
          district: form.district.trim(),
          village: form.village.trim(),
          survey_number: form.survey_number.trim(),
        };

        // Include extent fields only when both are provided.
        if (hasExtent && hasExtentUnit) {
          propertyPayload.extent = extentValue;
          propertyPayload.extent_unit = form.extent_unit;
        }

        const propertyResponse = await apiRequest("/properties", {
          method: "POST",
          body: JSON.stringify(propertyPayload),
        });

        if (!propertyResponse?.id) {
          throw new Error(
            "Property creation response did not contain a property ID."
          );
        }

        currentPropertyId = propertyResponse.id;
        setPropertyId(currentPropertyId);
      }

      // Step 2: Create an investigation for that property.
      const investigationResponse = await apiRequest(
        "/investigations",
        {
          method: "POST",
          body: JSON.stringify({
            property_id: currentPropertyId,
            investigation_type: form.investigation_type,
          }),
        }
      );

      if (!investigationResponse?.investigation_id) {
        throw new Error(
          "Investigation creation response did not contain an investigation ID."
        );
      }

      setInvestigationId(investigationResponse.investigation_id);
    } catch (requestError) {
      setError(
        requestError.message ||
          "Unable to create the investigation. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <InvestigationLayout
      title="Start Property Investigation"
      description="Enter the property's details and select the investigation you want to perform. You can upload supporting documents after the investigation is created."
      icon={Building2}
      submitLabel={
        propertyId
          ? "Retry Investigation Creation"
          : "Create Property & Investigation"
      }
      loading={loading}
      onSubmit={() => {
        document
          .getElementById("create-investigation-form")
          ?.requestSubmit();
      }}
      notice="Property details are user-provided information. They are not verified merely by creating an investigation."
    >
      {investigationId ? (
        <div className="space-y-6">
          <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/[0.06] p-4">
            <div className="flex items-start gap-3">
              <CheckCircle2
                size={21}
                className="mt-0.5 shrink-0 text-emerald-400"
              />
              <div>
                <h3 className="font-semibold text-emerald-300">
                  Investigation created
                </h3>
                <p className="mt-1 text-sm leading-6 text-slate-400">
                  Your investigation has been created. You can now upload
                  relevant property documents for processing.
                </p>
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-white/10 bg-[#0B1324] p-4">
            <p className="text-xs text-slate-500">Investigation ID</p>
            <p className="mt-2 break-all font-mono text-sm text-cyan-300">
              {investigationId}
            </p>
          </div>

          <DocumentUploader investigationId={investigationId} />
                  <Link
                    to={`/investigations/${investigationId}`}
                    className="inline-flex w-full items-center justify-center rounded-xl border border-cyan-300/20 bg-cyan-300/10 px-5 py-3 text-sm font-semibold text-cyan-200 transition hover:bg-cyan-300/15"
                  >
                    Open Investigation Workspace
                  </Link>
        </div>
      ) : (
        <form
          id="create-investigation-form"
          onSubmit={handleSubmit}
          className="space-y-6"
        >
          {error && (
            <div
              role="alert"
              className="flex items-start gap-3 rounded-xl border border-red-400/20 bg-red-400/[0.06] p-4"
            >
              <AlertCircle
                size={19}
                className="mt-0.5 shrink-0 text-red-400"
              />
              <p className="text-sm leading-6 text-red-300">{error}</p>
            </div>
          )}

          {propertyId && (
            <div className="rounded-xl border border-amber-400/20 bg-amber-400/[0.05] p-4">
              <p className="text-sm leading-6 text-amber-300">
                Property created successfully. Investigation creation did
                not finish, so retrying will reuse the existing property.
              </p>
              <p className="mt-2 break-all font-mono text-xs text-slate-400">
                Property ID: {propertyId}
              </p>
            </div>
          )}

          <fieldset
            disabled={loading || Boolean(propertyId)}
            className="space-y-6"
          >
            <div>
              <div className="mb-5 flex items-center gap-2">
                <Building2 size={18} className="text-cyan-300" />
                <h3 className="font-semibold text-white">
                  Property Information
                </h3>
              </div>

              <div className="space-y-5">
                <div>
                  <label className={labelClass}>
                    Property Name *
                  </label>
                  <input
                    name="property_name"
                    value={form.property_name}
                    onChange={updateField}
                    placeholder="Enter a name for this property"
                    required
                    maxLength={150}
                    className={inputClass}
                  />
                </div>

                <div>
                  <label className={labelClass}>
                    Property Type *
                  </label>
                  <select
                    name="property_type"
                    value={form.property_type}
                    onChange={updateField}
                    className={inputClass}
                  >
                    {propertyTypes.map((item) => (
                      <option key={item.value} value={item.value}>
                        {item.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className={labelClass}>State *</label>
                  <input
                    name="state"
                    value={form.state}
                    readOnly
                    className={`${inputClass} cursor-not-allowed text-slate-400`}
                  />
                </div>

                <div className="grid gap-5 sm:grid-cols-2">
                  <div>
                    <label className={labelClass}>District *</label>
                    <input
                      name="district"
                      value={form.district}
                      onChange={updateField}
                      placeholder="e.g. Krishna"
                      required
                      className={inputClass}
                    />
                  </div>

                  <div>
                    <label className={labelClass}>Village *</label>
                    <input
                      name="village"
                      value={form.village}
                      onChange={updateField}
                      placeholder="Enter village"
                      required
                      className={inputClass}
                    />
                  </div>
                </div>

                <div>
                  <label className={labelClass}>
                    Survey Number *
                  </label>
                  <input
                    name="survey_number"
                    value={form.survey_number}
                    onChange={updateField}
                    placeholder="e.g. 125/2"
                    required
                    className={inputClass}
                  />
                </div>

                <div className="grid gap-5 sm:grid-cols-2">
                  <div>
                    <label className={labelClass}>
                      Property Extent
                    </label>
                    <input
                      name="extent"
                      type="number"
                      min="0.01"
                      step="any"
                      value={form.extent}
                      onChange={updateField}
                      placeholder="Enter extent (optional)"
                      className={inputClass}
                    />
                  </div>

                  <div>
                    <label className={labelClass}>
                      Extent Unit
                    </label>
                    <select
                      name="extent_unit"
                      value={form.extent_unit}
                      onChange={updateField}
                      className={inputClass}
                    >
                      <option value="">Select extent unit (optional)</option>
                      {extentUnits.map((item) => (
                        <option key={item.value} value={item.value}>
                          {item.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              </div>
            </div>

            <div className="border-t border-white/[0.08] pt-6">
              <div className="mb-5 flex items-center gap-2">
                <FileText size={18} className="text-cyan-300" />
                <h3 className="font-semibold text-white">
                  Investigation Type
                </h3>
              </div>

              <label className={labelClass}>
                Select Investigation *
              </label>
              <select
                name="investigation_type"
                value={form.investigation_type}
                onChange={updateField}
                className={inputClass}
              >
                {investigationTypes.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-start gap-3 rounded-xl border border-cyan-300/10 bg-cyan-300/[0.04] p-4">
              <MapPin
                size={19}
                className="mt-0.5 shrink-0 text-cyan-300"
              />
              <p className="text-xs leading-6 text-slate-400">
                Please enter property details as they appear in your
                available documents. Creating an investigation does not
                itself verify ownership, legal status or government records.
              </p>
            </div>
          </fieldset>
        </form>
      )}
    </InvestigationLayout>
  );
}
