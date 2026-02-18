import os
import json
import sqlite3
from database import VoidDB

class AIAnalyzer:
    def __init__(self, use_mock=True):
        self.db = VoidDB()
        self.use_mock = use_mock
        self.api_key = os.getenv("OPENAI_API_KEY")

        if not self.use_mock and not self.api_key:
            print("[AI] No API Key found. Switching to MOCK mode.")
            self.use_mock = True

    def analyze_app(self, app_id, app_name):
        """
        Analyzes negative reviews for an app to find feature requests.
        """
        reviews = self._get_negative_reviews(app_id)
        if not reviews:
            print(f"[AI] No negative reviews to analyze for {app_name}.")
            return

        print(f"[AI] Analyzing {len(reviews)} reviews for {app_name}...")

        if self.use_mock:
            insight = self._mock_analyze(reviews)
        else:
            insight = self._openai_analyze(reviews)

        self._save_insight(app_id, insight)
        print(f"[AI] Saved insights for {app_name}.")

    def _get_negative_reviews(self, app_id):
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT text FROM reviews WHERE app_id = ? AND rating <= 3 LIMIT 20", (app_id,))
        rows = cursor.fetchall()
        conn.close()
        return [r[0] for r in rows]

    def _mock_analyze(self, reviews):
        """Simulates an AI response."""
        return {
            "summary": "Users are frustrated with the high pricing and lack of customer support. Many mentioned the app crashes during export.",
            "feature_requests": ["CSV Export", "Dark Mode", "Lower Pricing Tier"],
            "sentiment_score": 0.2
        }

    def _openai_analyze(self, reviews):
        """
        Uses OpenAI to analyze reviews and extract feature requests.
        """
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            
            prompt = f"""
            You are a Product Manager Analysis Bot. 
            Here are negative reviews for an app:
            {json.dumps(reviews)}

            Identify the top 3 specific missing features or complaints.
            Return a JSON object with this exact format:
            {{
                "summary": "One sentence summary of the main pain point.",
                "feature_requests": ["Feature 1", "Feature 2", "Feature 3"],
                "sentiment_score": 0.1
            }}
            """
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
            
        except Exception as e:
            print(f"[AI] Error showing using OpenAI: {e}")
            return self._mock_analyze(reviews) # Fallback

    def _save_insight(self, app_id, insight):
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO app_insights (app_id, summary, feature_requests, sentiment_score, created_at)
            VALUES (?, ?, ?, ?, datetime('now'))
        ''', (app_id, insight['summary'], json.dumps(insight['feature_requests']), insight['sentiment_score']))
        conn.commit()
        conn.close()

    def analyze_all(self):
        """Analyzes all apps that haven't been processed yet."""
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        # Get all apps
        cursor.execute("SELECT id, name FROM apps")
        all_apps = cursor.fetchall()
        
        # Get apps specifically with insights
        cursor.execute("SELECT DISTINCT app_id FROM app_insights")
        processed_ids = {row[0] for row in cursor.fetchall()}
        
        conn.close()
        
        count = 0
        for app_id, app_name in all_apps:
            if app_id not in processed_ids:
                self.analyze_app(app_id, app_name)
                count += 1
        
        print(f"[AI] Batch analysis complete. {count} new apps analyzed.")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true", help="Force mock mode")
    args = parser.parse_args()
    
    # If --mock is passed, use mock. Otherwise, try to use real AI (will fallback if no key).
    analyzer = AIAnalyzer(use_mock=args.mock)
    analyzer.analyze_all()
