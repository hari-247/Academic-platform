import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/api-client';
import { toast } from 'sonner';

// Types
export interface Subject {
  id: string;
  code: string;
  title: string;
  metadata_json: Record<string, any>;
  created_at: string;
}

export interface Student {
  id: string;
  roll_no: string;
  name: string;
  username: string;
  subject_id: string | null;
  created_at: string;
}

export interface PreCATSession {
  session_id: string;
  subject_id: string;
  student_id: string;
  cycle: 'CAT1' | 'CAT2';
  question_count: number;
  score: number;
  max_score: number;
  created_at: string;
}

export interface PreCATGenerateRequest {
  subject_id: string;
  student_id: string;
  cycle: string;
  question_count?: number;
  co_targets?: string[];
}

export interface PreCATGenerateResponse {
  session_id: string;
  question_count: number;
}

// Subjects hooks
export function useSubjects() {
  return useQuery<Subject[]>({
    queryKey: ['subjects'],
    queryFn: async () => {
      try {
        return await apiClient.get<Subject[]>('/staff/subjects');
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch subjects');
        throw error;
      }
    },
  });
}

export function useCreateSubject() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (data: { code: string; title: string; metadata_json?: Record<string, any> }) => {
      return await apiClient.post('/staff/subjects', data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['subjects'] });
      toast.success('Subject created successfully');
    },
    onError: (error: any) => {
      toast.error(error.detail || error.message || 'Failed to create subject');
    },
  });
}

// Students hooks
export function useStudents() {
  return useQuery<Student[]>({
    queryKey: ['students'],
    queryFn: async () => {
      try {
        return await apiClient.get<Student[]>('/staff/students');
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch students');
        throw error;
      }
    },
  });
}

export function useCreateStudent() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (data: {
      roll_no: string;
      name: string;
      username: string;
      password: string;
      subject_code?: string;
    }) => {
      return await apiClient.post('/staff/students', data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['students'] });
      toast.success('Student created successfully');
    },
    onError: (error: any) => {
      toast.error(error.detail || error.message || 'Failed to create student');
    },
  });
}

// Pre-CAT hooks
export function usePreCATSessions(filters?: {
  subject_id?: string;
  student_id?: string;
  cycle?: string;
}) {
  const params = new URLSearchParams();
  if (filters?.subject_id) params.append('subject_id', filters.subject_id);
  if (filters?.student_id) params.append('student_id', filters.student_id);
  if (filters?.cycle) params.append('cycle', filters.cycle);
  
  const queryString = params.toString();
  const url = `/staff/precat/sessions${queryString ? `?${queryString}` : ''}`;
  
  return useQuery<PreCATSession[]>({
    queryKey: ['precat-sessions', filters],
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

export function useGeneratePreCAT() {
  const queryClient = useQueryClient();
  
  return useMutation<PreCATGenerateResponse, any, PreCATGenerateRequest>({
    mutationFn: async (data) => {
      return await apiClient.post<PreCATGenerateResponse>('/staff/precat/generate', data);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['precat-sessions'] });
      toast.success('Pre-CAT session generated successfully');
    },
    onError: (error: any) => {
      toast.error(error.detail || error.message || 'Failed to generate Pre-CAT');
    },
  });
}

// Analytics hooks
export interface RiskSummary {
  subject_id: string | null;
  cycle: string | null;
  total_reports: number;
  status_counts: Record<string, number>;
  average_pre_cat_percent: number;
  average_cat_percent: number;
  weak_co_counts: Record<string, number>;
  all_weak_counts: Record<string, number>;
}

export interface ClassRiskAnalytics {
  subject_id: string | null;
  cycle: string | null;
  student_count: number;
  status_counts: Record<string, number>;
  avg_pre_cat_percent: number;
  avg_cat_percent: number;
  weak_co_rank: Record<string, number>;
  popular_recommendations: string[];
  recommended_videos: Array<{
    title: string;
    url: string;
    channel?: string;
    description?: string;
  }>;
}

export interface StudentPerformanceRow {
  student_id: string;
  roll_no: string;
  name: string;
  username: string;
  co1: number;
  co2: number;
  co3: number;
  co4: number;
  co5: number;
  total: number;
  risk_status: string;
}

export interface StudentsPerformanceTable {
  subject_id: string | null;
  cycle: string;
  total_students: number;
  rows: StudentPerformanceRow[];
}

export function useRiskSummary(filters?: { subject_id?: string; cycle?: string }) {
  const params = new URLSearchParams();
  if (filters?.subject_id) params.append('subject_id', filters.subject_id);
  if (filters?.cycle) params.append('cycle', filters.cycle);
  
  const queryString = params.toString();
  const url = `/staff/risk/summary${queryString ? `?${queryString}` : ''}`;
  
  return useQuery<RiskSummary>({
    queryKey: ['risk-summary', filters],
    queryFn: async () => {
      try {
        return await apiClient.get<RiskSummary>(url);
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch risk summary');
        throw error;
      }
    },
  });
}

export function useClassRiskAnalytics(filters?: { subject_id?: string; cycle?: string }) {
  const params = new URLSearchParams();
  if (filters?.subject_id) params.append('subject_id', filters.subject_id);
  if (filters?.cycle) params.append('cycle', filters.cycle);
  
  const queryString = params.toString();
  const url = `/staff/analytics/class-risk${queryString ? `?${queryString}` : ''}`;
  
  return useQuery<ClassRiskAnalytics>({
    queryKey: ['class-risk-analytics', filters],
    queryFn: async () => {
      try {
        return await apiClient.get<ClassRiskAnalytics>(url);
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch class risk analytics');
        throw error;
      }
    },
  });
}

export function useStudentsPerformanceTable(filters?: { subject_id?: string; cycle?: string }) {
  const params = new URLSearchParams();
  if (filters?.subject_id) params.append('subject_id', filters.subject_id);
  if (filters?.cycle) params.append('cycle', filters.cycle);
  
  const queryString = params.toString();
  const url = `/staff/analytics/students-table${queryString ? `?${queryString}` : ''}`;
  
  return useQuery<StudentsPerformanceTable>({
    queryKey: ['students-performance-table', filters],
    queryFn: async () => {
      try {
        return await apiClient.get<StudentsPerformanceTable>(url);
      } catch (error: any) {
        toast.error(error.message || 'Failed to fetch students performance table');
        throw error;
      }
    },
  });
}
