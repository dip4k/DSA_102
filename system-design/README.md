# 🏛️ System Design Interview Practice Hub

> **Framework:** Built on the **Hello Interview — System Design in a Hurry** methodology, tailored for **Senior & Staff Software Engineering** interviews at FAANG and Tier-1 companies.

This directory turns system design theory into a **repeatable 45-minute interview execution playbook**. Every problem solution follows the exact 5-phase delivery framework, includes **Thinking Out Loud** blocks to model how a senior engineer reasons through ambiguity, and uses clear tables, flow diagrams, and fluent explanations.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}}}%%
flowchart LR
    A["📘 Foundations<br/>(01 Framework, 02 Core)"] --> B["🧩 Core Patterns<br/>(03 Patterns, Estimation)"]
    B --> C["🗄️ Database Playbook<br/>(05 Defense, 08 Internals)"]
    C --> D["🏗️ Greenfield Problems<br/>(Phase 1 -> 2 -> 3)"]
    D --> E["🔧 Brownfield Track<br/>(04, 06 & Live Evolution)"]
    C -.->|"Staff Topics"| F["⚙️ Advanced Systems<br/>(07 Consensus & Scale)"]
    F -.-> D

    style A fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
    style B fill:#fff3e0,stroke:#c2410c,color:#7c2d12
    style C fill:#e8f5e9,stroke:#15803d,color:#14532d
    style D fill:#f3e5f5,stroke:#7e22ce,color:#581c87
    style E fill:#eef4ff,stroke:#1d4ed8,color:#1e3a8a
    style F fill:#fff3e0,stroke:#c2410c,color:#7c2d12
