import sys
import argparse
from scraper import VoidScraper
from analyzer import GapAnalyzer
from database import VoidDB

def main():
    print("=== VOIDSCANNER: The Ecosystem Leech ===")
    
    # Argument Parsing
    parser = argparse.ArgumentParser(description="VoidScanner Scraper")
    parser.add_argument("--limit", type=int, default=10, help="Number of apps to scrape")
    parser.add_argument("--auto", action="store_true", help="Run in non-interactive mode")
    parser.add_argument("--url", type=str, default="https://apps.shopify.com/categories/marketing-and-conversion", help="Target Category URL")
    args = parser.parse_args()
    
    APP_LIMIT = args.limit
    CATEGORY_URL = args.url 
    
    # Interactive mode fallback if not --auto and no limit specified in CLI
    if not args.auto and "--limit" not in str(sys.argv):
        try:
             # Only ask if not running in a known non-interactive environment
             print(f"Default limit is {APP_LIMIT}.")
             limit_input = input("How many apps to scrape? (Press Enter for default): ")
             if limit_input.strip():
                 APP_LIMIT = int(limit_input)
        except:
             pass

    print(f"Target: {APP_LIMIT} apps")
    
    # Initialize DB
    db = VoidDB()
    
    # 1. Scrape Data
    print("\n[Phase 1] Scraping App Store...")
    scraper = VoidScraper(headless=True)
    
    # Get Apps
    app_links = scraper.get_category_apps(CATEGORY_URL, limit=APP_LIMIT)
    
    # Get Reviews for each App
    for link in app_links:
        print(f"  Processing App: {link}")
        
        # Save App to DB
        app_id = db.upsert_app(link)
        
        # Get Reviews and App Details
        reviews, app_name = scraper.get_reviews(link)
        print(f"    - Found {len(reviews)} reviews for '{app_name}'")
        
        # Save App to DB (Update name if found)
        # We previously upserted just the URL, now we update with name.
        app_id = db.upsert_app(link, name=app_name)
        
        # Save Reviews to DB
        new_count = 0
        for review in reviews:
            rid = db.insert_review(app_id, review)
            if rid:
                new_count += 1
        print(f"    - Saved {new_count} new reviews to DB")

    # 2. Analyze Data
    print("\n[Phase 2] Analyzing Gaps (from Database)...")
    analyzer = GapAnalyzer()
    analyzer.generate_report()
    
    print("\n=== VOIDSCANNER COMPLETE ===")

if __name__ == "__main__":
    main()
