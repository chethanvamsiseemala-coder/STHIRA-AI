
import React from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import "./style.css";

import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";

// Authentication pages
import Intro from "./pages/Intro";
import Login from "./pages/Login";
import Register from "./pages/Register";
import VerifyOTP from "./pages/VerifyOTP";
import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";
import Dashboard from "./pages/Dashboard";
import GeneralQuery from "./pages/GeneralQuery";
import LandCredibility from "./pages/LandCredibility";
import LandRate from "./pages/LandRate";
import LegalStatus from "./pages/LegalStatus";
import DeedVerification from "./pages/DeedVerification";
import Approvals from "./pages/Approvals";
import TaxDetails from "./pages/TaxDetails";
import Mortgage from "./pages/Mortgage";
import History from "./pages/History";
import Profile from "./pages/Profile";
import CreateInvestigation from "./pages/CreateInvestigation";
import InvestigationWorkspace from "./pages/InvestigationWorkspace";

// Temporary dashboard placeholder


function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          {/* Public routes */}
          <Route path="/" element={<Intro />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/verify-otp" element={<VerifyOTP />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/reset-password" element={<ResetPassword />} />

          {/* Protected routes */}
          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/investigate" element={<CreateInvestigation />} />
            <Route path="/investigations/:investigationId" element={<InvestigationWorkspace />} />
            <Route path="/general-query" element={<GeneralQuery />} />
            <Route
  path="/land-credibility"
  element={<LandCredibility />}
/>
            <Route path="/land-rate" element={<LandRate />} />
            <Route path="/legal-status" element={<LegalStatus />} />
            <Route
  path="/deed-verification"
  element={<DeedVerification />}
/>
            <Route path="/approvals" element={<Approvals />} />
            <Route path="/tax" element={<TaxDetails />} />
            <Route path="/mortgage" element={<Mortgage />} />
            <Route path="/history" element={<History />} />
            <Route path="/profile" element={<Profile />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
