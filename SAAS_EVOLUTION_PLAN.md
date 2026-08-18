# 💼 Commercial SaaS Platform Architecture & Feature Plan
## Course-Recommendation-RAG-System (Enterprise SaaS Edition)

This plan outlines the evolution of the **Course Recommendation & RAG System** into a scalable, multi-tenant commercial Software-as-a-Service (SaaS) platform with monetization, team workspaces, API tiering, and billing infrastructure.

---

## 🎯 Target Architecture & Feature Matrix

```mermaid
graph TD
    User[Client / Web / Mobile] --> Gateway[Traefik / Nginx API Gateway]
    Gateway --> Auth[JWT + RBAC Authentication]
    Gateway --> Stripe[Stripe Webhooks & Billing]
    Gateway --> RAG[RAG Recommendation Core]
    RAG --> Qdrant[(Qdrant Vector DB)]
    RAG --> Cache[Bounded LRU Cache]
    RAG --> LLM[Groq / Mistral / FastEmbed]
    Stripe --> DB[(PostgreSQL Multi-Tenant DB)]
    Auth --> DB
```

---

## 📅 Multi-Phase Commercial SaaS Feature Roadmap

### 💳 Phase 1: Subscription Monetization & Stripe Billing
* **1.1 Stripe Checkout & Portal Integration**:
  - Webhook handlers (`/billing/webhook`) for `checkout.session.completed`, `customer.subscription.updated`, and `invoice.payment_succeeded`.
  - Tiered subscription plans:
    - 🆓 **Free Tier**: 50 RAG queries/month, public catalog models.
    - ⚡ **Pro Student Tier** ($9.99/mo): Unlimited queries, priority LLM response generation, custom filters.
    - 🏢 **Institution Tier** ($299/mo): Multi-user organization seats, custom dataset ingestion, API keys.
* **1.2 Subscription Usage Metering & Enforcement**:
  - Middleware tracking query consumption per user per billing cycle.
  - Automatic `HTTP 402 Payment Required` when quota limits are reached.

---

### 👤 Phase 2: Advanced User & Multi-Tenant Organization Management
* **2.1 Organization & Team Workspaces**:
  - Models for `Organization`, `TeamMember`, and `WorkspaceRole` (`owner`, `admin`, `member`).
  - Workspace switching headers (`X-Workspace-ID`) allowing institutional accounts to manage departments.
* **2.2 OAuth2 & SSO Authentication**:
  - Google Workspace and GitHub OAuth2 social login providers.
  - SAML 2.0 / Enterprise Single Sign-On for university domain integrations.
* **2.3 User Preferences & Saved Course Bookmarks**:
  - Endpoint `/user/bookmarks` for saving recommended course pathways and course comparison lists.

---

### 🔑 Phase 3: Developer API Keys & Usage Analytics
* **3.1 Developer API Key Provisioning**:
  - API Key creation (`/api-keys/generate`) with secret hash verification (`sk_live_...`).
  - Scoped permissions (`read:courses`, `write:queries`, `admin:ingest`).
* **3.2 Usage Dashboard & Analytics**:
  - Visual metrics API (`/analytics/usage`) returning query volume breakdown, top requested course subjects, and peak usage latency.

---

### 🧠 Phase 4: Custom Dataset Ingestion & Tenant Isolation
* **4.1 Institutional Document & Syllabus Upload**:
  - Multipart upload endpoint (`/tenant/ingest-file`) for custom PDF syllabi and course reviews.
  - Multi-tenant Qdrant vector payload isolation using `tenant_id` namespace filters.
* **4.2 Automated Fine-Tuning & Prompt Customization**:
  - Custom system prompt templates per tenant organization.

---

## 🛠️ Step-by-Step Commit & Testing Blueprint

| Feature | Target File | Test File | Proposed Commit Message |
| :--- | :--- | :--- | :--- |
| **Stripe Billing Models & Config** | `backend/config.py`, `backend/billing.py` | `backend/tests/test_billing.py` | `feat(billing): add Stripe SDK integration and subscription plan models` |
| **Quota Enforcement Middleware** | `backend/middleware.py` | `backend/tests/test_quota.py` | `feat(security): enforce monthly query quotas with 402 Payment Required status` |
| **Multi-Tenant Workspaces** | `backend/auth.py`, `backend/models.py` | `backend/tests/test_tenancy.py` | `feat(tenancy): add multi-tenant organization workspaces and membership roles` |
| **Developer API Key Engine** | `backend/apikeys.py` | `backend/tests/test_apikeys.py` | `feat(auth): add developer API key generation and header authentication` |
| **Custom Syllabus File Ingest** | `backend/ingest.py` | `backend/tests/test_tenant_ingest.py` | `feat(rag): add multi-tenant custom PDF syllabus file ingestion endpoint` |
