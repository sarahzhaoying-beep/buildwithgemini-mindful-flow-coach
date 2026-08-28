# 🧘 MindfulFlow Coach

> **AI Wearable Biometric Telemetry & Mindfulness Time-Management Assistant**

MindfulFlow Coach is an agentic AI assistant designed to help high-performing professionals balance peak productivity with active stress recovery. Inspired by biometric wearables (such as Oura and Whoop), MindfulFlow Coach continuously analyzes wearable telemetry, detects elevated stress indices, dynamically re-plans afternoon work schedules, and delivers tailored micro-break recovery cards and relaxation videos.

![MindfulFlow Coach Demo](./demo.gif)

---

## 🌟 Key Features

* 📊 **Real-Time Wearable Telemetry Monitoring**: Inspects current heart rate (bpm), stress index (0-100 scale), and continuous engagement duration to assess burnout risk.
* 🫁 **Targeted Micro-Break Recommendations**: Delivers instant 5-minute box breathing guides, diaphragmatic resets, and desk stretches optimized for rapid stress relief.
* 🗓️ **Dynamic Workday Schedule Re-Planning**: Automatically re-calculates afternoon focus blocks (e.g. 35-min focus / 15-min break sprints) based on current stress levels and remaining workday hours.
* 🎨 **Stress-Relief Pattern Analysis**: Analyzes historical recovery telemetry to identify which 10-minute routines have been most effective at dropping stress from 75 to 45, and publishes a custom visual recovery card.
* 🌊 **AI Relaxation Video Generation**: Generates 5-second relaxation micro-break videos (e.g. ocean waves at sunrise) using Google's Omni model.
* 📱 **A2UI Rich Card Interface**: Displays structured cards, formatted typography, and embedded media natively within the web chat UI.

---

## 🛠️ Google Cloud & Vertex AI Architecture

MindfulFlow Coach leverages Google Cloud's AI platform capabilities:

| Technology | Role & Integration |
|---|---|
| **Vertex AI Memory Bank** | Manages cross-session long-term memory to retain user preferences, historical stress baselines, and favorite exercises across conversations. |
| **Google Firestore** | NoSQL database hosting the micro-break activity library (`break_activities`) and logging completed user focus sessions (`focus_sessions`). |
| **Google Cloud Storage (GCS)** | Public Cloud Storage bucket hosting generated visual mindfulness cards and relaxation video assets with public HTTPS URLs. |
| **Vertex AI RAG Engine** | Grounded retrieval store supplying verified mindfulness exercises and health-backed recovery protocols. |
| **Vertex AI Image Generation (`gemini-3.1-flash-lite-image`)** | Generates high-quality mindfulness visuals for micro-break cards in the `global` region. |
| **Google Omni Video Model (`gemini-omni-flash-preview`)** | Generates short 5-second video clips for relaxation breaks in the `global` region. |
| **A2UI (Agent-to-User Interface)** | Framework for delivering declarative UI schemas (Cards, Columns, Rows, Text, Images) from the ADK agent to the web frontend. |

---

## 🚀 Getting Started

### Prerequisites

* Python 3.11+
* `uv` package manager (`pip install uv` or `uv tool install google-agents-cli`)
* Google Cloud SDK (`gcloud`) authenticated with Application Default Credentials (`gcloud auth application-default login`)

### Setup & Running Locally

1. **Install Dependencies**:
   ```bash
   uv sync
   ```

2. **Seed Firestore Database**:
   ```bash
   uv run python seed_firestore.py
   ```

3. **Start the Local Web Interface**:
   ```bash
   export AGENT_ENGINE_RESOURCE_NAME="projects/23288151320/locations/us-east1/reasoningEngines/4861970049281294336"
   export AGENT_DIRECTORY="app"
   export PORT=8080
   uv run python main.py
   ```
   Open your browser to `http://localhost:8080`.

---

## ☁️ Deployment

Deploy the agent to Google Cloud Agent Runtime using the Google Agents CLI:

```bash
agents-cli deploy --project qwiklabs-gcp-04-01eb02111f39 --region us-east1
```

---

## 📚 Skill Documentation

The complete library of agent development skills, code patterns, and reference documentation used to build, evaluate, deploy, and customize this project is available in the [`skills/`](./skills/README.md) directory:

* 🤖 [**ADK Suite**](./skills/adk-suite/google-agents-cli-workflow/SKILL.md): ADK CLI workflow, agent coding patterns, scaffold, deployment, evaluation, observability, and publishing.
* ☁️ [**Google Cloud AI**](./skills/google-cloud-ai/setup-memory-bank/SKILL.md): Vertex AI Memory Bank, RAG Engine integration, and Antigravity SDK.
* 🎨 [**Frontend & UI**](./skills/frontend-ui/enable-a2ui/SKILL.md): Declarative A2UI card schemas and full-stack FastAPI streaming interface.
* 🧰 [**Workflows & Tools**](./skills/workflows-and-tools/publish-to-github/SKILL.md): GitHub publishing workflows, project briefs, setup troubleshooting, and Antigravity reference guides.

---

## 📜 License

Apache 2.0 License. Built with Google Agent Development Kit (ADK) & Vertex AI.
