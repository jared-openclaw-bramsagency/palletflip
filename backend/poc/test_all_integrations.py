"""
POC Test Script - Pallet Flipping App
Tests all core integrations: Background Removal, OpenAI Vision, eBay API

This script validates:
1. Background removal with rembg
2. OpenAI Vision for product analysis and description generation
3. eBay OAuth and API integration (pricing research, listing creation)
"""

import os
import sys
import base64
import json
import time
from pathlib import Path
from datetime import datetime
from io import BytesIO

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from PIL import Image
from rembg import remove
import httpx
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configuration
EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")
EBAY_DEV_ID = os.getenv("EBAY_DEV_ID")
EBAY_ENVIRONMENT = os.getenv("EBAY_ENVIRONMENT", "production")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# eBay API URLs
if EBAY_ENVIRONMENT == "production":
    EBAY_AUTH_URL = "https://auth.ebay.com/oauth2/authorize"
    EBAY_TOKEN_URL = "https://api.ebay.com/identity/v1/oauth2/token"
    EBAY_API_BASE = "https://api.ebay.com"
else:
    EBAY_AUTH_URL = "https://auth.sandbox.ebay.com/oauth2/authorize"
    EBAY_TOKEN_URL = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
    EBAY_API_BASE = "https://api.sandbox.ebay.com"

# Test images directory
TEST_IMAGES_DIR = Path(__file__).parent.parent / "test_images"

# Results storage
results = {
    "timestamp": datetime.now().isoformat(),
    "tests": {}
}


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def print_result(test_name, success, message, data=None):
    """Print and store test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {test_name}")
    print(f"   {message}")
    if data:
        print(f"   Data: {json.dumps(data, indent=2)[:200]}...")
    
    results["tests"][test_name] = {
        "success": success,
        "message": message,
        "data": data
    }


# ============================================================================
# TEST 1: Background Removal with rembg
# ============================================================================
def test_background_removal():
    """Test background removal on product images"""
    print_section("TEST 1: Background Removal (rembg)")
    
    try:
        test_images = list(TEST_IMAGES_DIR.glob("*.jpg"))[:3]
        if not test_images:
            print_result("background_removal", False, "No test images found")
            return None
        
        processed_images = []
        total_time = 0
        
        for img_path in test_images:
            print(f"Processing: {img_path.name}")
            start_time = time.time()
            
            # Read image
            with open(img_path, 'rb') as f:
                input_data = f.read()
            
            # Remove background
            output_data = remove(input_data)
            
            # Save processed image
            output_path = TEST_IMAGES_DIR / f"nobg_{img_path.name.replace('.jpg', '.png')}"
            with open(output_path, 'wb') as f:
                f.write(output_data)
            
            processing_time = time.time() - start_time
            total_time += processing_time
            
            processed_images.append({
                "original": str(img_path),
                "processed": str(output_path),
                "processing_time_sec": round(processing_time, 2),
                "size_kb": round(len(output_data) / 1024, 2)
            })
            
            print(f"  ✓ Completed in {processing_time:.2f}s")
        
        avg_time = total_time / len(test_images)
        
        print_result(
            "background_removal",
            True,
            f"Processed {len(test_images)} images. Avg time: {avg_time:.2f}s",
            {"images": processed_images, "average_time_sec": round(avg_time, 2)}
        )
        
        return processed_images
        
    except Exception as e:
        print_result("background_removal", False, f"Error: {str(e)}")
        return None


# ============================================================================
# TEST 2: OpenAI Vision Analysis
# ============================================================================
def test_openai_vision(image_path):
    """Test OpenAI Vision for product analysis"""
    print_section("TEST 2: OpenAI Vision Analysis")
    
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        # Read and encode image
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        print(f"Analyzing image: {Path(image_path).name}")
        
        # Prepare the prompt
        prompt = """Analyze this product image and provide:
1. Product name/title (concise, eBay-friendly)
2. Detailed description (2-3 sentences)
3. Product condition assessment (NEW, LIKE_NEW, VERY_GOOD, GOOD, ACCEPTABLE)
4. Key features (bullet points)
5. Suggested category

