# VoidScanner 🕵️‍♂️

**VoidScanner** is a specialized market research tool designed to find "Money Gaps" in the Shopify App Store.
It scrapes app reviews, analyzes user sentiment, and identifies specific feature requests or complaints that signal a profitable Micro-SaaS opportunity.

## Features
- **Smart Scraping**: Crawls Shopify App Store categories (reviews, ratings).
- **Sentiment Analysis**: Uses AI (or keyword analysis) to score apps on "User Frustration".
- **Opportunity Report**: Generates a prioritized list of "high pain point" apps.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/YOUR_USERNAME/void-scanner.git
    cd void-scanner
    ```

2.  **Install Python Dependencies**:
    ```bash
    pip install beautifulsoup4 requests playwright
    python -m playwright install
    ```

## Usage

### 1. Scan a Category
Run the scraper on a specific Shopify App Store category (e.g., "Finding Products"):
```bash
python main.py --url "https://apps.shopify.com/categories/finding-products" --limit 10
```

### 2. Generate Report
Analyze the collected data to find the best opportunities:
```bash
python report_generator.py
```
*Output will be saved to `monetization_report.txt` and printed to console.*

## Database
Data is stored locally in `void_analysis.db` (SQLite).

## License
MIT License.
Built by **VoidScanner Agent**.
