import sqlite3
import hashlib
import json
from datetime import datetime

class VoidDB:
    def __init__(self, db_path="void_scanner.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Apps Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS apps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                name TEXT,
                developer TEXT,
                last_scraped_at TIMESTAMP
            )
        ''')

        # Reviews Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_id INTEGER,
                rating INTEGER,
                date TEXT,
                text TEXT,
                author TEXT,
                hash TEXT UNIQUE,
                scraped_at TIMESTAMP,
                FOREIGN KEY(app_id) REFERENCES apps(id)
            )
        ''')

        # Gaps Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gaps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                review_id INTEGER,
                category TEXT,
                keyword TEXT,
                processed_at TIMESTAMP,
                FOREIGN KEY(review_id) REFERENCES reviews(id)
            )
        ''')

        # AI Insights Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS app_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_id INTEGER,
                summary TEXT,
                feature_requests TEXT,
                sentiment_score REAL,
                created_at TIMESTAMP,
                FOREIGN KEY(app_id) REFERENCES apps(id)
            )
        ''')
        
        conn.commit()
        conn.close()

    def upsert_app(self, url, name=None, developer=None):
        """Inserts or updates an app."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now = datetime.now()
        
        # Check if exists
        cursor.execute("SELECT id FROM apps WHERE url = ?", (url,))
        row = cursor.fetchone()
        
        if row:
            app_id = row[0]
            # Update last_scraped_at AND name/developer if provided
            if name and developer:
                cursor.execute('''
                    UPDATE apps SET last_scraped_at = ?, name = ?, developer = ? WHERE id = ?
                ''', (now, name, developer, app_id))
            elif name:
                 cursor.execute('''
                    UPDATE apps SET last_scraped_at = ?, name = ? WHERE id = ?
                ''', (now, name, app_id))
            else:
                cursor.execute('''
                    UPDATE apps SET last_scraped_at = ? WHERE id = ?
                ''', (now, app_id))
        else:
            cursor.execute('''
                INSERT INTO apps (url, name, developer, last_scraped_at)
                VALUES (?, ?, ?, ?)
            ''', (url, name, developer, now))
            app_id = cursor.lastrowid
            
        conn.commit()
        conn.close()
        return app_id

    def insert_review(self, app_id, review):
        """Inserts a review if it doesn't exist."""
        text = review.get('text', '')
        rating = review.get('rating', 0)
        date = review.get('date', '')
        author = review.get('author', '')
        
        # Create unqiue hash based on content + author + date
        content_str = f"{text}{author}{date}{rating}"
        review_hash = hashlib.md5(content_str.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO reviews (app_id, rating, date, text, author, hash, scraped_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (app_id, rating, date, text, author, review_hash, datetime.now()))
            review_id = cursor.lastrowid
            conn.commit()
        except sqlite3.IntegrityError:
            # Duplicate review
            review_id = None
            
        conn.close()
        return review_id

    def get_unprocessed_reviews(self):
        """Gets reviews that haven't been analyzed for gaps yet."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Simple logic: reviews not in gap table? 
        # Actually, a review might have no gaps. 
        # For MVP, let's just fetch all reviews and we'll handle partial processing later.
        # Or better: Fetch all reviews.
        cursor.execute('''
            SELECT r.id, r.text, r.rating, a.url 
            FROM reviews r
            JOIN apps a ON r.app_id = a.id
        ''')
        rows = cursor.fetchall()
        
        reviews = []
        for r in rows:
            reviews.append({
                'id': r[0],
                'text': r[1],
                'rating': r[2],
                'app_url': r[3]
            })
            
        conn.close()
        return reviews

    def insert_gap(self, review_id, category, keyword):
        """Records a found gap."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now = datetime.now()
        
        cursor.execute('''
            INSERT INTO gaps (review_id, category, keyword, processed_at)
            VALUES (?, ?, ?, ?)
        ''', (review_id, category, keyword, now))
        
        conn.commit()
        conn.close()

    def get_gap_stats(self):
        """Returns gap statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT category, COUNT(*) as count 
            FROM gaps 
            GROUP BY category 
            ORDER BY count DESC
        ''')
        stats = cursor.fetchall()
        conn.close()
        return stats

    def get_all_gaps_with_details(self):
        """Returns all gaps with review and app details."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                g.category, 
                g.keyword, 
                r.rating, 
                r.text, 
                a.name, 
                a.url 
            FROM gaps g
            JOIN reviews r ON g.review_id = r.id
            JOIN apps a ON r.app_id = a.id
            ORDER BY r.date DESC
        ''')
        rows = cursor.fetchall()
        
        # Convert to list of dicts for easier use in Streamlit (or DataFrame)
        results = []
        for r in rows:
            results.append({
                'category': r[0],
                'keyword': r[1],
                'rating': r[2],
                'text': r[3],
                'app_name': r[4] or "Unknown", # Handle None
                'app_url': r[5]
            })
            
        conn.close()
        return results

    def get_app_stats(self):
        """Returns basic stats for apps."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM apps")
        app_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM reviews")
        review_count = cursor.fetchone()[0]
        
        conn.close()
        return app_count, review_count
