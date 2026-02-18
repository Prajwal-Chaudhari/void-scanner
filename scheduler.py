import schedule
import time
import subprocess
import datetime
import argparse
import sys

def job():
    print(f"\n[Scheduler] Starting Daily Job at {datetime.datetime.now()}")
    
    # 1. Scrape (Limit 100, Auto mode)
    # Note: Ensure python path is correct. Using sys.executable is safer.
    python_exe = sys.executable
    
    print("[Scheduler] Running Scraper...")
    subprocess.run([python_exe, "main.py", "--limit=50", "--auto"])
    
    # 2. Analyze
    print("[Scheduler] Running AI Analyzer...")
    subprocess.run([python_exe, "ai_analyzer.py"])
    
    # 3. Alert
    print("[Scheduler] Checking for Gold...")
    subprocess.run([python_exe, "alert_system.py"])
    
    print("[Scheduler] Job Complete.\n")

def run_scheduler():
    # Schedule for 03:00 AM
    schedule.every().day.at("03:00").do(job)
    
    print("[Scheduler] Daemon started. Next run at 03:00.")
    
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--now", action="store_true", help="Run job immediately then exit")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon (schedule loop)")
    args = parser.parse_args()
    
    if args.now:
        job()
    elif args.daemon:
        run_scheduler()
    else:
        # Default behavior: Ask or just run daemon?
        # Let's default to daemon if no args, but warn.
        print("Usage: python scheduler.py [--now] [--daemon]")
        print("Starting daemon by default...")
        run_scheduler()
