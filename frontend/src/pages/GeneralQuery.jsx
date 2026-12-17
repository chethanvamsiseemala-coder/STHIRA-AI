
import React from "react";
import { MessageSquareText } from "lucide-react";
import InvestigationLayout from "../components/InvestigationLayout";

export default function GeneralQuery() {
  return (
    <InvestigationLayout
      title="General Property Query"
      description="Ask questions about uploaded property documents through your investigation workspace."
      icon={MessageSquareText}
      workflowOnly
    />
  );
}
