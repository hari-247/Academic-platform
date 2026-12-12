# 🐛 Debug: "Unable to Connect to Server" Error

## What You Need to Do

### Step 1: Open Browser DevTools

1. Open your browser (Chrome/Firefox/Safari)
2. Press **F12** (or **Cmd+Option+I** on Mac)
3. Go to the **Console** tab

### Step 2: Access Your App

Go to: `http://localhost:8081/staff` (or whatever port your frontend is on)

### Step 3: Look for These Messages in Console

You should see:
```
API Client initialized with base URL: http://localhost:8000
[API] GET http://localhost:8000/staff/subjects
```

**If you see an error after that, tell me what it says!**

Common errors and what they mean:

#### Error 1: "CORS policy"
```
Access to fetch at 'http://localhost:8000/staff/subjects' from origin 'http://localhost:8081' 
has been blocked by CORS policy
```
**Solution**: Backend CORS needs to be updated (I'll fix this)

#### Error 2: "Failed to fetch"
```
TypeError: Failed to fetch
```
**Solution**: Backend is not running or not accessible

#### Error 3: "net::ERR_CONNECTION_REFUSED"
```
GET http://localhost:8000/staff/subjects net::ERR_CONNECTION_REFUSED
```
**Solution**: Backend is definitely not running on port 8000

### Step 4: Test Backend Directly

Open a new browser tab and go to:
```
http://localhost:8000/health
```

**What do you see?**

- ✅ `{"status":"ok"}` → Backend is working!
- ❌ "This site can't be reached" → Backend is NOT running!

### Step 5: Check Network Tab

In DevTools, go to **Network** tab:
1. Refresh the page
2. Look for requests to `localhost:8000`
3. Click on any failed request (red)
4. Look at the **Headers** and **Response** tabs

**Tell me:**
- What's the status code? (200, 404, 500, etc.)
- What's in the Response tab?
- What's in the Console tab?

## Quick Tests

### Test 1: Is Backend Running?

Open terminal and run:
```bash
curl http://localhost:8000/health
```

**Expected**: `{"status":"ok"}`

### Test 2: Is Backend API Working?

```bash
curl http://localhost:8000/staff/subjects
```

**Expected**: JSON array with subjects

### Test 3: Is Frontend Running?

Check if you can access:
```
http://localhost:8081
```

**Expected**: You see the login page

## Common Solutions

### Solution 1: Backend Not Running

```bash
# Terminal 1
uvicorn app.main:app --reload --port 8000
```

### Solution 2: Frontend Not Running

```bash
# Terminal 2
cd "bright-spark-route-main copy"
npm run dev
```

### Solution 3: CORS Issue

The backend needs to allow requests from your frontend port. 

**Current allowed origins in backend:**
- http://localhost:5173
- http://localhost:8080
- http://localhost:8081

If your frontend is on a different port, I need to add it!

### Solution 4: Wrong API URL

Check the console for:
```
API Client initialized with base URL: http://localhost:8000
```

If it says something else, the `.env` file is wrong.

## What to Tell Me

Please check the browser console and tell me:

1. **What port is your frontend on?** (Look at the URL bar)
2. **What does the console say?** (Copy the error messages)
3. **Can you access http://localhost:8000/health?** (Yes/No and what you see)
4. **What's in the Network tab?** (Any failed requests?)

With this information, I can fix the exact issue!
