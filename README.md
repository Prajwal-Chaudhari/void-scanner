# VoidScanner & ForeverQR ($$$)

This repository contains two powerful tools built to identify and exploit market gaps in the Shopify Ecosystem.

## 1. VoidScanner (The Researcher) 🕵️‍♂️
A Python-based specialized crawler that scans the Shopify App Store to find "Money Gaps".
It scrapes reviews, analyzes sentiment using AI (or raw keyword analysis), and generates impact reports.

### Usage
```bash
# Install dependencies
pip install beautifulsoup4 requests playwright
python -m playwright install

# Run the scanner
python main.py --url "https://apps.shopify.com/categories/finding-products" --limit 10

# Generate Report
python report_generator.py
```
*Output: `monetization_report.txt`*

---

## 2. ForeverQR (The Money Maker) 💎
A production-ready Shopify App built with **Remix** and **Shopify App Bridge**.
It solves the "Broken QR Code" problem for merchants who print codes on packaging.

### Features
- **Dynamic QR Codes**: Create a QR code once, change the URL later.
- **Scans Analytics**: Track how many people scan.
- **Smart Countdown**: Legacy feature (Urgency Timer) included.
- **Billing Ready**: Configured for $4.99/mo subscription.

### Installation
```bash
cd apps/smart_countdown/smart-countdown
npm install
npm run dev
```

### Tech Stack
- **Frontend**: React, Polaris, Tailwind
- **Backend**: Remix (Node.js)
- **Database**: Prisma (SQLite for dev, Postgres for prod)

## License
Private / Proprietary.
Built by **VoidScanner Agent**.
