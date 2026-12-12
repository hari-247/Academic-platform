import { motion } from "framer-motion";
import { AlertTriangle, CheckCircle, AlertCircle, TrendingDown, RefreshCw } from "lucide-react";
import { sampleRiskAnalyses, sampleStudents, sampleSubjects } from "@/lib/sample-data";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const statusConfig = {
  "low-risk": { icon: CheckCircle, color: "text-primary", bg: "bg-primary/10", border: "border-primary/20", label: "Low Risk" },
  "moderate-risk": { icon: AlertCircle, color: "text-warning", bg: "bg-warning/10", border: "border-warning/20", label: "Moderate" },
  "high-risk": { icon: AlertTriangle, color: "text-destructive", bg: "bg-destructive/10", border: "border-destructive/20", label: "High Risk" },
};

export default function RiskAnalysisPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Risk Analysis</h1>
          <p className="text-muted-foreground text-sm mt-1">Pre-CAT vs CAT performance gap analysis</p>
        </div>
        <Button size="sm" className="gap-2"><RefreshCw className="w-4 h-4" /> Compute Risk</Button>
      </div>

      <div className="space-y-4">
        {sampleRiskAnalyses.map((risk, i) => {
          const student = sampleStudents.find((s) => s.id === risk.student_id);
          const config = statusConfig[risk.status as keyof typeof statusConfig];
          const Icon = config.icon;
          return (
            <motion.div
              key={`${risk.student_id}-${risk.cycle}`}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.04 }}
              className={`glass-panel p-5 border ${config.border}`}
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className={`w-10 h-10 rounded-lg ${config.bg} flex items-center justify-center`}>
                    <Icon className={`w-5 h-5 ${config.color}`} />
                  </div>
                  <div>
                    <span className="font-medium">{student?.name}</span>
                    <div className="flex items-center gap-2 mt-0.5">
                      <Badge variant="secondary" className="text-xs">{risk.cycle}</Badge>
                      <Badge className={`text-xs ${config.bg} ${config.color} border-0`}>{config.label}</Badge>
                    </div>
                  </div>
                </div>
                <div className="flex gap-4 text-center">
                  <div>
                    <p className="text-xs text-muted-foreground">Pre-CAT</p>
                    <p className="text-lg font-bold">{risk.precat_score || "—"}</p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground">CAT</p>
                    <p className="text-lg font-bold">{risk.cat_score}</p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground">Gap</p>
                    <p className={`text-lg font-bold ${risk.gap > 0 ? "text-primary" : risk.gap < 0 ? "text-destructive" : "text-muted-foreground"}`}>
                      {risk.gap > 0 ? "+" : ""}{risk.gap || "—"}
                    </p>
                  </div>
                </div>
              </div>
              <p className="text-sm text-muted-foreground">{risk.analysis}</p>
              {risk.weak_cos.length > 0 && (
                <div className="mt-3 flex items-center gap-2">
                  <span className="text-xs text-muted-foreground">Weak COs:</span>
                  {risk.weak_cos.map((co) => (
                    <Badge key={co} variant="destructive" className="text-xs">{co}</Badge>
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
