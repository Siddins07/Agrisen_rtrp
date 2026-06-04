#!/usr/bin/env python3
"""
🔍 DEBUG: Market Dataset Analysis
Analyze what commodities are actually in the API dataset
"""

import requests
import json
from collections import defaultdict
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv(Path(".env"))

MARKET_API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
REQUEST_TIMEOUT_SECONDS = 10
DEFAULT_LIMIT = 500

api_key = os.getenv("API_KEY") or os.getenv("DATA_GOV_IN_API_KEY")

if not api_key:
    print("❌ No API_KEY found in environment")
    exit(1)

params = {
    "api-key": api_key,
    "format": "json",
    "limit": DEFAULT_LIMIT,
}

print("\n" + "="*80)
print("🔍 MARKET DATASET ANALYSIS")
print("="*80 + "\n")

print("Fetching market data from data.gov.in...")

try:
    response = requests.get(MARKET_API_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()
    payload = response.json()
    
    records = payload.get("records", [])
    
    if not records:
        print("❌ No records found in API response")
        exit(1)
    
    print(f"✅ Fetched {len(records)} records from API\n")
    
    # Analyze commodities
    commodities = defaultdict(int)
    commodity_examples = defaultdict(set)
    
    for record in records:
        if isinstance(record, dict):
            commodity = record.get("commodity", "").strip().lower()
            if commodity:
                commodities[commodity] += 1
                commodity_examples[commodity].add(record.get("market", "N/A"))
    
    # Sort by frequency
    sorted_commodities = sorted(commodities.items(), key=lambda x: x[1], reverse=True)
    
    print(f"📊 Top 30 Commodities in Dataset:")
    print("-" * 80)
    
    for i, (commodity, count) in enumerate(sorted_commodities[:30], 1):
        examples = list(commodity_examples[commodity])[:2]
        example_str = " | ".join(examples)
        print(f"{i:2}. {commodity:25} | Count: {count:4} | Examples: {example_str}")
    
    # Check specifically for problematic commodities
    print("\n" + "-"*80)
    print("🔍 CHECKING SPECIFIC COMMODITIES:\n")
    
    search_terms = ["chickpea", "gram", "chick", "rice", "paddy", "wheat", "cotton"]
    
    for term in search_terms:
        matching = [c for c in commodities.keys() if term in c]
        if matching:
            print(f"✅ '{term}' found:")
            for match in matching:
                print(f"      - '{match}' ({commodities[match]} records)")
        else:
            print(f"❌ '{term}' NOT found in commodities")
    
    print("\n" + "-"*80)
    print("\n🔴 ISSUE IDENTIFIED:\n")
    print("""
The market service maps:
  "chickpea" → "gram"
  "gram" → "gram"

But the API dataset may not contain these exact commodity names.
The dataset likely contains different spellings or formats.

SOLUTION:
1. Add debug logging to see what commodities are being returned
2. Update the mapping to match actual dataset commodities
3. Or request API team to normalize commodity names
""")
    
except requests.exceptions.RequestException as e:
    print(f"❌ API Error: {e}")

print("\n" + "="*80 + "\n")
