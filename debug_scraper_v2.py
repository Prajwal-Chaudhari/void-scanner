from playwright.sync_api import sync_playwright

def debug_scraper():
    url = "https://apps.shopify.com/ecomsend"
    print(f"Debugging URL: {url}")
    
    with sync_playwright() as p:
        # Launch headless=True because we are in a non-GUI env usually, 
        # but the user might run this. 
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print("Navigating...")
        page.goto(url)
        
        print("Waiting for network idle...")
        try:
            page.wait_for_load_state("networkidle", timeout=10000)
        except:
            print("Timeout waiting for networkidle, continuing...")
            
        print("Taking screenshot...")
        page.screenshot(path="debug_screenshot.png")
        
        print("Dumping HTML...")
        with open("debug_page.html", "w", encoding="utf-8") as f:
            f.write(page.content())
            
        print("Inspecting links...")
        links = page.query_selector_all('a')
        print(f"Found {len(links)} total links.")
        
        count = 0
        for link in links:
            href = link.get_attribute('href')
            if href and "/apps/" in href:
                print(f"  Posible App Link: {href}")
                count += 1
                if count >= 10:
                    break
        
        browser.close()
        print("Debug run complete.")

if __name__ == "__main__":
    debug_scraper()
