# UI Testing Guide for TAI-Evexia Compass

## Prerequisites
✅ Backend API running at: http://localhost:8000
✅ Angular UI running at: http://localhost:4200

## Testing the Complete Flow in the UI

### Step 1: Open the Application
1. Navigate to http://localhost:4200 in your browser
2. You should see the Evexia application homepage

### Step 2: Navigate to Compass Feature
1. Look for "Compass" in the navigation menu
2. Click on "New Compass" or similar button to create a new compass document

### Step 3: Start Data Extraction (Local Step Functions)
The UI should have sync cards or a form to trigger data extraction:

1. **Look for sync cards** showing:
   - RedTail CRM sync status
   - Orion Advisor sync status
   - Calculation sync status

2. **Click "Start Sync"** or similar button
   - This will trigger the local Step Functions simulation
   - Watch the status cards update from "Pending" → "Running" → "Complete"
   - The execution ID will be displayed

### Step 4: View Extracted Data
Once the sync is complete:
1. You should see client demographics populated
2. Account information should be displayed
3. Portfolio summary should show (even if with demo data)

### Step 5: Generate Meeting Topics
1. **Find the "Meeting Topics" panel**
2. **Click "Generate AI Topics"** button
   - A loading spinner should appear
   - After a few seconds, 5 topics should populate
   - Each topic will show:
     - Department (Growth, Income, Estate, Tax)
     - Priority level (with colored badges)
     - Duration estimate
     - Talking points
     - Action items

3. **Test the collapsible panels**:
   - Click on any panel header to collapse/expand
   - The chevron icon should rotate

### Step 6: Test Financial Calculations
1. Look for calculation panels or buttons for:
   - **RMD Calculator**
   - **Tax Calculator**
   - **Retirement Projections**

2. These should auto-populate with data from the extraction

### Step 7: Generate Compass Document
1. Look for a **"Generate Compass"** button
2. Choose between:
   - Compass v1.0 (9 sections)
   - Compass v2.0 (18 sections)
3. Click generate and wait for the document to be created

### Step 8: Test Auto-Save
1. Make changes to any editable fields
2. Watch for auto-save indicators (usually a small spinner or "Saving..." text)
3. Changes should persist if you refresh the page

## Quick Test Commands (for debugging)

If the UI isn't working, test the API directly:

### Test Step Functions Execution:
```bash
curl -X POST "http://localhost:8000/api/v1/api/compass/create" \
  -H "Content-Type: application/json" \
  -d '{
    "household_id": "test-123",
    "advisor_id": "advisor-456",
    "meeting_date": "2026-02-15"
  }'
```

### Test Topic Generation:
```bash
curl -X POST "http://localhost:8000/api/v1/topics/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "num_topics": 5,
    "departments": ["growth", "income", "estate", "tax"],
    "ai_provider": "template"
  }'
```

## Common Issues and Solutions

### Issue: "Cannot connect to backend"
- Check that backend is running: `curl http://localhost:8000/api/v1/health`
- Check browser console for CORS errors
- Verify environment.ts has correct API URL: `http://localhost:8000/api/v1`

### Issue: "Step Functions not executing"
- Check backend logs for errors
- Verify execution store is initialized
- Try the curl command above to test directly

### Issue: "Topics not generating"
- Check that the topic generation service is imported
- Verify the API endpoint is correct
- Check browser Network tab for failed requests

### Issue: "UI not updating"
- Check browser console for Angular errors
- Verify all TypeScript compilation succeeded
- Try hard refresh: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)

## Expected Results

✅ **Data Extraction**: Should complete in ~1 second (mock data)
✅ **Topic Generation**: Should generate 5 topics in ~1 second
✅ **Compass Generation**: Should create full document in ~1 second
✅ **Calculations**: Should compute instantly
✅ **Auto-save**: Should trigger after 500ms of no typing

## Browser DevTools Tips

1. **Open DevTools**: F12 or right-click → Inspect
2. **Network Tab**: Watch API calls
3. **Console Tab**: Check for errors
4. **Application Tab**: Check localStorage for saved data

## Test Data Available

The system generates demo data including:
- Client: John Smith (age 75)
- Spouse: Jane Smith (age 73)
- Portfolio: $3.5M AUM
- RMD Required: $85,365.85
- Risk Profile: Moderate Conservative