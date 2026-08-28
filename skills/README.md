# 📚 Skill Library & Reference Documentation

This directory contains the complete set of operational skills, code patterns, and reference documentation available to the AI coding agent. The skills are organized into four main categories:

---

## 📂 Directory Structure

```text
skills/
├── adk-suite/             # Google Agent Development Kit (ADK) lifecycle & CLI skills
├── google-cloud-ai/       # Vertex AI Memory Bank, RAG Engine, & Antigravity SDK
├── frontend-ui/           # A2UI card schemas & FastAPI streaming chat frontend
└── workflows-and-tools/   # GitHub publishing, project design, & Antigravity guides
```

---

## 🛠️ Category Breakdown

### 🤖 1. ADK Suite (`skills/adk-suite/`)
* [**`google-agents-cli-workflow`**](./adk-suite/google-agents-cli-workflow/SKILL.md): Complete lifecycle entrypoint (scaffold, build, evaluate, deploy, publish, observe).
* [**`google-agents-cli-adk-code`**](./adk-suite/google-agents-cli-adk-code/SKILL.md): API code patterns for tools, callbacks, state management, and multi-agent systems.
* [**`google-agents-cli-scaffold`**](./adk-suite/google-agents-cli-scaffold/SKILL.md): Scaffolding commands (`scaffold create`, `enhance`, `upgrade`).
* [**`google-agents-cli-deploy`**](./adk-suite/google-agents-cli-deploy/SKILL.md): Deployment workflows to Google Agent Runtime, Cloud Run, and GKE.
* [**`google-agents-cli-eval`**](./adk-suite/google-agents-cli-eval/SKILL.md): Evaluation methodology, dataset creation, LLM-as-judge scoring, and prompt optimization.
* [**`google-agents-cli-observability`**](./adk-suite/google-agents-cli-observability/SKILL.md): Cloud Trace, BigQuery analytics, and production telemetry monitoring.
* [**`google-agents-cli-publish`**](./adk-suite/google-agents-cli-publish/SKILL.md): Registering and publishing agents to Gemini Enterprise & Agent Registry.

### ☁️ 2. Google Cloud AI Infrastructure (`skills/google-cloud-ai/`)
* [**`setup-memory-bank`**](./google-cloud-ai/setup-memory-bank/SKILL.md): Long-term memory integration with Vertex AI Memory Bank.
* [**`build-rag`**](./google-cloud-ai/build-rag/SKILL.md): Provisioning serverless Vertex AI RAG Engine corpora & retrieval tools.
* [**`google-antigravity-sdk`**](./google-cloud-ai/google-antigravity-sdk/SKILL.md): Designing and orchestrating autonomous agent networks using Google Antigravity SDK.

### 🎨 3. Frontend & UI (`skills/frontend-ui/`)
* [**`enable-a2ui`**](./frontend-ui/enable-a2ui/SKILL.md): Declarative A2UI card component rendering (Cards, Columns, Rows, Text, Images).
* [**`build-agent-frontend`**](./frontend-ui/build-agent-frontend/SKILL.md): Full-stack FastAPI proxy, web chat interface, and A2A protocol streaming.

### 🧰 4. Workflows & Platform Tools (`skills/workflows-and-tools/`)
* [**`publish-to-github`**](./workflows-and-tools/publish-to-github/SKILL.md): GitHub CLI device authentication, repository creation, and swag form link generation.
* [**`pick-your-agent-project`**](./workflows-and-tools/pick-your-agent-project/SKILL.md): Agent design briefs and tool-coverage validation.
* [**`troubleshoot-lab-setup`**](./workflows-and-tools/troubleshoot-lab-setup/SKILL.md): Environmental diagnostics, GCP auth, IAM permission checks, and deployment troubleshooting.
* [**`antigravity_guide`**](./workflows-and-tools/antigravity_guide/SKILL.md): Sitemap, CLI reference, slash commands, and configuration guide for Antigravity.
* [**`agy-customizations`**](./workflows-and-tools/agy-customizations/SKILL.md): Deep-dive reference for rules, skills, plugins, hooks, and custom MCP servers.
