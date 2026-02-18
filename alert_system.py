import sqlite3
from database import VoidDB

class AlertSystem:
    def __init__(self):
        self.db = VoidDB()

    def check_for_gold(self):
        """
        Checks for apps with low sentiment scores (indicating high dissatisfaction).
        """
        print("[AlertSystem] Checking for new opportunities...")
        
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        # Heuristic: Sentiment < 0.4 implies users are angry = Opportunity
        cursor.execute('''
            SELECT a.name, a.url, i.summary, i.sentiment_score 
            FROM app_insights i
            JOIN apps a ON i.app_id = a.id
            WHERE i.sentiment_score <= 0.4
            ORDER BY i.created_at DESC
            LIMIT 5
        ''')
        
        opportunities = cursor.fetchall()
        
        if not opportunities:
            print("[AlertSystem] No new 'Gold' found today.")
        else:
            print("\n" + "="*40)
            print("🚨 GOLD FOUND: HIGH DISSATISFACTION DETECTED 🚨")
            print("="*40)
            for name, url, summary, score in opportunities:
                print(f"\n📱 APP: {name}")
                print(f"🔗 URL: {url}")
                print(f"📉 SENTIMENT: {score}")
                print(f"📝 SUMMARY: {summary}")
                print("-" * 20)

        conn.close()

if __name__ == "__main__":
    alerter = AlertSystem()
    alerter.check_for_gold()