```

---

## 🗺️ Core Playbook Guides (Read These First)

| Guide | Purpose | When to Use |
| :--- | :--- | :--- |
| [01_Delivery_Framework.md](./01_Delivery_Framework.md) | The 5-step, 45-minute interview execution timeline | **Start here.** Follow this exact structure in every practice session. |
| [02_Core_Concepts_and_Technologies.md](./02_Core_Concepts_and_Technologies.md) | Foundational principles (CAP, sharding, caching) and tech choices | Reference when justifying *why* you pick PostgreSQL, Redis, Kafka, or S3. |
| [03_Architectural_Patterns.md](./03_Architectural_Patterns.md) | The 8 recurring patterns (Scaling Reads/Writes, Contention, Blobs, Geo, Real-time) | Use to map any new prompt to proven building blocks in under 2 minutes. |
| [04_Brownfield_Enhancement_Framework.md](./04_Brownfield_Enhancement_Framework.md) | The 5-phase framework for scaling or enhancing **existing** live systems | Use when given a legacy system and asked to evolve it with zero downtime. |
| [05_Database_Selection_and_Defense_Playbook.md](./05_Database_Selection_and_Defense_Playbook.md) | "Which database and why?" decision tree + architecture defense scripts | Use to justify SQL/NoSQL/Redis/ES choices and handle interviewer pushback. |
| [06_Brownfield_Tactics_and_Migration_Recipes.md](./06_Brownfield_Tactics_and_Migration_Recipes.md) | Deep tactics for Brownfield diagnosis, CDC/Outbox, 4-step DB cutover, Expand & Contract | Use as a step-by-step reference for zero-downtime migrations. |
| [07_Advanced_Topics_and_Techniques.md](./07_Advanced_Topics_and_Techniques.md) | Staff-level distributed systems: Consensus, Fencing Tokens, Saga/2PC, Snowflakes, Probabilistic DS, Multi-Region | Use for deep dives in Hard/Staff interviews. |
| [08_Specialized_Databases_and_BigData_Internals.md](./08_Specialized_Databases_and_BigData_Internals.md) | Deep internals on Proximity Search, Vector DBs, Time-Series DBs, Graph DBs, Big Data Structures & CDC | Use when an interview requires specialized storage or data-intensive pipelines. |
| [problems/_TEMPLATE.md](./problems/_TEMPLATE.md) | Blank 45-minute Greenfield practice worksheet | Copy this template when practicing a Greenfield problem from scratch. |
| [problems/_BROWNFIELD_TEMPLATE.md](./problems/_BROWNFIELD_TEMPLATE.md) | Blank 45-minute Brownfield practice worksheet | Copy this template when practicing an existing-system enhancement. |

### 📚 Existing Supplementary References
- [FAANG_HLD_Syllabus.md](./FAANG_HLD_Syllabus.md) — Multi-week distributed systems syllabus (MIT 6.033 / 6.824 alignment).
- [HLD_Supplementary_Databases.md](./HLD_Supplementary_Databases.md) — Deep dive into SQL vs. NoSQL internals, B-Trees, and LSM Trees.
- [HLD_Supplementary_Estimation.md](./HLD_Supplementary_Estimation.md) — Back-of-the-envelope math, QPS, storage, and bandwidth heuristics.

---

## 📂 Category-Wise Problem Distribution & Phased Roadmap

Problems are organized into **5 core interview categories** and built in **3 progressive difficulty phases**. Start with **Phase 1 (Easy)** to build fluency with the 45-minute framework before tackling high-contention and distributed-state problems.

### Phase 1: Easy (Foundations & Single-Pattern Systems) — ✅ Complete
| Category | Problem | Primary Patterns | Link |
| :--- | :--- | :--- | :--- |
| **Core Infrastructure** | Design a URL Shortener (Bitly) | Scaling Reads, ID Generation, Caching | [01_Design_URL_Shortener_Bitly.md](./problems/01_core_infrastructure/01_Design_URL_Shortener_Bitly.md) |
| **Core Infrastructure** | Design a Rate Limiter | Distributed Counters, Sliding Window, Atomic Redis | [02_Design_Rate_Limiter.md](./problems/01_core_infrastructure/02_Design_Rate_Limiter.md) |
| **Social & Feeds** | Design a Real-Time Gaming Leaderboard | Sorted Sets (`ZSET`), High-Throughput Writes, Caching | [01_Design_Gaming_Leaderboard.md](./problems/02_social_and_feeds/01_Design_Gaming_Leaderboard.md) |
| **Media & Storage** | Design Pastebin | Handling Large Blobs, TTL Expiration, Read Scaling | [01_Design_Pastebin.md](./problems/03_media_and_storage/01_Design_Pastebin.md) |

### Phase 2: Medium (Multi-Pattern & Async Systems) — ✅ Complete
| Category | Problem | Primary Patterns | Status / Link |
| :--- | :--- | :--- | :--- |
| **Social & Feeds** | Design Twitter / X News Feed | Fan-out on Write vs. Read, Hot Keys, Caching | [02_Design_Twitter_X_News_Feed.md](./problems/02_social_and_feeds/02_Design_Twitter_X_News_Feed.md) |
| **Social & Feeds** | Design a Notification System | Async Queues, Prioritization, Multi-Channel Delivery | [03_Design_Notification_System.md](./problems/02_social_and_feeds/03_Design_Notification_System.md) |
| **Core Infrastructure** | Design a Web Crawler | Politeness, URL Frontier, Distributed Deduplication | [03_Design_Web_Crawler.md](./problems/01_core_infrastructure/03_Design_Web_Crawler.md) |
| **Core Infrastructure** | Design Typeahead / Search Autocomplete | Precomputed Top-K Trie, Prefix Sharding, Trending Merge | [05_Design_Typeahead_Autocomplete.md](./problems/01_core_infrastructure/05_Design_Typeahead_Autocomplete.md) |
| **Real-Time & Geo** | Design Yelp / Nearby Places | Proximity Search (Geohash / PostGIS), Read Scaling | [01_Design_Yelp_Nearby_Places.md](./problems/05_realtime_and_geo/01_Design_Yelp_Nearby_Places.md) |
| **Booking & Commerce** | Design an Online Auction / Bidding | Contention, Real-Time Updates (SSE), Ordering | [02_Design_Online_Auction.md](./problems/04_booking_and_commerce/02_Design_Online_Auction.md) |

### Phase 3: Hard (Extreme Scale, Contention & Complex State) — ✅ Complete
| Category | Problem | Primary Patterns | Link / Status |
| :--- | :--- | :--- | :--- |
| **Booking & Commerce** | Design Ticketmaster | Dealing with Contention, Distributed Locks, Virtual Queue | [01_Design_Ticketmaster.md](./problems/04_booking_and_commerce/01_Design_Ticketmaster.md) |
| **Booking & Commerce** | Design a Distributed Payment System & Ledger | Double-Entry Ledger, Idempotency Keys, Outbox, T+1 Recon | [03_Design_Payment_System_Ledger.md](./problems/04_booking_and_commerce/03_Design_Payment_System_Ledger.md) |
| **Core Infrastructure** | Design a Distributed Task Scheduler | Time-Bucketed Partitions, Leases, Fencing Tokens, Timing Wheel | [04_Design_Distributed_Task_Scheduler.md](./problems/01_core_infrastructure/04_Design_Distributed_Task_Scheduler.md) |
| **Core Infrastructure** | Design an AI / LLM RAG & Semantic Search Platform | Hybrid Search (BM25 + HNSW), RRF, Semantic Cache, SSE | [06_Design_AI_RAG_Platform.md](./problems/01_core_infrastructure/06_Design_AI_RAG_Platform.md) |
| **Media & Storage** | Design YouTube / Netflix | Handling Large Blobs, Pre-signed URLs, Async Transcoding, CDN | [02_Design_YouTube_Netflix.md](./problems/03_media_and_storage/02_Design_YouTube_Netflix.md) |
| **Media & Storage** | Design Dropbox / Google Drive | Chunking, Deduplication, Metadata Sync | [03_Design_Dropbox_Google_Drive.md](./problems/03_media_and_storage/03_Design_Dropbox_Google_Drive.md) |
| **Real-Time & Geo** | Design WhatsApp / Chat | WebSockets, Message Ordering, Offline Delivery | [02_Design_WhatsApp_Chat.md](./problems/05_realtime_and_geo/02_Design_WhatsApp_Chat.md) |
| **Real-Time & Geo** | Design Uber | Geo-tracking, Driver-Rider Matching, High-Frequency Writes | [03_Design_Uber.md](./problems/05_realtime_and_geo/03_Design_Uber.md) |

---

## 🔧 Track 2: Brownfield (Existing System Enhancement) Scenarios — ✅ Complete

| # | Scenario | Primary Patterns | Difficulty | Status / Link |
| :--- | :--- | :--- | :--- | :--- |
| 01 | Scale a Melting E-Commerce Monolith | CDN, Cache-Aside, Read Replicas, Connection Pooling | Medium | [01_Scale_Melting_Monolith_Ecommerce.md](./problems/06_brownfield_enhancements/01_Scale_Melting_Monolith_Ecommerce.md) |
| 02 | Extract Search from a Legacy SaaS App | Strangler Fig, CDC (Debezium), Elasticsearch, Canary | Medium | [02_Extract_Search_From_Legacy_SaaS.md](./problems/06_brownfield_enhancements/02_Extract_Search_From_Legacy_SaaS.md) |
| 03 | Zero-Downtime DB Migration & Sharding | Dual-Write / CDC, 4-Step Cutover, Expand & Contract | Hard | [03_Zero_Downtime_DB_Migration_Sharding.md](./problems/06_brownfield_enhancements/03_Zero_Downtime_DB_Migration_Sharding.md) |
| 04 | Decouple Slow Third-Party Payments & Webhooks | Bulkheads, Transactional Outbox, SQS/Kafka, Circuit Breakers | Medium | [04_Decouple_Sync_Third_Party_Payments_Webhooks.md](./problems/06_brownfield_enhancements/04_Decouple_Sync_Third_Party_Payments_Webhooks.md) |
| 05 | Migrate On-Premises App to Multi-Region Cloud | Hybrid Burst, Cloud CDN + WAF, Geo-Routing, Read Replicas | Hard | [05_Migrate_OnPrem_To_Cloud_Multi_Region.md](./problems/06_brownfield_enhancements/05_Migrate_OnPrem_To_Cloud_Multi_Region.md) |
| 06 | Upgrade HTTP Polling Dashboard to Real-Time | SSE / WebSockets, Redis Pub/Sub, Connection Draining, Canary | Medium | [06_Replace_Polling_With_Realtime_Updates.md](./problems/06_brownfield_enhancements/06_Replace_Polling_With_Realtime_Updates.md) |
| 07 | Add Enterprise Multi-Tenancy to Single-Tenant SaaS | Tenant Isolation, Row-Level Security, VIP Silo Sharding | Hard | [07_Introduce_Multi_Tenancy_B2B_SaaS.md](./problems/06_brownfield_enhancements/07_Introduce_Multi_Tenancy_B2B_SaaS.md) |
| 08 | Harden Legacy API (Rate Limiting & Idempotency) | API Gateway, Token Bucket, Idempotency-Key, Expand & Contract | Medium | [08_Harden_Legacy_API_Rate_Limit_Idempotency.md](./problems/06_brownfield_enhancements/08_Harden_Legacy_API_Rate_Limit_Idempotency.md) |

---

## ⏱️ How to Practice Effectively

1. **Copy the worksheet:** Start a blank copy of [problems/_TEMPLATE.md](./problems/_TEMPLATE.md) and set a **45-minute timer**.
2. **Follow the timeboxes:**
   - `00:00 – 05:00` **Requirements** (Functional, Non-Functional, and only essential math)
   - `05:00 – 09:00` **Core Entities** (Primary data objects and relationships)
   - `09:00 – 14:00` **API Design** (Clean endpoints, auth, idempotency)
   - `14:00 – 30:00` **High-Level Design** (Simplest end-to-end working system + data flow)
   - `30:00 – 45:00` **Deep Dives** (Bottlenecks, failure modes, and scaling trade-offs)
3. **Compare and critique:** Review your architecture against the solution guide, paying special attention to the **Thinking Out Loud** blocks and trade-off tables.
4. **Log your timed run:** Record your 5-Phase self-score (`1–4`) and missed bottlenecks in [HLD_Practice_Log.md](../learning_tracking/HLD_Practice_Log.md).
