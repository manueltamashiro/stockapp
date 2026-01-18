#!/bin/bash

# Automated E2E API Tests
# This script tests the complete user flow using API calls

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BACKEND_URL="http://localhost:8001"
FRONTEND_URL="http://localhost:3000"

# Test counters
TESTS_PASSED=0
TESTS_FAILED=0
TESTS_TOTAL=0

# Helper functions
print_header() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

print_test() {
    echo -e "${BLUE}TEST:${NC} $1"
}

print_pass() {
    echo -e "${GREEN}✅ PASS:${NC} $1"
    ((TESTS_PASSED++))
    ((TESTS_TOTAL++))
}

print_fail() {
    echo -e "${RED}❌ FAIL:${NC} $1"
    ((TESTS_FAILED++))
    ((TESTS_TOTAL++))
}

print_skip() {
    echo -e "${YELLOW}⚠️  SKIP:${NC} $1"
    ((TESTS_TOTAL++))
}

print_info() {
    echo -e "${BLUE}ℹ️  INFO:${NC} $1"
}

# Start testing
print_header "E2E API Tests for Stock Analysis Application"

# Check if backend is running
print_test "Checking if backend is running"
if curl -s "${BACKEND_URL}/api/health" > /dev/null; then
    print_pass "Backend is running at ${BACKEND_URL}"
else
    print_fail "Backend is not running at ${BACKEND_URL}"
    echo "Please start the backend first:"
    echo "  cd backend && source venv/bin/activate && uvicorn main:app --port 8001"
    exit 1
fi

# Test 1: Health Check
print_header "Test 1: Health Check"
print_test "Testing /api/health endpoint"
HEALTH_RESPONSE=$(curl -s "${BACKEND_URL}/api/health")
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    print_pass "Health check returned 'healthy' status"
    print_info "Response: $HEALTH_RESPONSE"
else
    print_fail "Health check failed"
    print_info "Response: $HEALTH_RESPONSE"
fi

# Test 2: Profile Management
print_header "Test 2: Profile Questionnaire"

# Clean up any existing profile
print_test "Cleaning up existing profile (if any)"
curl -s -X DELETE "${BACKEND_URL}/api/profile" > /dev/null 2>&1 || true

# Create profile
print_test "Creating user profile"
PROFILE_RESPONSE=$(curl -s -X PUT "${BACKEND_URL}/api/profile" \
    -H "Content-Type: application/json" \
    -d '{
        "annual_income": 100000,
        "investment_amount": 50000,
        "risk_tolerance": "moderate",
        "investment_horizon": 10,
        "investment_goals": "Long-term growth and retirement planning"
    }')

if echo "$PROFILE_RESPONSE" | grep -q "annual_income"; then
    print_pass "Profile created successfully"
    print_info "Income: \$100,000, Investments: \$50,000, Risk: Moderate"
else
    print_fail "Failed to create profile"
    print_info "Response: $PROFILE_RESPONSE"
fi

# Get profile
print_test "Retrieving profile"
GET_PROFILE_RESPONSE=$(curl -s "${BACKEND_URL}/api/profile")
if echo "$GET_PROFILE_RESPONSE" | grep -q "moderate"; then
    print_pass "Profile retrieved successfully"
    print_info "Risk tolerance: moderate"
else
    print_fail "Failed to retrieve profile"
    print_info "Response: $GET_PROFILE_RESPONSE"
fi

# Test 3: Stock Data
print_header "Test 3: Stock Data Fetching"

print_test "Fetching AAPL stock data"
STOCK_RESPONSE=$(curl -s "${BACKEND_URL}/api/stocks/AAPL")
if echo "$STOCK_RESPONSE" | grep -q "Apple"; then
    print_pass "AAPL stock data fetched successfully"
    COMPANY_NAME=$(echo "$STOCK_RESPONSE" | grep -o '"company_name":"[^"]*"' | cut -d'"' -f4)
    print_info "Company: $COMPANY_NAME"
else
    print_fail "Failed to fetch AAPL stock data"
    print_info "Response: $STOCK_RESPONSE"
fi

print_test "Fetching historical data for AAPL"
HISTORY_RESPONSE=$(curl -s "${BACKEND_URL}/api/stocks/AAPL/history?period=1mo")
if echo "$HISTORY_RESPONSE" | grep -q "\["; then
    print_pass "Historical data fetched successfully"
    HISTORY_COUNT=$(echo "$HISTORY_RESPONSE" | jq '. | length' 2>/dev/null || echo "N/A")
    print_info "Data points: $HISTORY_COUNT"
