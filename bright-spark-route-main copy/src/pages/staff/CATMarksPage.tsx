import { useState } from "react";
import { motion } from "framer-motion";
import { BarChart3, Upload, Plus } from "lucide-react";
import { sampleCATMarks, sampleStudents, sampleSubjects } from "@/lib/sample-data";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export default function CATMarksPage() {
  const [selectedSubject, setSelectedSubject] = useState("sub_001");
  const marks = sampleCATMarks.filter((m) => m.subject_id === selectedSubject);

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">CAT Marks</h1>
          <p className="text-muted-foreground text-sm mt-1">Enter and manage CAT assessment marks</p>
        </div>
        <div className="flex gap-2">
          <Button size="sm" variant="outline" className="gap-2"><Upload className="w-4 h-4" /> Bulk Upload</Button>
          <Button size="sm" className="gap-2"><Plus className="w-4 h-4" /> Enter Marks</Button>
        </div>
      </div>

      <div className="flex gap-2 mb-6">
        {sampleSubjects.map((s) => (
          <button
            key={s.id}
            onClick={() => setSelectedSubject(s.id)}
            className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
              selectedSubject === s.id ? "bg-primary text-primary-foreground" : "bg-secondary text-muted-foreground hover:text-foreground"
            }`}
          >
            {s.code}
          </button>
        ))}
      </div>

      <div className="glass-panel overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-border">
              <th className="text-left text-xs font-medium text-muted-foreground uppercase tracking-wider px-5 py-3">Student</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">Cycle</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">CO1</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">CO2</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">CO3</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">CO4</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">CO5</th>
              <th className="text-center text-xs font-medium text-muted-foreground uppercase tracking-wider px-3 py-3">Total</th>
            </tr>
          </thead>
          <tbody>
            {marks.map((mark, i) => {
              const student = sampleStudents.find((s) => s.id === mark.student_id);
              return (
                <motion.tr
                  key={`${mark.student_id}-${mark.cycle}`}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.03 }}
                  className="border-b border-border/50 hover:bg-secondary/30 transition-colors"
                >
                  <td className="px-5 py-3 text-sm font-medium">{student?.name}</td>
                  <td className="px-3 py-3 text-center"><Badge variant="secondary" className="text-xs">{mark.cycle}</Badge></td>
                  {[mark.co1, mark.co2, mark.co3, mark.co4, mark.co5].map((score, j) => (
                    <td key={j} className="px-3 py-3 text-center">
                      <span className={`text-sm font-mono ${score >= 15 ? "text-primary" : score >= 10 ? "text-foreground" : "text-destructive"}`}>{score}</span>
                    </td>
                  ))}
                  <td className="px-3 py-3 text-center">
                    <span className={`text-sm font-bold ${mark.total >= 70 ? "text-primary" : mark.total >= 50 ? "text-warning" : "text-destructive"}`}>{mark.total}</span>
                  </td>
                </motion.tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
