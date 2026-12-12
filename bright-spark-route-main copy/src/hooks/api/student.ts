import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/api-client';
import { toast } from 'sonner';

// Types
export interface StudentProfile {
  id: string;
  roll_no: string;
  name: string;
  username: string;
  subject_id: string | null;
}

export interface PreCATSession {
  session_id: string;
  subject_id: string | null;
  student_id: string | null;
  cycle: string;
  question_count: number;
  score: number;
  max_score: number;
  created_at: string;
}

export interface PreCATQuestion {
  question_id: string;
  question_index: number;
  question_text: string;
  options: string[];
  co: string;
  unit: string;
  bloom_level: string;
}

export interface PreCATQuestions {
  session_id: string;
  cycle: string;
  questions: PreCATQuestion[];
}

export interface PreCATSubmitRequest {
  answers: Record<string, number>; // question_id -> selected_option
}

export interface PreCATSubmitResponse {
  total_score: number;
  max_score: number;
  feedback_md: string;
  recommendation_md: string;
  videos: Array<{
    title: string;
    url: string;
    channel?: string;
    description?: string;
  }>;
}

// Student profile hook
export function useStudentProfile() {
  return useQuery<StudentProfile>({
    queryKey: ['student-profile'],
    queryFn: async () => {
      try {
        return await apiClient.get<StudentProfile>('/student/me');
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch student profile');
        throw error;
      }
    },
  });
}

// Pre-CAT sessions hook
export function useMyPreCATSessions(cycle?: string) {
  const params = new URLSearchParams();
  if (cycle) params.append('cycle', cycle);
  
  const queryString = params.toString();
  const url = `/student/precat/sessions${queryString ? `?${queryString}` : ''}`;
  
  return useQuery<PreCATSession[]>({
    queryKey: ['my-precat-sessions', cycle],
    queryFn: async () => {
      try {
        return await apiClient.get<PreCATSession[]>(url);
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch Pre-CAT sessions');
        throw error;
      }
    },
  });
}

// Pre-CAT questions hook
export function usePreCATQuestions(sessionId: string) {
  return useQuery<PreCATQuestions>({
    queryKey: ['precat-questions', sessionId],
    queryFn: async () => {
      try {
        return await apiClient.get<PreCATQuestions>(`/student/precat/${sessionId}`);
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch Pre-CAT questions');
        throw error;
      }
    },
    enabled: !!sessionId,
  });
}

// Submit Pre-CAT hook
export function useSubmitPreCAT(sessionId: string) {
  const queryClient = useQueryClient();
  
  return useMutation<PreCATSubmitResponse, any, PreCATSubmitRequest>({
    mutationFn: async (data) => {
      return await apiClient.post<PreCATSubmitResponse>(`/student/precat/${sessionId}/submit`, data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['my-precat-sessions'] });
      queryClient.invalidateQueries({ queryKey: ['precat-questions', sessionId] });
      toast.success('Pre-CAT submitted successfully');
    },
    onError: (error: any) => {
      toast.error(error.detail || error.message || 'Failed to submit Pre-CAT');
    },
  });
}

// Student dashboard hook
export interface Recommendation {
  cycle: string;
  recommendation_md: string;
  videos: Array<{
    title: string;
    url: string;
    channel?: string;
    description?: string;
  }>;
}

export interface RiskAnalysis {
  cycle: string;
  status: string;
  details_md: string;
}

export interface StudentDashboard {
  recommendations: Recommendation[];
  risk_analysis: RiskAnalysis[];
  semester_roadmap: string;
}

export function useStudentDashboard(studentId: string, subjectId: string) {
  return useQuery<StudentDashboard>({
    queryKey: ['student-dashboard', studentId, subjectId],
    queryFn: async () => {
      try {
        return await apiClient.get<StudentDashboard>(`/student/${studentId}/dashboard/${subjectId}`);
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch student dashboard');
        throw error;
      }
    },
    enabled: !!studentId && !!subjectId,
  });
}
