import { motion } from "framer-motion";
import { BookOpen, ChevronRight, Plus, Loader2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useSubjects } from "@/hooks/api/staff";

export default function SubjectsPage() {
  const { data: subjects = [], isLoading } = useSubjects();

  if (isLoading) {
    return (
      <div>
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold">Subjects</h1>
            <p className="text-muted-foreground text-sm mt-1">Manage course subjects and CO mappings</p>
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
          <h1 className="text-2xl font-bold">Subjects</h1>
          <p className="text-muted-foreground text-sm mt-1">Manage course subjects and CO mappings</p>
        </div>
        <Button size="sm" className="gap-2"><Plus className="w-4 h-4" /> Add Subject</Button>
      </div>

      {subjects.length === 0 ? (
        <div className="glass-panel p-12 text-center">
          <BookOpen className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">No Subjects Yet</h3>
          <p className="text-sm text-muted-foreground mb-4">
            Add your first subject to get started
          </p>
          <Button>
            <Plus className="w-4 h-4 mr-2" /> Add Subject
          </Button>
        </div>
      ) : (
        <div className="space-y-4">
          {subjects.map((subject, i) => {
            const metadata = subject.metadata_json || {};
            const units = metadata.units || [];
            const coMap = metadata.co_map || {};
            
            return (
              <motion.div
                key={subject.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="glass-panel p-5 hover:border-primary/20 transition-colors cursor-pointer group"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-4">
                    <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center shrink-0">
                      <BookOpen className="w-5 h-5 text-primary" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="font-semibold">{subject.title}</h3>
                        <Badge variant="secondary" className="text-xs font-mono">{subject.code}</Badge>
                      </div>
                      <p className="text-sm text-muted-foreground">
                        {new Date(subject.created_at).toLocaleDateString()}
                      </p>
                      {units.length > 0 && (
                        <div className="flex flex-wrap gap-1.5 mt-3">
                          {units.map((unit: any, idx: number) => (
                            <span key={idx} className="text-xs px-2 py-0.5 rounded bg-secondary text-secondary-foreground">
                              {unit.name || `Unit ${idx + 1}`}: {unit.title || unit.topics?.[0] || 'N/A'}
                            </span>
                          ))}
                        </div>
                      )}
                      {Object.keys(coMap).length > 0 && (
                        <div className="flex flex-wrap gap-1.5 mt-2">
                          {Object.keys(coMap).map((co) => (
                            <span key={co} className="text-xs px-2 py-0.5 rounded bg-primary/10 text-primary">
                              {co}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                  <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
                </div>
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
