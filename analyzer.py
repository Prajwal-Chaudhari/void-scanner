import json
from collections import Counter
import re
from database import VoidDB
import sqlite3

class GapAnalyzer:
    def __init__(self, db_path="void_scanner.db"):
        self.db = VoidDB(db_path)
        self.reviews = []
        self.negative_reviews = []
        self.gap_keywords = {
            "missing_features": ["missing", "wish", "add", "feature", "can't", "cannot", "doesn't have"],
            "performance": ["slow", "lag", "crash", "bug", "error", "broken", "loading"],
            "pricing": ["expensive", "cost", "price", "charge", "refund", "billing"],
            "support": ["support", "service", "reply", "response", "rude", "ignore"],
            "usability": ["difficult", "hard", "confusing", "complex", "complicated"]
        }

    def load_data(self):
        """Loads reviews from the database."""
        # For MVP, we load all reviews to filter them in memory
        # Ideally, we would filter in SQL
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, rating, text, author FROM reviews")
        rows = cursor.fetchall()
        
        self.reviews = []
        for r in rows:
            self.reviews.append({
                'id': r[0],
                'rating': r[1],
                'text': r[2],
                'author': r[3]
            })
            
        conn.close()
        print(f"[Analyzer] Loaded {len(self.reviews)} reviews from DB.")

    def filter_negative_reviews(self, max_rating=3):
        """Filters reviews with rating <= max_rating."""
        self.negative_reviews = [r for r in self.reviews if r.get('rating', 5) <= max_rating]
        print(f"[Analyzer] Identify {len(self.negative_reviews)} negative reviews (<= {max_rating} stars).")

    def analyze_gaps(self):
        """Analyzes negative reviews for common gap keywords."""
        gap_counts = Counter()
        keyword_matches = {category: [] for category in self.gap_keywords}

        for review in self.negative_reviews:
            text = review.get('text', '').lower()
            
            for category, keywords in self.gap_keywords.items():
                for keyword in keywords:
                    if re.search(r'\b' + re.escape(keyword) + r'\b', text):
                        gap_counts[category] += 1
                        # Store snippet for context (first 100 chars)
                        snippet = text[:100] + "..." if len(text) > 100 else text
                        keyword_matches[category].append(f"({review['rating']}*) {snippet}")
                        break # Count category only once per review

        return gap_counts, keyword_matches

    def generate_report(self):
        """Generates a simple text report of the findings."""
        if not self.reviews:
            self.load_data()
        
        self.filter_negative_reviews()
        gap_counts, keyword_matches = self.analyze_gaps()

        print("\n=== VOIDSCANNER GAP REPORT ===")
        print(f"Total Reviews Analyzed: {len(self.reviews)}")
        print(f"Negative Reviews Found: {len(self.negative_reviews)}")
        print("--------------------------------")
        
        for category, count in gap_counts.most_common():
            percentage = (count / len(self.negative_reviews) * 100) if self.negative_reviews else 0
            print(f"\n[{category.upper()}] - {count} mentions ({percentage:.1f}%)")
            
            # Show top 3 examples
            examples = keyword_matches.get(category, [])[:3]
            for ex in examples:
                print(f"  - {ex}")

if __name__ == "__main__":
    # Test with the DB
    analyzer = GapAnalyzer()
    analyzer.generate_report()
