# YouTube API Setup Guide

## Quick Setup (5 minutes)

### Step 1: Get YouTube Data API Key

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/

2. **Create or Select Project**
   - Click "Select a project" at the top
   - Click "NEW PROJECT"
   - Name it: "Academic Platform" (or any name)
   - Click "CREATE"

3. **Enable YouTube Data API v3**
   - In the search bar, type "YouTube Data API v3"
   - Click on "YouTube Data API v3"
   - Click "ENABLE"

4. **Create API Key**
   - Click "Credentials" in the left sidebar
   - Click "+ CREATE CREDENTIALS" at the top
   - Select "API key"
   - Copy the API key that appears
   - (Optional) Click "RESTRICT KEY" to add restrictions:
     - API restrictions: Select "YouTube Data API v3"
     - Application restrictions: None (for development)

### Step 2: Add API Key to Backend

Create or update `.env` file in your backend directory:

```bash
# In: /Users/hariharasudhan/Documents/academic_platform_backend copy/.env

YOUTUBE_API_KEY=REDACTED
ACADEMIC_MONGO_URI=mongodb://localhost:27017
ACADEMIC_DB_NAME=academic_platform
```

Replace `REDACTED` with your actual API key.

### Step 3: Restart Backend

```bash
# Stop the backend (Ctrl+C)
# Start it again
uvicorn app.main:app --reload --port 8000
```

### Step 4: Test It!

1. Go to student portal: http://localhost:5173/student
2. Take a Pre-CAT assessment
3. Submit it
4. Scroll down to see real YouTube video recommendations!

## API Quota Information

### Free Tier Limits:
- **10,000 units per day** (free)
- Each search costs ~100 units
- Each video details request costs ~1 unit
- Our implementation uses ~103 units per recommendation request
- **You can make ~97 recommendation requests per day**

### Quota Usage:
- 1 Pre-CAT submission = 1 recommendation request
- 3 weak COs × 2 videos each = 6 videos
- 1 search (100 units) + 6 video details (6 units) = 106 units

### Monitor Quota:
- Go to: https://console.cloud.google.com/apis/api/youtube.googleapis.com/quotas
- View your daily usage
- Resets at midnight Pacific Time

## Troubleshooting

### "YOUTUBE_API_KEY not found"
- Check if `.env` file exists in backend directory
- Check if the key name is exactly `YOUTUBE_API_KEY`
- Restart the backend after adding the key

### "API key not valid"
- Make sure you copied the entire key
- Check if YouTube Data API v3 is enabled
- Try creating a new API key

### "Quota exceeded"
- You've hit the daily limit (10,000 units)
- Wait until midnight PT for reset
- Or upgrade to paid tier in Google Cloud

### No videos showing
- Check backend console for error messages
- Verify API key is correct
- Check if YouTube is accessible in your region
- Try the fallback: Videos will show even without API key (mock data)

## Cost Estimation (If Upgrading)

If you need more than 10,000 units/day:
- Additional units cost: $0.00 - $0.05 per 1,000 units
- 100,000 units/day ≈ $0-$5/day
- Most educational use cases stay within free tier

## Security Best Practices

### For Development:
✅ Use `.env` file (already set up)
✅ Add `.env` to `.gitignore` (don't commit API keys)
✅ Use API restrictions in Google Cloud Console

### For Production:
✅ Use environment variables on server
✅ Restrict API key to your domain
✅ Enable IP restrictions if possible
✅ Monitor usage regularly
✅ Set up billing alerts

## Alternative: Use Mock Data

If you don't want to set up YouTube API right now, the system will automatically use mock video data with sample thumbnails and links. Everything will still work, just with placeholder videos.

To use mock data:
- Simply don't add `YOUTUBE_API_KEY` to `.env`
- The system will detect this and use fallback videos
- You'll see sample educational videos from Khan Academy, 3Blue1Brown, etc.

## Need Help?

- Google Cloud Console: https://console.cloud.google.com/
- YouTube API Docs: https://developers.google.com/youtube/v3
- API Key Help: https://support.google.com/googleapi/answer/6158862

---

**That's it! You're ready to see real YouTube video recommendations in your app! 🎉**
