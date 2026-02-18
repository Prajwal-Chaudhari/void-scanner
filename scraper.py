from playwright.sync_api import sync_playwright
import time
import random

class VoidScraper:
    def __init__(self, headless=True):
        self.headless = headless
        self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

    def get_category_apps(self, category_url, limit=10):
        """
        Fetches the top apps from a Shopify App Store category page using Playwright.
        Returns a list of app URLs.
        """
        print(f"[Scraper] Visiting Category: {category_url}")
        app_links = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless)
                context = browser.new_context(user_agent=self.user_agent)
                page = context.new_page()
                
                page.goto(category_url, timeout=60000)
                # Wait for network idle to ensure dynamic content loads
                try:
                    page.wait_for_load_state("networkidle", timeout=10000)
                except:
                    print("  [Warn] Network idle timeout, proceeding with DOM content...")
                
                # Extract links using the 'app-card' controller we found in debug HTML
                print("  [Scraper] Searching for app cards via data-controller='app-card'...")
                app_cards = page.query_selector_all('[data-controller="app-card"]')
                
                for card in app_cards:
                    # The card contains an anchor tag. Let's find the main link.
                    # Usually the first <a> or the one with specific classes.
                    # In debug HTML, the title is inside an <a>.
                    link = card.query_selector('a')
                    if link:
                        href = link.get_attribute('href')
                        if href:
                            # Clean the URL (remove query params)
                            if "apps.shopify.com" in href:
                                full_url = href.split('?')[0]
                                
                                # Strict filtering
                                if "/categories/" in full_url or "/stories/" in full_url:
                                    continue
                                if "login" in full_url or "signup" in full_url:
                                    continue
                                
                                if full_url not in app_links:
                                    app_links.append(full_url)
                                    if len(app_links) >= limit:
                                        break
                                        
                # Fallback: if app-card fails, try generic search but looking for 'apps.shopify.com' 
                # instead of '/apps/' path which was wrong.
                if not app_links:
                    print("  [Scraper] 'app-card' selector yielded 0 results. Trying generic fallback...")
                    links = page.query_selector_all('a[href*="apps.shopify.com"]')
                    for link in links:
                         href = link.get_attribute('href')
                         if href:
                            full_url = href.split('?')[0]
                            # Heuristic: Apps usually don't have deep paths like /categories/ or /partner/
                            # Apps are usually https://apps.shopify.com/app-slug
                            path = full_url.replace("https://apps.shopify.com", "")
                            if path and path.count('/') == 1 and "/categories/" not in full_url:
                                if full_url not in app_links:
                                    app_links.append(full_url)
                                    if len(app_links) >= limit:
                                        break
                
                browser.close()
                
            print(f"[Scraper] Found {len(app_links)} apps.")
            return app_links
            
        except Exception as e:
            print(f"[Scraper] Error scraping category: {e}")
            return app_links

    def get_reviews(self, app_url):
        """
        Fetches reviews for a specific app using Playwright.
        Returns a list of dicts: {'rating': int, 'text': str, 'date': str, 'author': str}
        """
        reviews = []
        try:
            print(f"[Scraper] Fetching reviews from: {app_url}")
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless)
                context = browser.new_context(user_agent=self.user_agent)
                page = context.new_page()
                
                page.goto(app_url, timeout=60000)
                try:
                    page.wait_for_load_state("networkidle", timeout=10000)
                except:
                    pass
                
                # Extract App Name
                app_name = None
                try:
                    # Usually the first h1 is the app name
                    name_el = page.query_selector('h1')
                    if name_el:
                        app_name = name_el.inner_text().strip()
                except:
                    pass

                # Scroll to bottom to ensure reviews lazy load
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                page.wait_for_timeout(2000)

                # Use the selectors found in validation
                review_cards = page.query_selector_all('[data-merchant-review]')
                
                if not review_cards:
                    print("  [Scraper] No reviews found with [data-merchant-review].")
                
                print(f"  [Scraper] Found {len(review_cards)} review cards.")
                
                for card in review_cards:
                    review = {}
                    
                    # Rating: aria-label="5 out of 5 stars"
                    rating_el = card.query_selector('[aria-label*="out of 5 stars"]')
                    if rating_el:
                        aria = rating_el.get_attribute('aria-label')
                        if aria:
                            try:
                                review['rating'] = int(aria.split(' ')[0])
                            except:
                                review['rating'] = 0
                    
                    # Date: text in .tw-text-body-xs.tw-text-fg-tertiary
                    # The content column is .tw-order-2, and date is inside it.
                    date_el = card.query_selector('.tw-order-2 .tw-text-body-xs.tw-text-fg-tertiary')
                    if date_el:
                        review['date'] = date_el.inner_text().strip()
                        
                    # Content: [data-truncate-review] p
                    content_el = card.query_selector('[data-truncate-review] p')
                    if content_el:
                        review['text'] = content_el.inner_text().strip()
                        
                    # Author: .tw-order-1 span[title]
                    author_el = card.query_selector('.tw-order-1 span[title]')
                    if author_el:
                        review['author'] = author_el.inner_text().strip()
                    
                    if review.get('text'):
                        reviews.append(review)
                
                browser.close()
                
            return reviews, app_name
            
        except Exception as e:
            print(f"[Scraper] Error scraping reviews: {e}")
            return [], None
