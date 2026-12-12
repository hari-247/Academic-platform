import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes, Navigate } from "react-router-dom";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { AuthProvider, useAuth } from "@/lib/auth-context";
import LoginPage from "@/components/LoginPage";
import DashboardLayout from "@/components/DashboardLayout";
import StaffDashboard from "@/pages/staff/StaffDashboard";
import SubjectsPage from "@/pages/staff/SubjectsPage";
import StudentsPage from "@/pages/staff/StudentsPage";
import PreCATPage from "@/pages/staff/PreCATPage";
import CATMarksPage from "@/pages/staff/CATMarksPage";
import RiskAnalysisPage from "@/pages/staff/RiskAnalysisPage";
import RoadmapPage from "@/pages/staff/RoadmapPage";
import StudentDashboard from "@/pages/student/StudentDashboard";
import StudentPreCAT from "@/pages/student/StudentPreCAT";
import NotFound from "@/pages/NotFound";
import { ReactNode, useEffect } from "react";

const queryClient = new QueryClient();

function ProtectedRoute({ children, role }: { children: ReactNode; role: string }) {
  const { user, isAuthenticated, setPortalType } = useAuth();
  
  // Auto-login with default credentials if not authenticated
  useEffect(() => {
    if (!isAuthenticated) {
      setPortalType(role as "staff" | "student");
    }
  }, [isAuthenticated, role, setPortalType]);
  
  // Allow access if user role matches or if setting portal type
  if (!isAuthenticated || user?.role !== role) {
    return null; // Will auto-login via useEffect
  }
  
  return <DashboardLayout>{children}</DashboardLayout>;
}

function LoginGuard() {
  const { isAuthenticated, user } = useAuth();
  if (isAuthenticated) return <Navigate to={user?.role === "staff" ? "/staff" : "/student"} replace />;
  return <LoginPage />;
}

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LoginGuard />} />
            <Route path="/staff" element={<ProtectedRoute role="staff"><StaffDashboard /></ProtectedRoute>} />
            <Route path="/staff/subjects" element={<ProtectedRoute role="staff"><SubjectsPage /></ProtectedRoute>} />
            <Route path="/staff/students" element={<ProtectedRoute role="staff"><StudentsPage /></ProtectedRoute>} />
            <Route path="/staff/precat" element={<ProtectedRoute role="staff"><PreCATPage /></ProtectedRoute>} />
            <Route path="/staff/cat-marks" element={<ProtectedRoute role="staff"><CATMarksPage /></ProtectedRoute>} />
            <Route path="/staff/risk" element={<ProtectedRoute role="staff"><RiskAnalysisPage /></ProtectedRoute>} />
            <Route path="/staff/roadmap" element={<ProtectedRoute role="staff"><RoadmapPage /></ProtectedRoute>} />
            <Route path="/student" element={<ProtectedRoute role="student"><StudentDashboard /></ProtectedRoute>} />
            <Route path="/student/precat" element={<ProtectedRoute role="student"><StudentPreCAT /></ProtectedRoute>} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
