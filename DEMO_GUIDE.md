# 🧘 MindfulFlow Coach — Audience Demo Script

This script provides 5 story-driven scenarios to demonstrate the core features of the MindfulFlow Coach application: real-time wearable telemetry, A2UI rich cards, dynamic schedule re-planning, live weather integration, and Firestore session logging with AI visual card generation.

---

## 1. 📊 Real-Time Biometric Stress Check & Deep Insights

* **Audience Story Context**: Alex has been heads-down coding for 4 hours straight to meet an afternoon pull request deadline. His smartwatch shows an elevated heart rate, but he doesn't realize how fatigued he actually is.
* **Prompt to Type**:
  > `Check my wearable biometric telemetry and analyze my stress trends for the past week.`
* **What This Demonstrates**:
  * Triggers real-time wearable telemetry retrieval (`fetch_wearable_telemetry`).
  * Runs code-calculated biometric trend analysis (`analyze_biometric_trends`).
  * Displays baseline stress levels, peak energy windows, and focus-to-rest ratio recommendations.

---

## 2. 🫁 Immediate Micro-Break Relief (A2UI Rich Card)

* **Audience Story Context**: Feeling a surge of anxiety before presenting in an all-hands meeting in 10 minutes, Alex needs a rapid, proven breathing reset right at his desk.
* **Prompt to Type**:
  > `Suggest a 5-minute breathing exercise for high stress that I can do at my desk right now.`
* **What This Demonstrates**:
  * Queries Firestore for targeted recovery activities (`list_break_activities` & `get_break_activity_details`).
  * Renders a native, interactive **A2UI Card** containing step-by-step box breathing instructions (`h1` title, `body` description, and structured steps).

---

## 3. 🗓️ Smart Afternoon Schedule Re-Planning

* **Audience Story Context**: It's 1:30 PM. Alex's stress index is sitting high at 75/100, and he still has 3.5 hours remaining in his workday. He needs a realistic plan to finish strong without burning out.
* **Prompt to Type**:
  > `My current stress is 75, and I have 3.5 hours left in my workday ending at 17:00. Can you re-plan my afternoon schedule with optimal focus blocks and recovery breaks?`
* **What This Demonstrates**:
  * Executes dynamic schedule calculation logic (`get_schedule_recommendation`).
  * Formats a structured afternoon timeline balancing 45-minute focus sprints with micro-recharge intervals tailored to current stress.

---

## 4. 🎨 Stress-Relief Pattern Analysis & Visual Recovery Card

* **Audience Story Context**: Alex wants to review his historical recovery sessions to discover which specific 10-minute exercises have been most effective at dropping his high stress index (75/100) down to a calm state (45/100), and create a visual card of the winning pattern.
* **Prompt to Type**:
  > `Based on my logged session history, which exercises have been most effective for dropping my stress from 75 to 45 in under 10 minutes? Summarize the pattern and generate a visual recovery card for me.`
* **What This Demonstrates**:
  * Analyzes historical session telemetry and stress drops recorded in Google Firestore (`record_completed_focus_session`).
  * Identifies peak efficiency patterns across different 10-minute recovery routines.
  * Generates a custom visual recovery card using image generation (`generate_mindfulness_visual` / `generate_and_publish_break_card`), uploading to Cloud Storage and rendering a public HTTPS URL.


