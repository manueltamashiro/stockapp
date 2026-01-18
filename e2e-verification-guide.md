# E2E Verification Guide for Stock Analysis Application

## Prerequisites

Before starting the E2E verification, ensure:

1. **Python virtual environment is set up** (backend):
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Node.js dependencies are installed** (frontend):
   ```bash
   cd frontend
   npm install
   ```

3. **Database is initialized**:
   ```bash
   cd backend
   python init_db.py
   ```

4. **ZAI_API_KEY is configured** (optional, for AI insights):
   - Edit `backend/.env`
   - Add your API key from https://open.bigmodel.cn/
   - Format: `ZAI_API_KEY=id.secret`
   - Note: AI insights will skip personalization if API key is not configured

## Starting the Services

### Terminal 1: Start Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn main:app --reload --port 8001
```
Backend should start at: http://localhost:8001

### Terminal 2: Start Frontend
```bash
cd frontend
npm run dev
```
Frontend should start at: http://localhost:3000

## E2E Verification Steps

### Step 1: Open Application
1. Open browser to http://localhost:3000
2. ✅ Verify: Dashboard loads without errors
3. ✅ Verify: No console errors (check browser DevTools)
4. ✅ Verify: Navigation shows Dashboard, Portfolio, Watchlist, Profile

### Step 2: Complete Profile Questionnaire
1. Click "Profile" in navigation or go to http://localhost:3000/profile
2. ✅ Verify: Profile page loads with questionnaire
3. Fill in the form:
   - Annual Income: 100000
   - Investment Amount: 50000
   - Risk Tolerance: Moderate
   - Investment Horizon: 10
   - Investment Goals: Long-term growth and retirement planning
4. Click "Save Profile"
5. ✅ Verify: Success message displays
6. ✅ Verify: Profile summary shows your data
7. Refresh the page
8. ✅ Verify: Profile data persists after refresh

### Step 3: Add Stock to Portfolio
1. Navigate to Portfolio page or go to http://localhost:3000/portfolio
2. ✅ Verify: Empty portfolio message displays
3. Click "Go to Portfolio" button
4. On Portfolio page, look for "Add Stock" button
   - Note: If no add button exists, add stock via API:
   ```bash
   curl -X POST http://localhost:8001/api/portfolio \
     -H "Content-Type: application/json" \
     -d '{
       "symbol": "AAPL",
       "shares": 10,
       "purchase_price": 150.00,
       "notes": "Long-term investment"
     }'
   ```
5. ✅ Verify: Success message or API returns 201
6. Refresh Portfolio page
7. ✅ Verify: AAPL appears in portfolio list
8. ✅ Verify: Shows: symbol, company name (Apple Inc.), shares (10), purchase price ($150.00)
9. ✅ Verify: Current price displays (from yfinance)
10. ✅ Verify: Market value calculates correctly (shares × current price)
11. ✅ Verify: Gain/Loss shows with color coding (green for profit, red for loss)

### Step 4: View Portfolio with Correct Data
1. On Portfolio page, review the displayed data
2. ✅ Verify: Portfolio overview shows total value, total cost, total gains/losses
3. ✅ Verify: Calculations are accurate
4. ✅ Verify: Color coding is correct (green/red/gray)
5. Click "View Details" link on AAPL stock
6. ✅ Verify: Navigates to stock detail page at http://localhost:3000/stocks/AAPL

### Step 5: Add Stock to Watchlist
1. Navigate to Watchlist page or go to http://localhost:3000/watchlist
2. ✅ Verify: Watchlist page loads
3. In the "Add Stock" form:
   - Symbol: TSLA
   - Target Price: 250.00 (optional)
   - Notes: Watching for breakout (optional)
4. Click "Add to Watchlist"
5. ✅ Verify: TSLA appears in watchlist
6. ✅ Verify: Shows symbol, company name (Tesla, Inc.), current price
7. ✅ Verify: Target price displays if provided
8. Refresh the page
9. ✅ Verify: Watchlist data persists after refresh

### Step 6: Request AI Insights for a Stock
1. Go to stock detail page: http://localhost:3000/stocks/AAPL
2. Scroll to "AI-Powered Insights" section
3. Click "Get AI Analysis" button
4. ✅ Verify: Loading state shows with spinner
5. Wait for AI response (may take 10-30 seconds)
6. ⚠️ Note: If ZAI_API_KEY is not configured, AI insights will show an error or use fallback
7. ✅ Verify: One of the following:
   - AI insights display with recommendation (Buy/Sell/Hold)
   - OR error message about missing API key
8. ✅ Verify: If insights display, shows:
   - Recommendation with color coding
   - Confidence level (High/Medium/Low)
   - Detailed analysis text
   - Key points list
   - Risks list

### Step 7: Verify AI Insights Display Using GLM 4.7
1. Review the AI insights section
2. ✅ Verify: Recommendation is prominent and clear
3. ✅ Verify: Analysis text is well-formatted
4. ✅ Verify: Key points have checkmark icons
5. ✅ Verify: Risks have warning icons
6. ✅ Verify: Timestamp shows when analysis was generated
7. Click "Refresh Analysis" button
8. ✅ Verify: Loading state shows
9. ✅ Verify: New analysis generates (may be similar or different)

### Step 8: Close and Reopen Application
1. Close all browser tabs
2. Stop backend service (Ctrl+C in Terminal 1)
3. Stop frontend service (Ctrl+C in Terminal 2)
4. Restart backend:
   ```bash
   cd backend
   source venv/bin/activate
   uvicorn main:app --reload --port 8001
   ```
5. Restart frontend:
   ```bash
   cd frontend
   npm run dev
   ```
6. Open browser to http://localhost:3000

### Step 9: Verify Data Persistence
1. Go to Portfolio page: http://localhost:3000/portfolio
2. ✅ Verify: AAPL stock still in portfolio
3. ✅ Verify: All data matches what you entered (shares, purchase price, notes)
4. ✅ Verify: Current price updates to latest data
5. Go to Watchlist page: http://localhost:3000/watchlist
6. ✅ Verify: TSLA stock still in watchlist
7. ✅ Verify: Target price and notes persist
8. Go to Profile page: http://localhost:3000/profile
9. ✅ Verify: All profile data persists (income, investments, risk, goals, horizon)

## Additional Verification Tests

### API Health Check
```bash
curl http://localhost:8001/api/health
```
✅ Expected: `{"status": "healthy", "database": "connected"}`

### API Documentation
1. Open http://localhost:8001/docs
2. ✅ Verify: All endpoints are documented
3. ✅ Verify: Try out the "Execute" buttons work

### Database Persistence
```bash
cd backend
sqlite3 data/stocks.db "SELECT * FROM portfolio;"
sqlite3 data/stocks.db "SELECT * FROM watchlist;"
sqlite3 data/stocks.db "SELECT * FROM profile;"
```
✅ Expected: Data shows in all tables

## Error Scenarios to Test

### 1. Invalid Stock Symbol
- Try adding "INVALID123" to portfolio
- ✅ Verify: User-friendly error message
- ✅ Verify: No crash or console errors

### 2. Backend Offline
- Stop backend service
- Try loading portfolio
- ✅ Verify: User-friendly error message
- ✅ Verify: "Unable to connect" message displays

### 3. Empty States
- Clear all stocks from portfolio
- ✅ Verify: Helpful empty state message
- ✅ Verify: Call-to-action button displays

## Success Criteria

All steps with ✅ must pass for the E2E verification to be considered successful.

### Total Checks: 50+
### Required Pass Rate: 100%

## Troubleshooting

### Port Already in Use
If port 8001 is in use, change backend port:
```bash
uvicorn main:app --reload --port 8002
```
Then update frontend API URLs in `lib/api.ts` (temporary testing only).

### Database Locked
If database is locked:
```bash
cd backend
rm data/stocks.db
python init_db.py
```

### Frontend Can't Connect to Backend
- Verify backend is running
- Check browser console for CORS errors
- Verify backend URL in frontend `lib/api.ts` matches backend port

## Verification Report Template

After completing the verification, create a report:

```
Date: [DATE]
Tester: [NAME]

Results:
- Step 1 (Open Application): ✅ PASS / ❌ FAIL
- Step 2 (Profile Questionnaire): ✅ PASS / ❌ FAIL
- Step 3 (Add Stock to Portfolio): ✅ PASS / ❌ FAIL
- Step 4 (View Portfolio Data): ✅ PASS / ❌ FAIL
- Step 5 (Add to Watchlist): ✅ PASS / ❌ FAIL
- Step 6 (Request AI Insights): ✅ PASS / ❌ FAIL / ⚠️ SKIP (No API key)
- Step 7 (Verify AI Insights): ✅ PASS / ❌ FAIL / ⚠️ SKIP (No API key)
- Step 8 (Restart Application): ✅ PASS / ❌ FAIL
- Step 9 (Data Persistence): ✅ PASS / ❌ FAIL

Issues Found:
1. [Description]
2. [Description]

Overall Result: ✅ PASS / ❌ FAIL
```
