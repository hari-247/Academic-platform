import { motion } from "framer-motion";
import { Users, BookOpen, FileText, AlertTriangle, TrendingUp, TrendingDown, BarChart3, Loader2 } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis } from "recharts";
import { useStudents, useSubjects, usePreCATSessions } from "@/hooks/api/staff";

const container = { hidden: {}, show: { transition: { staggerChildren: 0.06 } } };
const item = { hidden: { opacity: 0, y: 12 }, show: { opacity: 1, y: 0 } };

export default function StaffDashboard() {
  const { data: students = [], isLoading: loadingStudents } = useStudents();
  const { data: subjects = [], isLoading: loadingSubjects } = useSubjects();
  const { data: sessions = [], isLoading: loadingSessions } = usePreCATSessions();

  const isLoading = loadingStudents || loadingSubjects || loadingSessions;

  if (isLoading) {
    return (
      <div>
        <div className="mb-8">
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-muted-foreground text-sm mt-1">Overview of academic performance metrics</p>
        </div>
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-primary" />
        </div>
      </div>
    );
  }

  const completedSessions = sessions.filter(s => s.score > 0 || s.max_score > 0);
  const atRiskCount = completedSessions.filter(s => (s.score / s.max_score * 100) < 50).length;

  const stats = [
    { label: "Total Students", value: students.length, icon: Users, color: "text-primary" },
    { label: "Subjects", value: subjects.length, icon: BookOpen, color: "text-info" },
    { label: "Pre-CAT Sessions", value: sessions.length, icon: FileText, color: "text-warning" },
    { label: "At-Risk Students", value: atRiskCount, icon: AlertTriangle, color: "text-destructive" },
  ];

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground text-sm mt-1">Overview of academic performance metrics</p>
      </div>

      {/* Stats */}
      <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((s) => (
          <motion.div key={s.label} variants={item} className="stat-card">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">{s.label}</span>
              <s.icon className={`w-4 h-4 ${s.color}`} />
            </div>
            <p className="text-3xl font-bold">{s.value}</p>
          </motion.div>
        ))}
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Pre-CAT Activity */}
        <motion.div variants={item} initial="hidden" animate="show" className="glass-panel p-5">
          <h3 className="text-sm font-semibold mb-4">Recent Pre-CAT Activity</h3>
          {sessions.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground text-sm">
              No Pre-CAT sessions yet
            </div>
          ) : (
            <div className="space-y-3">
              {sessions.slice(0, 5).map((session) => {
                const student = students.find((s) => s.id === session.student_id);
                const subject = subjects.find((s) => s.id === session.subject_id);
                const completed = session.score > 0 || session.max_score > 0;
                const percentage = completed ? (session.score / session.max_score * 100) : 0;
                
                return (
                  <div key={session.session_id} className="flex items-center gap-3 p-2.5 rounded-md bg-secondary/40">
                    <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-xs font-medium text-primary">
                      {student?.name.split(" ").map((n) => n[0]).join("") || "?"}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{student?.name || 'Unknown'}</p>
                      <p className="text-xs text-muted-foreground">{subject?.code || 'N/A'} · {session.cycle}</p>
                    </div>
                    <div className="text-right">
                      {completed ? (
                        <span className={`text-sm font-semibold ${
                          percentage >= 70 ? "text-primary" : 
                          percentage >= 50 ? "text-warning" : 
                          "text-destructive"
                        }`}>
                          {percentage.toFixed(0)}%
                        </span>
                      ) : (
                        <span className="text-xs text-muted-foreground bg-secondary px-2 py-0.5 rounded">Pending</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </motion.div>

        {/* Quick Actions */}
        <motion.div variants={item} initial="hidden" animate="show" className="glass-panel p-5">
          <h3 className="text-sm font-semibold mb-4">Quick Stats</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 rounded-md bg-secondary/40">
              <div>
                <p className="text-sm font-medium">Completed Sessions</p>
                <p className="text-xs text-muted-foreground">Out of {sessions.length} total</p>
              </div>
              <span className="text-2xl font-bold text-primary">{completedSessions.length}</span>
            </div>
            <div className="flex items-center justify-between p-3 rounded-md bg-secondary/40">
              <div>
                <p className="text-sm font-medium">Pending Sessions</p>
                <p className="text-xs text-muted-foreground">Awaiting completion</p>
              </div>
              <span className="text-2xl font-bold text-warning">{sessions.length - completedSessions.length}</span>
            </div>
            <div className="flex items-center justify-between p-3 rounded-md bg-secondary/40">
              <div>
                <p className="text-sm font-medium">Average Score</p>
                <p className="text-xs text-muted-foreground">Across all completed</p>
              </div>
              <span className="text-2xl font-bold text-info">
                {completedSessions.length > 0 
                  ? (completedSessions.reduce((acc, s) => acc + (s.score / s.max_score * 100), 0) / completedSessions.length).toFixed(0)
                  : 0}%
              </span>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
