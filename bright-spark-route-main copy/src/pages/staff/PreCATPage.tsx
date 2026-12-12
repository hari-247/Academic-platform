import { motion } from "framer-motion";
import { FileText, Play, CheckCircle, Clock, Plus } from "lucide-react";
import { samplePreCATSessions, sampleStudents, sampleSubjects } from "@/lib/sample-data";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export default function PreCATPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Pre-CAT Sessions</h1>
          <p className="text-muted-foreground text-sm mt-1">Generate and manage Pre-CAT assessments</p>
        </div>
        <Button size="sm" className="gap-2"><Plus className="w-4 h-4" /> Generate Pre-CAT</Button>
      </div>

      <div className="grid gap-4">
        {samplePreCATSessions.map((session, i) => {
          const student = sampleStudents.find((s) => s.id === session.student_id);
          const subject = sampleSubjects.find((s) => s.id === session.subject_id);
          const completed = session.status === "completed";
          return (
            <motion.div
              key={session.id}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.04 }}
              className="glass-panel p-5"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${completed ? "bg-primary/10" : "bg-warning/10"}`}>
                    {completed ? <CheckCircle className="w-5 h-5 text-primary" /> : <Clock className="w-5 h-5 text-warning" />}
                  </div>
                  <div>
                    <div className="flex items-center gap-2 mb-0.5">
                      <span className="font-medium text-sm">{student?.name}</span>
                      <Badge variant="secondary" className="text-xs">{session.cycle}</Badge>
                      <Badge variant={completed ? "default" : "outline"} className="text-xs">
                        {completed ? "Completed" : "Pending"}
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">{subject?.code} — {subject?.name} · {new Date(session.created_at).toLocaleDateString()}</p>
                  </div>
                </div>
                <div className="text-right">
                  {completed && (
                    <div>
                      <span className={`text-xl font-bold ${session.score >= 70 ? "text-primary" : session.score >= 50 ? "text-warning" : "text-destructive"}`}>
                        {session.score}
                      </span>
                      <span className="text-sm text-muted-foreground">/{session.total}</span>
                    </div>
                  )}
                </div>
              </div>
              {completed && session.co_scores && Object.keys(session.co_scores).length > 0 && (
                <div className="mt-4 flex gap-2 flex-wrap">
                  {Object.entries(session.co_scores).map(([co, score]) => (
                    <div key={co} className="flex items-center gap-1.5 text-xs px-2.5 py-1 rounded bg-secondary">
                      <span className="font-mono text-muted-foreground">{co}</span>
                      <span className="font-semibold">{score}/20</span>
                    </div>
                  ))}
                </div>
              )}
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
