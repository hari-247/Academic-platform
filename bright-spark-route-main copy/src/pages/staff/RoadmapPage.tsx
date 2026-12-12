import { motion } from "framer-motion";
import { Map, Sparkles, Video, CheckSquare, Calendar } from "lucide-react";
import { sampleRoadmap, sampleStudents } from "@/lib/sample-data";
import { Button } from "@/components/ui/button";

export default function RoadmapPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold">Semester Roadmap</h1>
          <p className="text-muted-foreground text-sm mt-1">AI-generated study roadmaps for at-risk students</p>
        </div>
        <Button size="sm" className="gap-2"><Sparkles className="w-4 h-4" /> Generate Roadmap</Button>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-panel p-6"
      >
        <div className="flex items-center gap-3 mb-6">
          <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-xs font-medium text-primary">RV</div>
          <div>
            <p className="font-medium text-sm">Rahul Verma</p>
            <p className="text-xs text-muted-foreground">21CS003 · MA201 · High Risk</p>
          </div>
        </div>

        <div className="prose prose-invert prose-sm max-w-none [&_h2]:text-foreground [&_h3]:text-foreground [&_h4]:text-foreground [&_p]:text-muted-foreground [&_li]:text-muted-foreground [&_a]:text-primary [&_th]:text-muted-foreground [&_td]:text-muted-foreground [&_table]:border-border [&_th]:border-border [&_td]:border-border">
          <div dangerouslySetInnerHTML={{ __html: formatMarkdown(sampleRoadmap) }} />
        </div>
      </motion.div>
    </div>
  );
}

function formatMarkdown(md: string): string {
  return md
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^\| (.+)/gim, (match) => {
      const cells = match.split('|').filter(Boolean).map(c => c.trim());
      if (cells.every(c => c.match(/^-+$/))) return '';
      const tag = match.includes('---') ? 'th' : 'td';
      return `<tr>${cells.map(c => `<${tag}>${c}</${tag}>`).join('')}</tr>`;
    })
    .replace(/^- (.*$)/gim, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2">$1</a>')
    .replace(/\n\n/g, '<br/>')
    .replace(/\n/g, '');
}