else
    print_fail "Failed to fetch historical data"
fi

# Test 4: Portfolio Management
print_header "Test 4: Portfolio Management"

# Clean up any existing portfolio items
print_test "Cleaning up existing portfolio (if any)"
PORTFOLIO_LIST=$(curl -s "${BACKEND_URL}/api/portfolio")
echo "$PORTFOLIO_LIST" | jq -r '.[].id' 2>/dev/null | while read -r item_id; do
    curl -s -X DELETE "${BACKEND_URL}/api/portfolio/${item_id}" > /dev/null 2>&1 || true
done

# Add stock to portfolio
print_test "Adding AAPL to portfolio (10 shares @ \$150.00)"
ADD_PORTFOLIO_RESPONSE=$(curl -s -X POST "${BACKEND_URL}/api/portfolio" \
    -H "Content-Type: application/json" \
    -d '{
        "symbol": "AAPL",
        "shares": 10,
        "purchase_price": 150.00,
        "notes": "Long-term investment"
    }')

if echo "$ADD_PORTFOLIO_RESPONSE" | grep -q "id"; then
    print_pass "Stock added to portfolio successfully"
    PORTFOLIO_ITEM_ID=$(echo "$ADD_PORTFOLIO_RESPONSE" | grep -o '"id":[0-9]*' | cut -d':' -f2)
    print_info "Portfolio item ID: $PORTFOLIO_ITEM_ID"
else
    print_fail "Failed to add stock to portfolio"
    print_info "Response: $ADD_PORTFOLIO_RESPONSE"
fi

# Get portfolio
print_test "Retrieving portfolio list"
GET_PORTFOLIO_RESPONSE=$(curl -s "${BACKEND_URL}/api/portfolio")
if echo "$GET_PORTFOLIO_RESPONSE" | grep -q "AAPL"; then
    print_pass "Portfolio retrieved successfully"
    SHARES=$(echo "$GET_PORTFOLIO_RESPONSE" | grep -o '"shares":[0-9]*' | cut -d':' -f2)
    print_info "Shares owned: $SHARES"
else
    print_fail "Failed to retrieve portfolio"
    print_info "Response: $GET_PORTFOLIO_RESPONSE"
fi

# Get portfolio summary
print_test "Retrieving portfolio summary"
SUMMARY_RESPONSE=$(curl -s "${BACKEND_URL}/api/portfolio/summary")
if echo "$SUMMARY_RESPONSE" | grep -q "total_value"; then
    print_pass "Portfolio summary retrieved successfully"
    TOTAL_VALUE=$(echo "$SUMMARY_RESPONSE" | grep -o '"total_value":[0-9.]*' | cut -d':' -f2)
    print_info "Total value: \$$TOTAL_VALUE"
else
    print_fail "Failed to retrieve portfolio summary"
    print_info "Response: $SUMMARY_RESPONSE"
fi

# Test 5: Watchlist Management
print_header "Test 5: Watchlist Management"

# Clean up existing watchlist
print_test "Cleaning up existing watchlist (if any)"
WATCHLIST_RESPONSE=$(curl -s "${BACKEND_URL}/api/watchlist")
echo "$WATCHLIST_RESPONSE" | jq -r '.[].id' 2>/dev/null | while read -r item_id; do
    curl -s -X DELETE "${BACKEND_URL}/api/watchlist/${item_id}" > /dev/null 2>&1 || true
done

# Add stock to watchlist
print_test "Adding TSLA to watchlist (target price \$250.00)"
ADD_WATCHLIST_RESPONSE=$(curl -s -X POST "${BACKEND_URL}/api/watchlist" \
    -H "Content-Type: application/json" \
    -d '{
        "symbol": "TSLA",
        "target_price": 250.00,
        "notes": "Watching for breakout"
    }')

if echo "$ADD_WATCHLIST_RESPONSE" | grep -q "id"; then
    print_pass "Stock added to watchlist successfully"
    WATCHLIST_ITEM_ID=$(echo "$ADD_WATCHLIST_RESPONSE" | grep -o '"id":[0-9]*' | cut -d':' -f2)
    print_info "Watchlist item ID: $WATCHLIST_ITEM_ID"
else
    print_fail "Failed to add stock to watchlist"
    print_info "Response: $ADD_WATCHLIST_RESPONSE"
fi

# Get watchlist
print_test "Retrieving watchlist"
GET_WATCHLIST_RESPONSE=$(curl -s "${BACKEND_URL}/api/watchlist")
if echo "$GET_WATCHLIST_RESPONSE" | grep -q "TSLA"; then
    print_pass "Watchlist retrieved successfully"
    TARGET_PRICE=$(echo "$GET_WATCHLIST_RESPONSE" | grep -o '"target_price":[0-9.]*' | cut -d':' -f2)
    print_info "Target price: \$$TARGET_PRICE"