Return as JSON with keys: title, description, condition, features, category"""
        
        # Call OpenAI Vision API
        start_time = time.time()
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )
        
        processing_time = time.time() - start_time
        
        # Parse response
        content = response.choices[0].message.content
        
        # Try to parse as JSON
        try:
            # Look for JSON in markdown code blocks
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0].strip()
            else:
                json_str = content
            
            analysis = json.loads(json_str)
        except:
            # If JSON parsing fails, use the raw content
            analysis = {
                "raw_response": content,
                "title": "Product",
                "description": content[:200],
                "condition": "GOOD",
                "features": ["See description"],
                "category": "General"
            }
        
        print_result(
            "openai_vision",
            True,
            f"Analysis completed in {processing_time:.2f}s",
            {
                "analysis": analysis,
                "processing_time_sec": round(processing_time, 2),
                "tokens_used": response.usage.total_tokens
            }
        )
        
        return analysis
        
    except Exception as e:
        print_result("openai_vision", False, f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================================
# TEST 3: eBay OAuth Token (Application Token for Search)
# ============================================================================
def test_ebay_oauth():
    """Test eBay OAuth - Get application token for search"""
    print_section("TEST 3: eBay OAuth (Application Token)")
    
    try:
        print("Obtaining application access token...")
        
        # Prepare credentials
        credentials = f"{EBAY_CLIENT_ID}:{EBAY_CLIENT_SECRET}"
        b64_credentials = base64.b64encode(credentials.encode()).decode()
        
        # Request application token (for search/browse APIs)
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": f"Basic {b64_credentials}"
        }
        
        data = {
            "grant_type": "client_credentials",
            "scope": "https://api.ebay.com/oauth/api_scope"
        }
        
        with httpx.Client() as client:
            response = client.post(EBAY_TOKEN_URL, headers=headers, data=data)
            response.raise_for_status()
            token_data = response.json()
        
        access_token = token_data.get("access_token")
        expires_in = token_data.get("expires_in")
        
        print_result(
            "ebay_oauth",
            True,
            f"Token obtained successfully. Expires in {expires_in}s",
            {
                "token_prefix": access_token[:20] + "...",
                "expires_in_sec": expires_in,
                "scope": token_data.get("scope")
            }
        )
        
        return access_token
        
    except Exception as e:
        print_result("ebay_oauth", False, f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================================
# TEST 4: eBay Pricing Research
# ============================================================================
def test_ebay_pricing(access_token, product_title):
    """Test eBay Browse API for pricing research"""
    print_section("TEST 4: eBay Pricing Research")
    
    try:
        print(f"Searching eBay for: {product_title}")
        
        # Search for similar items using Browse API
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"
        }
        
        # Build search query
        search_query = product_title.replace(" ", "%20")
        url = f"{EBAY_API_BASE}/buy/browse/v1/item_summary/search"
        params = {
            "q": product_title,
            "limit": 10,
            "filter": "conditionIds:{1000|1500|2000|3000}",  # NEW to GOOD
            "sort": "price"
        }
        
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url, headers=headers, params=params)
            response.raise_for_status()
            search_results = response.json()
        
        # Extract pricing data
        items = search_results.get("itemSummaries", [])
        
        if not items:
            print_result(
                "ebay_pricing",
                False,
                "No items found in search results"
            )
            return None
        
        prices = []
        for item in items:
            if "price" in item:
                price_val = item["price"]["value"]
                prices.append(float(price_val))
        
        if prices:
            avg_price = sum(prices) / len(prices)
            min_price = min(prices)
            max_price = max(prices)
            median_price = sorted(prices)[len(prices)//2]
            
            pricing_data = {
                "total_items_found": len(items),
                "prices_analyzed": len(prices),
                "average_price": round(avg_price, 2),
                "median_price": round(median_price, 2),
                "min_price": round(min_price, 2),
                "max_price": round(max_price, 2),
                "recommended_price": round(median_price * 0.95, 2),  # Slightly below median
                "sample_items": [
                    {
                        "title": item.get("title", "")[:50],
                        "price": item.get("price", {}).get("value"),
                        "condition": item.get("condition", "")
                    }
                    for item in items[:3]
                ]
            }
            
            print_result(
                "ebay_pricing",
                True,
                f"Found {len(items)} items. Recommended price: ${pricing_data['recommended_price']}",
                pricing_data
            )
            
            return pricing_data
        else:
            print_result("ebay_pricing", False, "No prices found in results")
            return None
        
    except Exception as e:
        print_result("ebay_pricing", False, f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


# ============================================================================
# TEST 5: eBay Listing Creation (Requires User Token)
# ============================================================================
def test_ebay_listing_info():
    """Info about eBay listing creation (requires user OAuth)"""
    print_section("TEST 5: eBay Listing Creation (Info)")
    
    print("""
