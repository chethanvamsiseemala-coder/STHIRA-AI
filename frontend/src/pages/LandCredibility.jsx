
import React from "react";
import { MapPinned } from "lucide-react";
import InvestigationLayout from "../components/InvestigationLayout";

export default function LandCredibility() {
  return (
    <InvestigationLayout
      title="Verify Land Credibility"
      description="Use an investigation to organise property records and examine available supporting evidence."
      icon={MapPinned}
      workflowOnly
    />
  );
}
