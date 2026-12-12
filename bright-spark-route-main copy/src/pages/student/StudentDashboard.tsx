import { motion } from "framer-motion";
import { BarChart3, FileText, AlertTriangle, Video, BookOpen, Map, Loader2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from "recharts";
import { useStudentProfile, useMyPreCATSessions } from "@/hooks/api/student";
import { useSubjects } from "@/hooks/api/staff";

export default function StudentDashboard() {
  const { data: profile, isLoading: loadingProfile } = useStudentProfile();
  const { data: sessions = [], isLoading: loadingSessions } = useMyPreCATSessions();
  const { data: subjects = [], isLoading: loadingSubjects } = useSubjects();

  const isLoading = loadingProfile || loadingSessions || loadingSubjects;

  if (isLoading) {
    return (
      <div>
        <div className="mb-8">
          <h1 className="text-2xl font-bold">My Dashboard</h1>
          <p className="text-muted-foreground text-sm mt-1">Loading your performance data...</p>
        </div>
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-primary" />
        </div>
      </div>
    );
  }

  const subject = subjects.find((s) => s.id === profile?.subject_id);
  const completedSessions = sessions.filter(s => s.score > 0 || s.max_score > 0);
  const latestSession = completedSessions[0];
  const averageScore = completedSessions.length > 0
    ? completedSessions.reduce((acc, s) => acc + (s.score / s.max_score * 100), 0) / completedSessions.length
    : 0;

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold">My Dashboard</h1>
        <p className="text-muted-foreground text-sm mt-1">
          {subject ? `${subject.code} — ${subject.title}` : 'Your Performance Overview'}
        </p>
      </div>

      {/* Score Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="stat-card">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-muted-foreground uppercase tracking-wider">Total Sessions</span>
            <FileText className="w-4 h-4 text-info" />
          </div>
          <p className="text-3xl font-bold">{sessions.length}</p>
          <p className="text-xs text-muted-foreground mt-1">{completedSessions.length} completed</p>
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }} className="stat-card">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-muted-foreground uppercase tracking-wider">Average Score</span>
            <BarChart3 className="w-4 h-4 text-primary" />
          </div>
          <p className="text-3xl font-bold text-primary">{averageScore.toFixed(0)}%</p>
          <p className="text-xs text-muted-foreground mt-1">Across all assessments</p>
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="stat-card">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-muted-foreground uppercase tracking-wider">Latest Score</span>
            <AlertTriangle className="w-4 h-4 text-primary" />
          </div>
          {latestSession ? (
            <>
              <p className="text-3xl font-bold">
                {((latestSession.score / latestSession.max_score) * 100).toFixed(0)}%
              </p>
              <p className="text-xs text-muted-foreground mt-1">{latestSession.cycle}</p>
            </>
          ) : (
            <p className="text-lg text-muted-foreground">No data</p>
          )}
        </motion.div>
      </div>

      {/* Recent Activity */}
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }} className="glass-panel p-5 mb-6">
        <h3 className="text-sm font-semibold mb-4">Recent Assessments</h3>
        {completedSessions.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground text-sm">
            No completed assessments yet. Take your first Pre-CAT to see your performance!
          </div>
        ) : (
          <div className="space-y-3">
            {completedSessions.slice(0, 5).map((session) => {
              const percentage = (session.score / session.max_score) * 100;
              return (
                <div key={session.session_id} className="flex items-center justify-between p-3 rounded-md bg-secondary/40">
                  <div>
                    <p className="text-sm font-medium">Pre-{session.cycle} Assessment</p>
                    <p className="text-xs text-muted-foreground">
                      {new Date(session.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className={`text-lg font-bold ${
                      percentage >= 70 ? "text-primary" : 
                      percentage >= 50 ? "text-warning" : 
                      "text-destructive"
                    }`}>
                      {percentage.toFixed(0)}%
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {session.score}/{session.max_score}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </motion.div>

      {/* Recommendations */}
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-panel p-5">
        <h3 className="text-sm font-semibold mb-4 flex items-center gap-2">
          <Video className="w-4 h-4 text-info" /> Getting Started
        </h3>
        <div className="space-y-3">
          <div className="p-4 rounded-lg bg-secondary/40 border border-border/50">
            <p className="text-sm font-medium mb-2">Take Your First Assessment</p>
            <p className="text-xs text-muted-foreground mb-3">
              Complete a Pre-CAT assessment to get personalized video recommendations based on your weak areas.
            </p>
            <Badge variant="secondary" className="text-xs">
              Navigate to Pre-CAT → Start Assessment
            </Badge>
          </div>
          <div className="p-4 rounded-lg bg-secondary/40 border border-border/50">
            <p className="text-sm font-medium mb-2">Track Your Progress</p>
            <p className="text-xs text-muted-foreground">
              After completing assessments, you'll see your CO-wise performance, weak areas, and YouTube video recommendations to help you improve.
            </p>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
