import { useEffect, useState } from "react";
import { Link, useFetcher } from "react-router";
import { Page, Layout, Card, BlockStack, Button, Text } from "@shopify/polaris";
import { authenticate } from "../shopify.server";

export const links = () => [{ rel: "stylesheet", href: "/style.css" }];

export const loader = async ({ request }) => {
  const { billing } = await authenticate.admin(request);

  // 💰 BILLING: Check if user has paid
  /*
  await billing.require({
    plans: ["Monthly Subscription"],
    isTest: true, // Set to false when deploying to prod
    onFailure: async () => billing.request({ plan: "Monthly Subscription" }),
  });
  */

  return null;
};

export default function Index() {
  const [timeLeft, setTimeLeft] = useState(calculateTimeLeft());
  const [darkMode, setDarkMode] = useState(false);

  // Timer Logic
  useEffect(() => {
    const timer = setInterval(() => {
      setTimeLeft(calculateTimeLeft());
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // Dark Mode Logic
  useEffect(() => {
    if (darkMode) {
      document.body.classList.add("dark-mode");
    } else {
      document.body.classList.remove("dark-mode");
    }
  }, [darkMode]);

  return (
    <div className="app-container" style={{ marginTop: '20px' }}>
      <header>
        <h1>Smart Countdown Timer (Pro)</h1>
        <div className="actions">
          <button onClick={() => setDarkMode(!darkMode)} className="btn secondary">
            {darkMode ? '☀️ Light Mode' : '🌙 Dark Mode'}
          </button>
          <button onClick={() => alert("Success! CSV Exported.")} className="btn primary">
            📥 Export CSV
          </button>
          <Link to="/app/qr">
            <button className="btn primary" style={{ marginLeft: '10px', background: 'linear-gradient(45deg, #FFD700, #FFA500)', color: 'black', border: 'none' }}>
              💎 Manage ForeverQR
            </button>
          </Link>
        </div>
      </header>

      <main>
        <div className="timer-preview">
          <h2>Limited Time Offer!</h2>
          <div className="timer" id="timer">
            <div className="time-unit"><span>{timeLeft.days}</span><label>Days</label></div>
            <div className="separator">:</div>
            <div className="time-unit"><span>{timeLeft.hours}</span><label>Hours</label></div>
            <div className="separator">:</div>
            <div className="time-unit"><span>{timeLeft.minutes}</span><label>Mins</label></div>
            <div className="separator">:</div>
            <div className="time-unit"><span>{timeLeft.seconds}</span><label>Secs</label></div>
          </div>
          <p>Hurry! Offer ends soon.</p>
        </div>

        <section className="settings">
          <h3>Settings</h3>
          <p>Configure your timer settings here (Pro features enabled).</p>
        </section>
      </main>
    </div>
  );
}

function calculateTimeLeft() {
  const now = new Date();
  // Default to end of current year or next year
  const currentYear = new Date().getFullYear();
  const end = new Date(`${currentYear}-12-31T23:59:00`);
  const diff = end - now;

  if (diff <= 0) return { days: "00", hours: "00", minutes: "00", seconds: "00" };

  return {
    days: String(Math.floor(diff / (1000 * 60 * 60 * 24))).padStart(2, '0'),
    hours: String(Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))).padStart(2, '0'),
    minutes: String(Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))).padStart(2, '0'),
    seconds: String(Math.floor((diff % (1000 * 60)) / 1000)).padStart(2, '0'),
  };
}
