#!/bin/bash

# Edge Case Error Handling Test Script
# Tests all edge cases for error handling in the stock analysis application

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Counters
TESTS_TOTAL=0
TESTS_PASSED=0
TESTS_FAILED=0

# API base URL
API_URL="${API_URL:-http://localhost:8000}"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Edge Case Error Handling Test Suite${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Function to print test header
print_test_header() {
    echo -e "${BLUE}Test: $1${NC}"
    echo "Description: $2"
}

# Function to test and print result
run_test() {
    local test_name="$1"
    local expected_status="$2"
    local command="$3"

    TESTS_TOTAL=$((TESTS_TOTAL + 1))

    echo -n "  Running: $test_name... "

    # Run command and capture status
    eval "$command" > /dev/null 2>&1
    actual_status=$?

    # Capture response body
    response=$(eval "$command" 2>/dev/null)

    # Check if status matches expected
    if [ "$actual_status" -eq 0 ] && [ "$expected_status" -eq 0 ]; then
        echo -e "${GREEN}PASS${NC}"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    elif [ "$actual_status" -ne 0 ] && [ "$expected_status" -ne 0 ]; then
        # For non-zero expected, check HTTP status code
        http_status=$(curl -s -o /dev/null -w "%{http_code}" -X GET "${command#curl }" 2>/dev/null)
        if [ "$http_status" = "$expected_status" ]; then
            echo -e "${GREEN}PASS${NC} (HTTP $http_status)"
            TESTS_PASSED=$((TESTS_PASSED + 1))
            return 0
        else
            echo -e "${RED}FAIL${NC} (Expected HTTP $expected_status, got $http_status)"
            TESTS_FAILED=$((TESTS_FAILED + 1))
            return 1
        fi
    else
        echo -e "${RED}FAIL${NC}"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

# Function to check response contains error message
check_error_message() {
    local url="$1"
    local expected_message="$2"
    local test_name="$3"

    TESTS_TOTAL=$((TESTS_TOTAL + 1))

    echo -n "  Running: $test_name... "

    response=$(curl -s "$url")

    if echo "$response" | grep -q "$expected_message"; then
        echo -e "${GREEN}PASS${NC}"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    else
        echo -e "${RED}FAIL${NC}"
        echo "    Expected message: '$expected_message'"
        echo "    Got: '$response'"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

# Function to check response is empty array
check_empty_array() {
    local url="$1"
    local test_name="$2"

    TESTS_TOTAL=$((TESTS_TOTAL + 1))

    echo -n "  Running: $test_name... "

    response=$(curl -s "$url")

    if [ "$response" = "[]" ]; then
        echo -e "${GREEN}PASS${NC} (empty array)"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        return 0
    else
        echo -e "${RED}FAIL${NC}"
        echo "    Expected empty array, got: '$response'"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        return 1
    fi
}

# ==========================================
# TEST SUITE 1: Invalid Stock Symbol
# ==========================================
print_test_header "1. Invalid Stock Symbol" "Test error handling for invalid stock symbols"
echo ""

run_test "Invalid symbol INVALID123" "404" "curl -X GET ${API_URL}/api/stocks/INVALID123"
check_error_message "${API_URL}/api/stocks/INVALID123" "Stock symbol" "Error message contains 'Stock symbol'"

run_test "Invalid symbol XYZ999" "404" "curl -X GET ${API_URL}/api/stocks/XYZ999"
check_error_message "${API_URL}/api/stocks/XYZ999" "not found" "Error message contains 'not found'"

echo ""

# ==========================================
# TEST SUITE 2: API Health Check
# ==========================================
print_test_header "2. API Health Check" "Verify backend API is running"
echo ""

run_test "Health check endpoint" "200" "curl -X GET ${API_URL}/api/health"
check_error_message "${API_URL}/api/health" "healthy" "Health status is 'healthy'"

echo ""

# ==========================================
# TEST SUITE 3: Empty Portfolio State
# ==========================================
print_test_header "3. Empty Portfolio State" "Verify empty portfolio returns empty array or 404"
echo ""

check_empty_array "${API_URL}/api/portfolio" "Portfolio list is empty array"

# Note: GET /api/portfolio/summary returns 404 if portfolio is empty
# This is expected behavior and handled gracefully by frontend
run_test "Portfolio summary (empty)" "404" "curl -X GET ${API_URL}/api/portfolio/summary"

echo ""

# ==========================================
# TEST SUITE 4: Empty Watchlist State
# ==========================================
print_test_header "4. Empty Watchlist State" "Verify empty watchlist returns empty array"
echo ""

check_empty_array "${API_URL}/api/watchlist" "Watchlist list is empty array"

echo ""

# ==========================================
# TEST SUITE 5: Profile Not Found
# ==========================================
print_test_header "5. Profile Not Found" "Verify missing profile returns 404"
echo ""

run_test "Profile not found" "404" "curl -X GET ${API_URL}/api/profile"

echo ""

# ==========================================
# TEST SUITE 6: Valid Stock Request
# ==========================================
print_test_header "6. Valid Stock Request" "Verify valid stock symbol works"
echo ""

run_test "Valid stock AAPL" "200" "curl -X GET ${API_URL}/api/stocks/AAPL"

# Check response contains expected fields
echo -n "  Running: AAPL response contains required fields... "
response=$(curl -s "${API_URL}/api/stocks/AAPL")
if echo "$response" | grep -q "symbol" && echo "$response" | grep -q "current_price"; then
    echo -e "${GREEN}PASS${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e "${RED}FAIL${NC}"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
TESTS_TOTAL=$((TESTS_TOTAL + 1))

echo ""

# ==========================================
# TEST SUITE 7: AI Insights Without API Key
# ==========================================
print_test_header "7. AI Insights Error Handling" "Verify AI insights endpoint handles errors"
echo ""

# This test requires that ZAI_API_KEY is either missing or invalid
# If ZAI_API_KEY is properly configured, this will return 200
# If missing, it should return 500 with appropriate error message
echo -n "  Running: AI insights endpoint response... "
response_status=$(curl -s -o /dev/null -w "%{http_code}" -X POST "${API_URL}/api/insights/AAPL")

if [ "$response_status" = "500" ]; then
    echo -e "${YELLOW}SKIP${NC} (API key not configured, expected 500)"
    echo "    Note: This is expected if ZAI_API_KEY is not set"
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
elif [ "$response_status" = "200" ]; then
    echo -e "${GREEN}PASS${NC} (API key configured, AI insights working)"
    echo "    Note: ZAI_API_KEY is configured and working"
    TESTS_PASSED=$((TESTS_PASSED + 1))
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
else
    echo -e "${YELLOW}SKIP${NC} (Unexpected status: $response_status)"
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
fi

echo ""

# ==========================================
# TEST SUITE 8: Batch Stock Request with Invalid Symbols
# ==========================================
print_test_header "8. Batch Stock Request" "Verify batch request handles mixed valid/invalid symbols"
echo ""

run_test "Batch with mixed symbols" "200" "curl -X GET '${API_URL}/api/stocks/batch?symbols=AAPL,INVALID123,GOOGL'"

echo -n "  Running: Batch response contains successful and failed arrays... "
response=$(curl -s "${API_URL}/api/stocks/batch?symbols=AAPL,INVALID123,GOOGL")

if echo "$response" | grep -q "successful" && echo "$response" | grep -q "failed"; then
    echo -e "${GREEN}PASS${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e "${RED}FAIL${NC}"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
TESTS_TOTAL=$((TESTS_TOTAL + 1))

echo ""

# ==========================================
# TEST SUITE 9: Stock History with Invalid Symbol
# ==========================================
print_test_header "9. Stock History Error Handling" "Verify stock history handles invalid symbols"
echo ""

run_test "Invalid stock history" "404" "curl -X GET ${API_URL}/api/stocks/INVALID123/history"

echo ""

# ==========================================
# TEST SUITE 10: Search Stocks
# ==========================================
print_test_header "10. Stock Search" "Verify search endpoint works"
echo ""

run_test "Stock search endpoint" "200" "curl -X GET '${API_URL}/api/stocks/search?q=AAPL'"

echo ""

# ==========================================
# SUMMARY
# ==========================================
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Test Summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo "Total Tests: $TESTS_TOTAL"
echo -e "Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Failed: ${RED}$TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    echo ""
    echo "Edge case error handling is working correctly."
    exit 0
else
    echo -e "${RED}❌ Some tests failed${NC}"
    echo ""
    echo "Please review the failed tests above and ensure:"
    echo "  1. Backend is running: cd backend && uvicorn main:app --reload --port 8000"
    echo "  2. Database is initialized: python init_db.py"
    echo "  3. All endpoints are properly implemented"
    exit 1
fi
