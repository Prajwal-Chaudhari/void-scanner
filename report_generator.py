import sqlite3
import json
from database import VoidDB

def generate_monetization_report():
    report_lines = []
    report_lines.append("💰 VOIDSCANNER MONETIZATION REPORT 💰")
    report_lines.append("========================================")
    
    db = VoidDB()
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    # Get insights sorted by lowest sentiment score (happiest users = 1.0, angry users = 0.0)
    report_lines = []
    report_lines.append("💰 VOIDSCANNER RAW DATA REPORT 💰")
    report_lines.append("========================================")
    
    db = VoidDB()
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    # Get recent negative reviews
    cursor.execute("""
        SELECT a.name, a.url, r.rating, r.text, r.date
        FROM reviews r
        JOIN apps a ON r.app_id = a.id
        WHERE r.rating < 3
        ORDER BY r.date DESC
        LIMIT 20
    """)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        report_lines.append("No negative reviews found.")
    else:
        current_app = ""
        for name, url, rating, text, date in rows:
            if name != current_app:
                report_lines.append(f"\n📱 APP: {name} ({url})")
                current_app = name
            report_lines.append(f"   ★ {rating}/5 [{date}]: \"{text[:200]}...\"")

    report_lines.append("\n----------------------------------------")
    report_lines.append("RECOMMENDATION: Read the complaints above. What is broken?")
    
    full_report = "\n".join(report_lines)
    print(full_report)
    
    with open("monetization_report.txt", "w", encoding="utf-8") as f:
        f.write(full_report)
    
    full_report = "\n".join(report_lines)
    print(full_report)
    
    with open("monetization_report.txt", "w", encoding="utf-8") as f:
        f.write(full_report)

if __name__ == "__main__":
    generate_monetization_report()
