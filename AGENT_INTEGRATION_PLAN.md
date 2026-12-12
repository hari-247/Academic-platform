# YT Agent & Blooms Agent Integration Plan

## Overview
This plan outlines the integration of two AI agents into the Academic Performance Platform:
1. **Blooms Agent** - AI-powered question generation for staff
2. **YT Agent** - Intelligent video recommendations for students

---

## 🎯 Feature 1: Blooms Agent Integration (Staff Side)

### Location: Staff Pre-CAT Generation Page
**File**: `bright-spark-route-main copy/src/pages/staff/PreCATPage.tsx`

### What We'll Add:

#### 1.1 Question Generation Dialog
- **Trigger**: Click "Generate Pre-CAT" button
- **UI Components**:
  - Modal/Dialog with form fields:
    - Subject dropdown (from database)
    - Student dropdown (from database)
    - Cycle selection (CAT1/CAT2)
    - Question count slider (10-50 questions)
    - CO targets multi-select (CO1, CO2, CO3, CO4, CO5)
    - Bloom level distribution selector:
      - Remember (%)
      - Understand (%)
      - Apply (%)
      - Analyze (%)
      - Evaluate (%)
      - Create (%)
  - Loading state with progress indicator
  - Success/Error feedback

#### 1.2 Generated Questions Preview
- **After Generation**:
  - Show preview of generated questions
  - Display question breakdown by:
    - CO distribution chart
    - Bloom level distribution chart
  - Allow editing individual questions
  - Regenerate specific questions option
  - Save and assign to student button

#### 1.3 Backend Integration Point
**File**: `app/services/qp_service.py`
- Replace TODO comment with actual Blooms agent API call
- Input format:
  ```python
  {
    "subject_code": "MA3151",
    "subject_title": "Matrices and Calculus",
    "co_targets": ["CO1", "CO2", "CO3"],
    "bloom_distribution": {
      "Remember": 20,
      "Understand": 30,
      "Apply": 30,
      "Analyze": 20
    },
    "question_count": 25,
    "cycle": "CAT1"
  }
  ```
- Expected output:
  ```python
  [
    {
      "question_text": "What is the determinant of...",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_option": 2,
      "co": "CO1",
      "unit": "UNIT 1",
      "bloom_level": "Apply"
    },
    ...
  ]
  ```

---

## 🎥 Feature 2: YT Agent Integration (Student Side)

### Location: Student Pre-CAT Results Page
**File**: `bright-spark-route-main copy/src/pages/student/StudentPreCAT.tsx`

### What We'll Add:

#### 2.1 Enhanced Results Screen (After Submission)
Replace the current simple results with:

**Section A: Performance Summary**
- Overall score with visual gauge
- CO-wise performance breakdown:
  - CO1: 80% ✓ (Strong)
  - CO2: 45% ⚠️ (Weak)
  - CO3: 60% ⚠️ (Needs Improvement)
  - CO4: 85% ✓ (Strong)
  - CO5: 50% ⚠️ (Weak)
- Bloom level performance:
  - Remember: 90%
  - Understand: 70%
  - Apply: 40% (Weak area)
  - Analyze: 60%

**Section B: Personalized Feedback**
- AI-generated diagnostic feedback
- Specific areas to focus on
- Study recommendations

**Section C: Video Recommendations (YT Agent)**
- **For each weak CO** (< 60%):
  - Section header: "Recommended Videos for CO2"
  - 3-5 curated video cards showing:
    - Video thumbnail (from YouTube)
    - Video title
    - Channel name
    - Duration
    - Relevance score/badge
    - "Watch Now" button (opens in new tab)
  - Videos organized by topic/concept
  
**Section D: Action Items**
- Downloadable study plan
- Schedule next practice session
- View detailed question-by-question analysis

#### 2.2 Video Recommendation Card Component
**New File**: `bright-spark-route-main copy/src/components/VideoRecommendationCard.tsx`
```typescript
interface VideoRecommendation {
  title: string;
  url: string;
  channel: string;
  thumbnail?: string;
  duration?: string;
  relevance_score?: number;
  description?: string;
}
```

#### 2.3 Backend Integration Point
**File**: `app/services/recommendation_service.py`
- Replace TODO comment with actual YT agent API call
- Input format:
  ```python
  {
    "weak_cos": ["CO2", "CO3", "CO5"],
    "subject_title": "Matrices and Calculus",
    "cycle": "CAT1",
    "student_performance": {
      "CO2": 45,
      "CO3": 60,
      "CO5": 50
    },
    "bloom_weak_areas": ["Apply", "Analyze"]
  }
  ```
- Expected output:
  ```python
  {
    "recommendations": [
      {
        "co": "CO2",
        "videos": [
          {
            "title": "Differential Calculus Made Easy",
            "url": "https://youtube.com/watch?v=...",
            "channel": "Khan Academy",
            "thumbnail": "https://...",
            "duration": "15:30",
            "relevance_score": 95,
            "description": "Clear explanation of limits and derivatives"
          },
          ...
        ]
      },
      ...
    ],
    "study_plan": "Focus on CO2 first, then CO5..."
  }
  ```

---

## 📊 Feature 3: Analytics Dashboard Updates

### Location: Staff Dashboard
**File**: `bright-spark-route-main copy/src/pages/staff/StaffDashboard.tsx`

### What We'll Add:

#### 3.1 Blooms Agent Usage Statistics
- Total questions generated this month
- Most used CO targets
- Average Bloom level distribution
- Question quality metrics (if available from agent)

