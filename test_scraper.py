from scraper import VoidScraper
import json

def test_scraper():
    print("=== MANUAL QA: Testing Scraper Component ===")
    
    # Initialize Scraper
    # Set headless=False to SEE the browser working if you want, 
    # but for automated reliability script we keep it True or False based on pref.
    # Let's use True for speed, but print explicit progress.
    scraper = VoidScraper(headless=True)
    
    # Test 1: Category Scraping
    print("\n[TEST 1] Fetching Apps from 'Marketing & Conversion' category...")
    # UPDATED: 'marketing-seo' was 404. using 'marketing-and-conversion'
    app_urls = scraper.get_category_apps("https://apps.shopify.com/categories/marketing-and-conversion", limit=5)
    
    if app_urls:
        print(f"✅ PASS: Found {len(app_urls)} apps.")
        print(f"  Sample: {app_urls[0]}")
    else:
        print("❌ FAIL: No apps found.")
        return

    # Test 2: Review Scraping
    target_app = app_urls[0]
    print(f"\n[TEST 2] Fetching Reviews for {target_app}...")
    reviews = scraper.get_reviews(target_app)
    
    if reviews:
        print(f"✅ PASS: Found {len(reviews)} reviews.")
        print(f"  Sample Review ({reviews[0]['rating']} stars): {reviews[0]['text'][:50]}...")
        
        # Save sample to file for user inspection
        with open("qa_scraper_output.json", "w", encoding="utf-8") as f:
            json.dump({
                "app": target_app,
                "review_count": len(reviews),
                "reviews": reviews
            }, f, indent=2)
        print("\n[INFO] Saved detailed output to 'qa_scraper_output.json'")
        
    else:
        print("⚠️ WARN: No reviews found (App might be new or selector failed).")
        # Try a known popular app if the random one failed, primarily for verification
        # But for now, let's just report the result.

if __name__ == "__main__":
    test_scraper()
