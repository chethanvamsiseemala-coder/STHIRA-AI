
import React from "react";
import { Scale } from "lucide-react";
import InvestigationLayout from "../components/InvestigationLayout";

export default function LegalStatus() {
  return (
    <InvestigationLayout
      title="Legal Status Verification"
      description="Examine available property documents and verification findings through an investigation."
      icon={Scale}
      workflowOnly
    />
  );
}