#### 3.2 Student Engagement Metrics
- Video watch rates
- Most watched videos
- Correlation between video watching and performance improvement

---

## 🔧 Technical Implementation Details

### Frontend Changes

#### New API Hooks Needed:
**File**: `bright-spark-route-main copy/src/hooks/api/staff.ts`
```typescript
// Add to existing hooks
export function useGenerateQuestionsWithBlooms() {
  return useMutation({
    mutationFn: async (data: BloomsGenerateRequest) => {
      return await apiClient.post('/staff/precat/generate-with-blooms', data);
    },
    onSuccess: () => {
      toast.success('Questions generated successfully');
    },
  });
}
```

**File**: `bright-spark-route-main copy/src/hooks/api/student.ts`
```typescript
// Add to existing hooks
export function useVideoRecommendations(sessionId: string) {
  return useQuery({
    queryKey: ['video-recommendations', sessionId],
    queryFn: async () => {
      return await apiClient.get(`/student/precat/${sessionId}/recommendations`);
    },
  });
}
```

### Backend Changes

#### New Endpoints Needed:

**File**: `app/routers/staff.py`
```python
@router.post("/precat/generate-with-blooms")
def generate_with_blooms_agent(payload: BloomsGenerateRequest, db: Database = Depends(get_db)):
    """
    Generate Pre-CAT questions using Blooms agent with advanced parameters
    """
    # Call enhanced Blooms agent with bloom distribution
    pass
```

**File**: `app/routers/student.py`
```python
@router.get("/precat/{session_id}/recommendations")
def get_video_recommendations(session_id: str, db: Database = Depends(get_db)):
    """
    Get personalized video recommendations based on Pre-CAT performance
    """
    # Call YT agent with performance data
    pass
```

---

## 🎨 UI/UX Enhancements

### Design Principles:
1. **Progressive Disclosure**: Show basic results first, expand for detailed feedback
2. **Visual Hierarchy**: Use color coding for performance levels (green/yellow/red)
3. **Actionable Insights**: Every piece of feedback should have a clear action
4. **Mobile Responsive**: All new components work on mobile devices

### Component Library:
- Use existing shadcn/ui components
- New custom components:
  - `VideoRecommendationCard`
  - `PerformanceGauge`
  - `COBreakdownChart`
  - `BloomDistributionSelector`
  - `QuestionPreviewCard`

---

## 📝 Implementation Phases

### Phase 1: Blooms Agent Integration (Staff)
1. Create question generation dialog UI
2. Add Blooms agent API integration
3. Implement question preview and editing
4. Add validation and error handling
5. Test with sample data

### Phase 2: YT Agent Integration (Student)
1. Enhance Pre-CAT results screen
2. Create video recommendation components
3. Add YT agent API integration
4. Implement video tracking (optional)
5. Test with sample data

### Phase 3: Polish & Analytics
1. Add usage analytics
2. Implement caching for video recommendations
3. Add feedback mechanism for video quality
4. Performance optimization
5. End-to-end testing

---

## 🔐 Security & Privacy Considerations

1. **API Keys**: Store Blooms and YT agent API keys in environment variables
2. **Rate Limiting**: Implement rate limits for agent API calls
3. **Data Privacy**: Don't send student PII to external agents
4. **Error Handling**: Graceful fallbacks if agents are unavailable
5. **Caching**: Cache video recommendations to reduce API calls

---

## 📊 Success Metrics

### Blooms Agent:
- Question generation time < 30 seconds
- Question quality rating by staff > 4/5
- Reduction in manual question creation time by 70%

### YT Agent:
- Video recommendation relevance > 80%
- Student engagement with videos > 60%
- Performance improvement correlation with video watching

---

## 🚀 Next Steps

1. **Review this plan** - Confirm features and approach
2. **Provide agent API details** - Share Blooms and YT agent API documentation
3. **Prioritize features** - Which phase to implement first?
4. **Set up agent credentials** - API keys and endpoints
5. **Begin implementation** - Start with Phase 1 or Phase 2

---

## 📋 Files That Will Be Modified

### Frontend:
- ✏️ `bright-spark-route-main copy/src/pages/staff/PreCATPage.tsx`
- ✏️ `bright-spark-route-main copy/src/pages/student/StudentPreCAT.tsx`
- ✏️ `bright-spark-route-main copy/src/hooks/api/staff.ts`
- ✏️ `bright-spark-route-main copy/src/hooks/api/student.ts`
- ➕ `bright-spark-route-main copy/src/components/VideoRecommendationCard.tsx` (new)
- ➕ `bright-spark-route-main copy/src/components/QuestionGenerationDialog.tsx` (new)
- ➕ `bright-spark-route-main copy/src/components/PerformanceBreakdown.tsx` (new)

### Backend:
- ✏️ `app/services/qp_service.py`
- ✏️ `app/services/recommendation_service.py`
- ✏️ `app/routers/staff.py`
- ✏️ `app/routers/student.py`
- ✏️ `app/schemas.py` (add new request/response models)

---

## ❓ Questions for You

1. **Agent APIs**: Do you have the Blooms and YT agent API documentation/endpoints?
2. **Priority**: Should we start with Blooms agent (staff) or YT agent (student) first?
3. **Design**: Any specific design preferences or existing design system to follow?
4. **Features**: Any additional features you'd like to see in the integration?
5. **Timeline**: What's the target timeline for this integration?

Please review this plan and let me know if you'd like any changes or additions!