else
    print_fail "Failed to retrieve watchlist"
    print_info "Response: $GET_WATCHLIST_RESPONSE"
fi

# Test 6: AI Insights (may skip if no API key)
print_header "Test 6: AI Insights"

print_test "Checking for ZAI_API_KEY"
cd backend
if [ -f ".env" ] && grep -q "your_api_key_here" .env; then
    print_skip "AI Insights test skipped (no API key configured)"
    print_info "To enable AI insights, add your ZAI_API_KEY to backend/.env"
else
    print_test "Requesting AI insights for AAPL"
    INSIGHTS_RESPONSE=$(curl -s -X POST "${BACKEND_URL}/api/insights/AAPL" \
        -H "Content-Type: application/json")

    if echo "$INSIGHTS_RESPONSE" | grep -q "recommendation"; then
        print_pass "AI insights generated successfully"
        RECOMMENDATION=$(echo "$INSIGHTS_RESPONSE" | grep -o '"recommendation":"[^"]*"' | cut -d'"' -f4)
        CONFIDENCE=$(echo "$INSIGHTS_RESPONSE" | grep -o '"confidence":"[^"]*"' | cut -d'"' -f4)
        print_info "Recommendation: $RECOMMENDATION, Confidence: $CONFIDENCE"
    elif echo "$INSIGHTS_RESPONSE" | grep -q "API key"; then
        print_skip "AI insights failed (invalid or missing API key)"
    else
        print_fail "Failed to generate AI insights"
        print_info "Response: $INSIGHTS_RESPONSE"
    fi
fi
cd ..

# Test 7: Data Persistence
print_header "Test 7: Data Persistence Verification"

print_test "Verifying profile persists in database"
PROFILE_CHECK=$(curl -s "${BACKEND_URL}/api/profile")
if echo "$PROFILE_CHECK" | grep -q "100000"; then
    print_pass "Profile data persisted correctly"
else
    print_fail "Profile data not persisted"
fi

print_test "Verifying portfolio persists in database"
PORTFOLIO_CHECK=$(curl -s "${BACKEND_URL}/api/portfolio")
if echo "$PORTFOLIO_CHECK" | grep -q "AAPL"; then
    print_pass "Portfolio data persisted correctly"
else
    print_fail "Portfolio data not persisted"
fi

print_test "Verifying watchlist persists in database"
WATCHLIST_CHECK=$(curl -s "${BACKEND_URL}/api/watchlist")
if echo "$WATCHLIST_CHECK" | grep -q "TSLA"; then
    print_pass "Watchlist data persisted correctly"
else
    print_fail "Watchlist data not persisted"
fi

# Test 8: Error Handling
print_header "Test 8: Error Handling"

print_test "Testing invalid stock symbol"
INVALID_STOCK_RESPONSE=$(curl -s "${BACKEND_URL}/api/stocks/INVALID123")
if echo "$INVALID_STOCK_RESPONSE" | grep -q "error\|detail"; then
    print_pass "Invalid stock symbol handled correctly"
else
    print_fail "Invalid stock symbol not handled properly"
fi

print_test "Testing portfolio item not found"
NOT_FOUND_RESPONSE=$(curl -s "${BACKEND_URL}/api/portfolio/99999")
if echo "$NOT_FOUND_RESPONSE" | grep -q "404\|not found\|not exist"; then
    print_pass "Portfolio not found error handled correctly"
else
    print_fail "Portfolio not found error not handled properly"
fi

# Final results
print_header "Test Results Summary"
echo ""
echo -e "${BLUE}Total Tests:${NC} $TESTS_TOTAL"
echo -e "${GREEN}Passed:${NC}      $TESTS_PASSED"
echo -e "${RED}Failed:${NC}      $TESTS_FAILED"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed!${NC}"
    echo ""
    echo "▶️  Next steps:"
    echo "  1. Open $FRONTEND_URL in your browser"
    echo "  2. Verify the UI matches the API test results"
    echo "  3. Complete the browser-based verification in e2e-verification-guide.md"
    exit 0
else
    echo -e "${RED}❌ Some tests failed${NC}"
    echo ""
    echo "Please review the failed tests above and:"
    echo "  1. Check backend logs: backend/backend.log"
    echo "  2. Check frontend logs: frontend/frontend.log"
    echo "  3. Verify all services are running"
    exit 1
fi
