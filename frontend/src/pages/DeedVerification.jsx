
import React from "react";
import { FileCheck2 } from "lucide-react";
import InvestigationLayout from "../components/InvestigationLayout";

export default function DeedVerification() {
  return (
    <InvestigationLayout
      title="Sale / Agreement Deed Verification"
      description="Use your investigation workspace to upload and examine supporting deed documents."
      icon={FileCheck2}
      workflowOnly
    />
  );
}
