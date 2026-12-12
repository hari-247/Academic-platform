import { useState } from "react";
import { motion } from "framer-motion";
import { Users, Plus, Upload, Search, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { useStudents, useSubjects } from "@/hooks/api/staff";

export default function StudentsPage() {
  const [search, setSearch] = useState("");
  const { data: students = [], isLoading } = useStudents();
  const { data: subjects = [] } = useSubjects();

  const filtered = students.filter(
    (s) => s.name.toLowerCase().includes(search.toLowerCase()) || s.roll_no.includes(search)
  );

  if (isLoading) {
    return (
      <div>
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold">Students</h1>
            <p className="text-muted-foreground text-sm mt-1">Loading students...</p>
          </div>
        </div>
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-primary" />
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Students</h1>
          <p className="text-muted-foreground text-sm mt-1">{students.length} students enrolled</p>
        </div>
        <div className="flex gap-2">
          <Button size="sm" variant="outline" className="gap-2"><Upload className="w-4 h-4" /> Bulk Upload</Button>
          <Button size="sm" className="gap-2"><Plus className="w-4 h-4" /> Add Student</Button>
        </div>
      </div>

      {students.length === 0 ? (
        <div className="glass-panel p-12 text-center">
          <Users className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">No Students Yet</h3>
          <p className="text-sm text-muted-foreground mb-4">
            Add your first student to get started
          </p>
          <Button>
            <Plus className="w-4 h-4 mr-2" /> Add Student
          </Button>
        </div>
      ) : (
        <>
          <div className="mb-4">
            <div className="relative max-w-sm">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search by name or roll no..." className="pl-9 bg-secondary" />
            </div>
          </div>

          <div className="glass-panel overflow-hidden">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left text-xs font-medium text-muted-foreground uppercase tracking-wider px-5 py-3">Student</th>
                  <th className="text-left text-xs font-medium text-muted-foreground uppercase tracking-wider px-5 py-3">Roll No</th>
                  <th className="text-left text-xs font-medium text-muted-foreground uppercase tracking-wider px-5 py-3">Username</th>
                  <th className="text-left text-xs font-medium text-muted-foreground uppercase tracking-wider px-5 py-3">Subject</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((student, i) => {
                  const subject = subjects.find(s => s.id === student.subject_id);
                  return (
                    <motion.tr
                      key={student.id}
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      transition={{ delay: i * 0.03 }}
                      className="border-b border-border/50 hover:bg-secondary/30 transition-colors"
                    >
                      <td className="px-5 py-3">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-xs font-medium text-primary">
                            {student.name.split(" ").map((n) => n[0]).join("")}
                          </div>
                          <span className="text-sm font-medium">{student.name}</span>
                        </div>
                      </td>
                      <td className="px-5 py-3 text-sm font-mono text-muted-foreground">{student.roll_no}</td>
                      <td className="px-5 py-3 text-sm text-muted-foreground">{student.username}</td>
                      <td className="px-5 py-3">
                        {subject ? (
                          <Badge variant="secondary" className="text-xs">{subject.code}</Badge>
                        ) : (
                          <span className="text-xs text-muted-foreground">No subject</span>
                        )}
                      </td>
                    </motion.tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
