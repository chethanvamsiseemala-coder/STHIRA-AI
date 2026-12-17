
import React from "react";
import { ClipboardCheck } from "lucide-react";
import InvestigationLayout from "../components/InvestigationLayout";

export default function Approvals() {
  return (
    <InvestigationLayout
      title="Approvals & Permissions"
      description="Review supporting property documents through your investigation workspace."
      icon={ClipboardCheck}
      workflowOnly
    />
  );
}
