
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

// Temporary dashboard placeholder

// Temporary investigation page placeholders
function Placeholder({ title }) {
  return (
    <main className="min-h-screen bg-[#050A14] p-8 text-white">
      <h1 className="text-3xl font-bold">STHIRA AI</h1>
      <p className="mt-3 text-slate-400">{title}</p>
    </main>
  );
}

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
            <Route path="/investigate" element={<Placeholder title="Investigate" />} />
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
            <Route path="/dashboard" element={<Dashboard />} />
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
