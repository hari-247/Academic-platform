# Video Generation: Static vs Dynamic

## Current State

### ✅ Backend: FULLY DYNAMIC
**File**: `app/services/recommendation_service.py`

The backend is **100% dynamic** and ready to generate personalized videos:

```python
def build_precat_recommendation(weak_cos, subject_title, cycle):
    """
    Dynamically searches YouTube based on student performance
    """
    videos = []
    
    # For each weak CO (e.g., CO2, CO3, CO5)
    for co in weak_cos:
        # Searches YouTube in real-time
        search_query = f"{subject_title} {co} tutorial explanation"
        co_videos = _search_youtube(search_query, max_results=2)
        videos.extend(co_videos)
    
    return videos
```

**What happens when a student submits:**
1. Backend identifies weak COs (e.g., CO2 scored 45%, CO3 scored 55%)
2. Searches YouTube: "Matrices and Calculus CO2 tutorial explanation"
3. Searches YouTube: "Matrices and Calculus CO3 tutorial explanation"
4. Fetches video details (thumbnail, duration, views, description)
5. Calculates relevance score for each video
6. Returns personalized list

**Example Output** (changes based on student performance):
```json
{
  "videos": [
    {
      "title": "Differential Calculus - Limits and Derivatives",
      "url": "https://youtube.com/watch?v=xyz123",
      "thumbnail": "https://img.youtube.com/vi/xyz123/hqdefault.jpg",
      "channel": "Khan Academy",
      "duration": "15:30",
      "view_count": 125000,
      "related_co": "CO2",
      "relevance_score": 92
    },
    // More videos based on weak COs...
  ]
}
```

### ⚠️ Frontend: CURRENTLY STATIC (For Demo)
**File**: `bright-spark-route-main copy/src/pages/student/StudentPreCAT.tsx`

The frontend currently shows **hardcoded mock videos** because:
- It's not yet connected to the real backend API endpoint
- Using sample data for UI demonstration
- Allows testing without backend running

**Current Mock Data**:
```typescript
const mockResult = {
  videos: [
    {
      title: "Matrices and Determinants - Complete Tutorial",
      url: "https://www.youtube.com/watch?v=jNQXAC9IVRw",
      // ... hardcoded data
    }
  ]
};
```

## How to Make It Fully Dynamic

### Option 1: Quick Test (Use Existing Backend Endpoint)

The backend already has the endpoint ready. You just need to connect it:

**Step 1**: Update `StudentPreCAT.tsx` to call the real API:

```typescript
const handleSubmit = async () => {
  setSubmitted(true);
  
  // Call the real backend API
  try {
    const response = await apiClient.post(`/student/precat/${sessionId}/submit`, {
      answers: answers
    });
    
    // Backend returns dynamic videos based on weak COs
    setSubmissionResult(response);
  } catch (error) {
    console.error('Submission failed:', error);
    // Fallback to mock data
    setSubmissionResult(mockResult);
  }
};
```

**Step 2**: Add YouTube API key to backend `.env`:
```bash
YOUTUBE_API_KEY=your_actual_youtube_api_key
```

**Step 3**: Restart backend and test!

### Option 2: See It Working Right Now

You can test the dynamic video generation directly via the backend API:

**1. Start backend with YouTube API key**:
```bash
# Add to .env
YOUTUBE_API_KEY=your_key_here

# Start backend
uvicorn app.main:app --reload --port 8000
```

**2. Test the endpoint directly**:
```bash
# This will return REAL YouTube videos based on weak COs
curl -X POST http://localhost:8000/student/precat/session_123/submit \
  -H "Content-Type: application/json" \
  -d '{"answers": {"q1": 0, "q2": 1}}'
```

**3. You'll see dynamic response**:
```json
{
  "total_score": 5,
  "max_score": 10,
  "videos": [
    {
      "title": "Real YouTube Video Title (changes based on search)",
      "url": "https://youtube.com/watch?v=real_video_id",
      "thumbnail": "https://img.youtube.com/vi/real_video_id/hqdefault.jpg",
      "channel": "Real Channel Name",
      "duration": "12:45",
      "view_count": 234567,
      "related_co": "CO2",
      "relevance_score": 87
    }
  ]
}
```

## Comparison

### Static (Current Frontend):
```
Student submits → Frontend shows hardcoded videos
                  (Same videos every time)
```

### Dynamic (Backend Ready):
```
Student submits → Backend identifies weak COs (CO2, CO5)
                → Searches YouTube for "Subject CO2 tutorial"
                → Searches YouTube for "Subject CO5 tutorial"
                → Fetches video details
                → Calculates relevance
                → Returns personalized videos
                  (Different videos based on performance)
```

## Why Mock Data in Frontend?

Using mock data in the frontend allows:
1. **UI Development**: Test the interface without backend
2. **Fast Iteration**: No API calls during development
3. **Offline Work**: Work without internet/API keys
4. **Consistent Testing**: Same data for UI testing

## Making It Production-Ready

To switch from mock to dynamic:

**1. Connect Frontend to Backend**:
```typescript
// In StudentPreCAT.tsx
import { useSubmitPreCAT } from '@/hooks/api/student';

const submitMutation = useSubmitPreCAT(sessionId);

const handleSubmit = async () => {
  const result = await submitMutation.mutateAsync({ answers });
  setSubmissionResult(result); // Now has real YouTube videos!
};
```

**2. Add YouTube API Key**:
```bash
# Backend .env
YOUTUBE_API_KEY=REDACTED
```

**3. Test Different Scenarios**:
- Student weak in CO1, CO2 → Gets videos for those COs
- Student weak in CO3, CO4, CO5 → Gets different videos
- Different subjects → Completely different videos

## Example: Dynamic Video Generation

**Scenario 1**: Student weak in CO2 (Differential Calculus)
```
Backend searches: "Matrices and Calculus CO2 tutorial"
Returns: Videos about derivatives, limits, continuity
```

**Scenario 2**: Student weak in CO5 (Multiple Integrals)
```
Backend searches: "Matrices and Calculus CO5 tutorial"
Returns: Videos about double integrals, triple integrals
```

**Scenario 3**: Different subject (Computer Architecture)
```
Backend searches: "Computer Architecture CO3 tutorial"
Returns: Videos about pipelining, hazards, branch prediction
```

## Summary

| Component | Status | Description |
|-----------|--------|-------------|
| **Backend** | ✅ Fully Dynamic | Searches YouTube based on weak COs |
| **YouTube API** | ✅ Integrated | Fetches real video data |
| **Relevance Scoring** | ✅ Working | Calculates video relevance |
| **Frontend Display** | ✅ Working | Beautiful video cards |
| **Frontend API Call** | ⚠️ Mock Data | Currently using hardcoded videos |

**To make it 100% dynamic**: Just connect the frontend to the backend API endpoint (5 minutes of work).

The backend is already generating dynamic, personalized videos based on student performance. The frontend just needs to be connected to see them!
