# 🔧 CRITICAL FIX #1: HTTP ERROR STATUS CODES
# Apply these fixes to backend/routes/market.py

## BEFORE (Returns 200 for all responses):
```python
@router.post("/market-price")
def post_market_price(payload: dict[str, Any] = Body(...)):
    state = str(payload.get("state", "")).strip()
    district = str(payload.get("district", "")).strip()
    commodity = str(payload.get("commodity", "")).strip()
    return fetch_market_price(commodity, state, district=district, commodity=commodity)
    # ❌ PROBLEM: fetch_market_price returns {"markets": [], "error": "..."} with HTTP 200
```

## AFTER (Proper HTTP status codes):
```python
from fastapi import APIRouter, Body, HTTPException

@router.post("/market-price")
def post_market_price(payload: dict[str, Any] = Body(...)):
    state = str(payload.get("state", "")).strip()
    district = str(payload.get("district", "")).strip()
    commodity = str(payload.get("commodity", "")).strip()
    
    # ✅ Validate required fields
    if not commodity:
        raise HTTPException(
            status_code=422,
            detail="commodity is required"
        )
    if not state:
        raise HTTPException(
            status_code=422,
            detail="state is required"
        )
    
    result = fetch_market_price(commodity, state, district=district, commodity=commodity)
    
    # ✅ Check if fetch failed
    if "error" in result and not result.get("markets"):
        raise HTTPException(
            status_code=404,
            detail=result.get("error", "No market data found")
        )
    
    return result
```

---

# 🔧 CRITICAL FIX #2: Update backend/services/market_service.py

## Add better error checking:
```python
def fetch_market_price(...) -> dict[str, Any]:
    # ... existing code ...
    
    if not crop_value or not state_value:
        # ✅ Return special marker for validation error
        return {
            "markets": [],
            "error": "crop and state are required",
            "_validation_error": True  # Mark for HTTP layer
        }
```

---

# 🔧 FRONTEND FIX: Update src/services/apiService.js

## BEFORE:
```javascript
export const getMarketPrices = async ({ state, district, commodity }) => {
  try {
    const response = await api.post('/market-price', {
      state, district, commodity,
    });
    return response.data;  // ❌ Always returns data even on error
  } catch (error) {
    return { success: false, error: 'No market data available' };
  }
};
```

## AFTER:
```javascript
export const getMarketPrices = async ({ state, district, commodity }) => {
  try {
    console.log("API CALL → /market-price", { state, district, commodity });
    const response = await api.post('/market-price', {
      state, district, commodity,
    });
    
    // ✅ Check HTTP status
    if (response.status !== 200 && response.status !== 201) {
      console.error('Market API error:', response.status);
      throw new Error(`HTTP ${response.status}: ${response.data?.detail}`);
    }
    
    console.log("MARKET API RAW RESPONSE:", response);
    console.log("MARKET API DATA:", response.data);
    return response.data;
  } catch (error) {
    console.error('API Error (Market):', error.response?.status, error.message);
    return {
      success: false,
      error: error.response?.data?.detail || 'No market data available for selected region',
      markets: [],
    };
  }
};
```

---

# 🔧 OPTIONAL: Update frontend App.jsx error handling

```javascript
const fetchMarketData = async () => {
  if (step !== "dashboard" || !state || !district || !selectedCommodity) {
    return;
  }

  try {
    setLoading(true);
    setError("");

    console.log("STATE:", state);
    console.log("DISTRICT:", district);
    console.log("CROP:", selectedCommodity);

    const result = await getMarketPrices({
      state,
      district,
      commodity: selectedCommodity,
    });

    // ✅ Better error checking
    if (result?.error) {
      setError(result.error);
      setMarketData(null);
      setMarketMarkets([]);
      return;
    }

    const markets = result?.markets || [];
    if (!markets.length) {
      setError("No market data available for this crop and region");
      setMarketData(null);
      setMarketMarkets([]);
      return;
    }

    const bestMarket = markets[0];
    setMarketData(bestMarket);
    setMarketMarkets(markets);
    setMarketMatchType(result.match_type || "top_markets");
    setError("");
  } catch (err) {
    console.error("Market data error:", err);
    setError(err.message || "No market data available for selected region");
    setMarketData(null);
    setMarketMarkets([]);
  } finally {
    setLoading(false);
  }
};
```

---

## Summary of Changes

✅ **Backend Changes:**
- Add validation in route handlers
- Raise HTTPException with proper status codes
- Mark validation errors vs. data unavailable

✅ **Frontend Changes:**
- Check response.status in addition to parsing body
- Handle HTTP error responses appropriately
- Better error messages to user

✅ **Result:**
- RESTful API compliance
- Better error detection in frontend
- Easier debugging with proper HTTP codes