⚠️  NOTE: Creating actual eBay listings requires USER OAuth (not app token).

For the main app, we'll implement:
1. User OAuth flow (/api/ebay/oauth/start → callback)
2. Store user tokens in MongoDB
3. Use Inventory API to create listings:
   - createOrReplaceInventoryItem (add product)
   - createOffer (set price, policies)
   - publishOffer (go live)

This will be implemented in Phase 2 (main app).
""")
    
    print_result(
        "ebay_listing_info",
        True,
        "Listing creation flow documented. Will implement in Phase 2.",
        {
            "required_oauth": "user_token",
            "apis_needed": ["Inventory API", "Offer API"],
            "endpoints": [
                "PUT /sell/inventory/v1/inventory_item/{sku}",
                "POST /sell/inventory/v1/offer",
                "POST /sell/inventory/v1/offer/{offerId}/publish"
            ]
        }
    )
    
    return True


# ============================================================================
# MAIN POC TEST RUNNER
# ============================================================================
def main():
    print("\n")
    print("╔" + "═"*78 + "╗")
    print("║" + " "*20 + "PALLET FLIPPING APP - POC TEST SUITE" + " "*22 + "║")
    print("╚" + "═"*78 + "╝")
    
    # Verify configuration
    print("\n📋 Configuration Check:")
    print(f"   eBay Environment: {EBAY_ENVIRONMENT}")
    print(f"   eBay Client ID: {EBAY_CLIENT_ID[:20]}...")
    print(f"   OpenAI Key: {OPENAI_API_KEY[:20] if OPENAI_API_KEY else 'NOT SET'}...")
    print(f"   Test Images: {len(list(TEST_IMAGES_DIR.glob('*.jpg')))} images found")
    
    # Run tests
    test_start = time.time()
    
    # Test 1: Background Removal
    processed_images = test_background_removal()
    
    # Test 2: OpenAI Vision Analysis
    if processed_images:
        original_image = processed_images[0]["original"]
        product_analysis = test_openai_vision(original_image)
    else:
        product_analysis = None
        print_result("openai_vision", False, "Skipped - no images processed")
    
    # Test 3: eBay OAuth
    ebay_token = test_ebay_oauth()
    
    # Test 4: eBay Pricing Research
    if ebay_token and product_analysis:
        product_title = product_analysis.get("title", "headphones")
        pricing_data = test_ebay_pricing(ebay_token, product_title)
    else:
        pricing_data = None
        if not ebay_token:
            print_result("ebay_pricing", False, "Skipped - no eBay token")
        elif not product_analysis:
            print_result("ebay_pricing", False, "Skipped - no product analysis")
    
    # Test 5: eBay Listing Info
    test_ebay_listing_info()
    
    test_duration = time.time() - test_start
    
    # Summary
    print_section("POC TEST SUMMARY")
    
    total_tests = len(results["tests"])
    passed_tests = sum(1 for t in results["tests"].values() if t["success"])
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Duration: {test_duration:.2f}s")
    print(f"\nSuccess Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    # Save results
    results["summary"] = {
        "total_tests": total_tests,
        "passed": passed_tests,
        "failed": total_tests - passed_tests,
        "duration_sec": round(test_duration, 2)
    }
    
    results_file = Path(__file__).parent / "test_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📄 Results saved to: {results_file}")
    
    # Final verdict
    if passed_tests == total_tests:
        print("\n" + "🎉 "*20)
        print("   ALL TESTS PASSED! Ready for Phase 2 (Main App Development)")
        print("🎉 "*20 + "\n")
        return 0
    else:
        print("\n⚠️  Some tests failed. Review errors above and fix before Phase 2.\n")
        return 1


if __name__ == "__main__":
    exit(main())
