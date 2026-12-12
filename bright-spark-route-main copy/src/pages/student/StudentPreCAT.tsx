import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { CheckCircle, ArrowRight, Clock, AlertCircle, Video, TrendingDown, TrendingUp } from "lucide-react";
import { samplePreCATQuestions } from "@/lib/sample-data";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import VideoRecommendationCard from "@/components/VideoRecommendationCard";
import { useSubmitPreCAT } from "@/hooks/api/student";

export default function StudentPreCAT() {
  const [started, setStarted] = useState(false);
  const [current, setCurrent] = useState(0);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [submitted, setSubmitted] = useState(false);
  const [submissionResult, setSubmissionResult] = useState<any>(null);

  const questions = samplePreCATQuestions;
  const q = questions[current];

  const handleSelect = (optIdx: number) => {
    if (submitted) return;
    setAnswers((prev) => ({ ...prev, [current]: optIdx }));
  };

  const handleSubmit = async () => {
    // TODO: Replace with actual session ID from backend
    const mockSessionId = "session_123";
    
    // In production, this would submit to the real backend
    // const submitMutation = useSubmitPreCAT(mockSessionId);
    // const result = await submitMutation.mutateAsync({ answers });
    
    // For now, simulate the backend call
    setSubmitted(true);
    
    // Simulate API call - In production, this data comes from backend
    const mockResult = {
      total_score: questions.reduce((acc, q, i) => acc + (answers[i] === q.correct ? 1 : 0), 0),
      max_score: questions.length,
      feedback_md: "## Diagnostic Feedback\n- Focus on weak COs\n- Practice more problems",
      recommendation_md: "## Recommendations\n- Review CO2 and CO3 concepts",
      videos: [
        // These would come from the backend YouTube API search
        {
          title: "Matrices and Determinants - Complete Tutorial",
          url: "https://www.youtube.com/watch?v=jNQXAC9IVRw",
          channel: "Khan Academy",
          thumbnail: "https://img.youtube.com/vi/jNQXAC9IVRw/hqdefault.jpg",
          duration: "15:30",
          description: "Learn about matrices, determinants, and their applications in engineering mathematics.",
          view_count: 125000,
          video_id: "jNQXAC9IVRw",
          related_co: "CO1",
          relevance_score: 85,
        },
        {
          title: "Differential Calculus Made Easy",
          url: "https://www.youtube.com/watch?v=yQhTtdq_y9M",
          channel: "3Blue1Brown",
          thumbnail: "https://img.youtube.com/vi/yQhTtdq_y9M/hqdefault.jpg",
          duration: "18:45",
          description: "Visual introduction to derivatives and their geometric interpretation.",
          view_count: 450000,
          video_id: "yQhTtdq_y9M",
          related_co: "CO2",
          relevance_score: 92,
        },
        {
          title: "Multivariable Calculus Fundamentals",
          url: "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
          channel: "MIT OpenCourseWare",
          thumbnail: "https://img.youtube.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
          duration: "22:15",
          description: "Introduction to partial derivatives, gradients, and multivariable functions.",
          view_count: 89000,
          video_id: "dQw4w9WgXcQ",
          related_co: "CO3",
          relevance_score: 78,
        },
      ],
    };
    
    setSubmissionResult(mockResult);
    
    // NOTE: To make this fully dynamic with real YouTube videos:
    // 1. Ensure backend is running with YOUTUBE_API_KEY in .env
    // 2. Uncomment the real API call above
    // 3. The backend will search YouTube based on weak COs
    // 4. Real videos will be returned dynamically
  };

  const score = submissionResult?.total_score || 0;
  const maxScore = submissionResult?.max_score || questions.length;
  const percentage = (score / maxScore) * 100;

  // Calculate CO-wise performance
  const coPerformance: Record<string, { correct: number; total: number }> = {};
  questions.forEach((q, i) => {
    if (!coPerformance[q.co]) {
      coPerformance[q.co] = { correct: 0, total: 0 };
    }
    coPerformance[q.co].total++;
    if (answers[i] === q.correct) {
      coPerformance[q.co].correct++;
    }
  });

  const weakCOs = Object.entries(coPerformance)
    .filter(([_, perf]) => (perf.correct / perf.total) * 100 < 60)
    .map(([co]) => co);

  if (!started) {
    return (
      <div>
        <h1 className="text-2xl font-bold mb-2">Pre-CAT Assessment</h1>
        <p className="text-muted-foreground text-sm mb-8">Engineering Mathematics III — CAT1</p>

        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="glass-panel p-8 max-w-lg">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center">
              <Clock className="w-6 h-6 text-primary" />
            </div>
            <div>
              <h2 className="font-semibold text-lg">Ready to begin?</h2>
              <p className="text-sm text-muted-foreground">{questions.length} questions · Bloom-aligned MCQs</p>
            </div>
          </div>
          <ul className="space-y-2 mb-6 text-sm text-muted-foreground">
            <li className="flex items-center gap-2"><CheckCircle className="w-4 h-4 text-primary" /> Auto-generated based on your CO targets</li>
            <li className="flex items-center gap-2"><CheckCircle className="w-4 h-4 text-primary" /> Get personalized recommendations after submission</li>
            <li className="flex items-center gap-2"><CheckCircle className="w-4 h-4 text-primary" /> YouTube video suggestions for weak areas</li>
          </ul>
          <Button onClick={() => setStarted(true)} className="w-full gap-2">
            Start Assessment <ArrowRight className="w-4 h-4" />
          </Button>
        </motion.div>
      </div>
    );
  }

  if (submitted) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold mb-2">Assessment Complete</h1>
          <p className="text-muted-foreground text-sm">Review your performance and watch recommended videos</p>
        </div>

        {/* Overall Score */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }} 
          animate={{ opacity: 1, scale: 1 }} 
          className="glass-panel p-8"
        >
          <div className="text-center mb-6">
            <div className="w-24 h-24 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4 relative">
              <div className="absolute inset-2 rounded-full border-4 border-primary/20" />
              <div 
                className="absolute inset-2 rounded-full border-4 border-primary border-t-transparent animate-spin-slow"
                style={{ 
                  clipPath: `polygon(50% 50%, 50% 0%, ${50 + 50 * Math.cos((percentage / 100 * 360 - 90) * Math.PI / 180)}% ${50 + 50 * Math.sin((percentage / 100 * 360 - 90) * Math.PI / 180)}%, 50% 50%)`
                }}
              />
              <CheckCircle className="w-12 h-12 text-primary relative z-10" />
            </div>
            <p className="text-5xl font-bold gradient-text mb-2">{score}/{maxScore}</p>
            <p className="text-muted-foreground text-sm">
              {percentage >= 80 ? "Excellent Performance!" : percentage >= 60 ? "Good Job!" : "Keep Practicing!"}
            </p>
            <div className="mt-4">
              <Badge variant={percentage >= 80 ? "default" : percentage >= 60 ? "secondary" : "destructive"}>
                {percentage.toFixed(0)}% Score
              </Badge>
            </div>
          </div>
        </motion.div>

        {/* CO-wise Performance */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-panel p-6"
        >
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-primary" />
            Performance by Course Outcome
          </h2>
          <div className="grid gap-3">
            {Object.entries(coPerformance).map(([co, perf]) => {
              const coPercentage = (perf.correct / perf.total) * 100;
              const isWeak = coPercentage < 60;
              return (
                <div key={co} className="flex items-center gap-4">
                  <Badge variant={isWeak ? "destructive" : "default"} className="w-16 justify-center">
                    {co}
                  </Badge>
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm font-medium">
                        {perf.correct}/{perf.total} correct
                      </span>
                      <span className={`text-sm font-semibold ${isWeak ? "text-destructive" : "text-primary"}`}>
                        {coPercentage.toFixed(0)}%
                      </span>
                    </div>
                    <div className="w-full h-2 bg-secondary rounded-full overflow-hidden">
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${coPercentage}%` }}
                        transition={{ duration: 0.5, delay: 0.2 }}
                        className={`h-full rounded-full ${isWeak ? "bg-destructive" : "bg-primary"}`}
                      />
                    </div>
                  </div>
                  {isWeak && (
                    <TrendingDown className="w-4 h-4 text-destructive" />
                  )}
                </div>
              );
            })}
          </div>
        </motion.div>

        {/* Question-by-Question Review */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-panel p-6"
        >
          <h2 className="text-lg font-semibold mb-4">Question Review</h2>
          <div className="space-y-2">
            {questions.map((q, i) => {
              const correct = answers[i] === q.correct;
              return (
                <div 
                  key={i} 
                  className={`flex items-center gap-3 p-3 rounded-md text-sm ${
                    correct ? "bg-primary/10" : "bg-destructive/10"
                  }`}
                >
                  {correct ? (
                    <CheckCircle className="w-4 h-4 text-primary shrink-0" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-destructive shrink-0" />
                  )}
                  <span className="flex-1 truncate">{q.question.slice(0, 60)}...</span>
                  <Badge variant="secondary" className="text-xs">{q.co}</Badge>
                  <Badge variant="outline" className="text-xs">{q.bloom_level}</Badge>
                </div>
              );
            })}
          </div>
        </motion.div>

        {/* Video Recommendations */}
        {submissionResult?.videos && submissionResult.videos.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass-panel p-6"
          >
            <div className="flex items-center gap-2 mb-4">
              <Video className="w-5 h-5 text-primary" />
              <h2 className="text-lg font-semibold">Recommended Videos</h2>
              <Badge variant="secondary" className="ml-auto">
                {submissionResult.videos.length} videos
              </Badge>
            </div>
            
            {weakCOs.length > 0 && (
              <p className="text-sm text-muted-foreground mb-4">
                Based on your performance, we recommend focusing on: {weakCOs.join(", ")}
              </p>
            )}

            <div className="space-y-3">
              {submissionResult.videos.map((video: any, index: number) => (
                <VideoRecommendationCard
                  key={index}
                  video={video}
                  onWatch={() => console.log(`Watching video: ${video.title}`)}
                />
              ))}
            </div>
          </motion.div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3">
          <Button
            variant="outline"
            onClick={() => {
              setStarted(false);
              setSubmitted(false);
              setAnswers({});
              setCurrent(0);
              setSubmissionResult(null);
            }}
            className="flex-1"
          >
            Take Another Assessment
          </Button>
          <Button className="flex-1">
            View Detailed Report
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Pre-CAT Assessment</h1>
          <p className="text-muted-foreground text-sm mt-1">Question {current + 1} of {questions.length}</p>
        </div>
        <div className="flex gap-1.5">
          {questions.map((_, i) => (
            <button
              key={i}
              onClick={() => setCurrent(i)}
              className={`w-8 h-8 rounded-md text-xs font-medium transition-colors ${
                i === current ? "bg-primary text-primary-foreground" : answers[i] !== undefined ? "bg-primary/20 text-primary" : "bg-secondary text-muted-foreground"
              }`}
            >
              {i + 1}
            </button>
          ))}
        </div>
      </div>

      {/* Progress bar */}
      <div className="w-full h-1 bg-secondary rounded-full mb-6 overflow-hidden">
        <motion.div
          className="h-full bg-primary rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${((Object.keys(answers).length) / questions.length) * 100}%` }}
        />
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={current}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          transition={{ duration: 0.2 }}
          className="glass-panel p-6"
        >
          <div className="flex items-center gap-2 mb-4">
            <Badge variant="secondary" className="text-xs">{q.co}</Badge>
            <Badge variant="outline" className="text-xs">{q.bloom_level}</Badge>
          </div>

          <h2 className="text-lg font-medium mb-6">{q.question}</h2>

          <div className="space-y-3">
            {q.options.map((opt, i) => (
              <button
                key={i}
                onClick={() => handleSelect(i)}
                className={`w-full text-left p-4 rounded-lg border transition-all duration-150 text-sm ${
                  answers[current] === i
                    ? "border-primary bg-primary/10 text-foreground"
                    : "border-border bg-secondary/30 text-muted-foreground hover:border-primary/30 hover:text-foreground"
                }`}
              >
                <span className="font-mono text-xs text-muted-foreground mr-3">{String.fromCharCode(65 + i)}.</span>
                {opt}
              </button>
            ))}
          </div>

          <div className="flex justify-between mt-6">
            <Button variant="outline" disabled={current === 0} onClick={() => setCurrent((c) => c - 1)} size="sm">Previous</Button>
            {current < questions.length - 1 ? (
              <Button onClick={() => setCurrent((c) => c + 1)} size="sm" className="gap-2">Next <ArrowRight className="w-4 h-4" /></Button>
            ) : (
              <Button onClick={handleSubmit} size="sm" disabled={Object.keys(answers).length < questions.length} className="gap-2">
                Submit <CheckCircle className="w-4 h-4" />
              </Button>
            )}
          </div>
        </motion.div>
      </AnimatePresence>
    </div>
  );
}
