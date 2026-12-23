# 🏛️ Senior & Staff System Design (HLD) Practice Log

> **Track 45-minute timed whiteboard/diagram runs, 5-Phase Delivery execution, and Senior/Staff trade-off mastery.**

---

## 🎯 45-Minute 5-Phase Scoring Rubric (1–4 Scale)

A **Strong Hire (Senior/Staff)** run averages **3.5+** with no phase below **3.0** and reaches a working **Version 1 baseline** before minute `29:00`.

| Phase | Timebox | 1 — No Hire | 2 — Developing | 3 — Senior (Hire) | 4 — Staff+ (Strong Hire) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **1. Requirements & Math** | `00:00–05:00` | Burns `10+` min on auth/UI; unused byte math | Lists FRs/NFRs but misses out-of-scope or CAP | Locks 3–4 FRs, NFRs, and switch-flipping math in `<= 5 min` | Ties every NFR directly to a downstream architectural switch |
| **2. Core Entities & API** | `05:00–14:00` | Jumps to SQL DDL too early; misses auth/idempotency | Basic entities/CRUD; trusts `userId` in body | Clean entities, JWT header auth, `Idempotency-Key`, cursor pagination | Calls out payload boundaries, versioning, and error codes (`409`/`429`) |
| **3. HLD (V1 -> V2 -> V3)** | `14:00–30:00` | Over-engineers Kafka/sharding on box 1; no working path | Draws V1 late (`> 30 min`) or skips failure points | Working V1 by `~25 min`; earns every V2/V3 box from a bottleneck | Completes V1 in `~10 min`, leaving `18–20 min` for deep dives |
| **4. Deep Dives & Failures** | `30:00–45:00` | Hand-waves *"add Redis"* or *"shard DB"* | Names patterns without eviction, shard keys, or DLQs | Exact shard keys, Lua/Fencing, TTL jitter, graceful degradation | Quantifies `p99` tail latency, blast radius, backpressure, and ops |

---

## 📂 Greenfield Problem Readiness Matrix (18 Problems)

Use [problems/_TEMPLATE.md](../system-design/problems/_TEMPLATE.md) for timed `45`-minute blank-slate runs, then compare against the reference guide.

| Phase | Category | Problem | Primary Patterns | Status | Best Time | Self-Score |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| **Phase 1 (Easy)** | Core Infra | [URL Shortener (Bitly)](../system-design/problems/01_core_infrastructure/01_Design_URL_Shortener_Bitly.md) | Scaling Reads, ID Gen, Cache | ⚪ Queued | — | — |
| **Phase 1 (Easy)** | Core Infra | [Rate Limiter](../system-design/problems/01_core_infrastructure/02_Design_Rate_Limiter.md) | Distributed Counters, Redis Lua | ⚪ Queued | — | — |
| **Phase 1 (Easy)** | Social | [Gaming Leaderboard](../system-design/problems/02_social_and_feeds/01_Design_Gaming_Leaderboard.md) | Redis `ZSET`, Caching | ⚪ Queued | — | — |
| **Phase 1 (Easy)** | Media | [Pastebin](../system-design/problems/03_media_and_storage/01_Design_Pastebin.md) | Large Blobs, TTL, Read Scale | ⚪ Queued | — | — |
| **Phase 2 (Med)** | Social | [Twitter / X News Feed](../system-design/problems/02_social_and_feeds/02_Design_Twitter_X_News_Feed.md) | Hybrid Fan-out, Hot Keys | ⚪ Queued | — | — |
| **Phase 2 (Med)** | Social | [Notification System](../system-design/problems/02_social_and_feeds/03_Design_Notification_System.md) | Async Queues, Priority, DLQ | ⚪ Queued | — | — |
| **Phase 2 (Med)** | Core Infra | [Web Crawler](../system-design/problems/01_core_infrastructure/03_Design_Web_Crawler.md) | Frontier, Politeness, Bloom | ⚪ Queued | — | — |
| **Phase 2 (Med)** | Core Infra | [Typeahead / Autocomplete](../system-design/problems/01_core_infrastructure/05_Design_Typeahead_Autocomplete.md) | Trie / Prefix, Top-K Cache | ⚪ Queued | — | — |
| **Phase 2 (Med)** | Geo | [Yelp / Nearby Places](../system-design/problems/05_realtime_and_geo/01_Design_Yelp_Nearby_Places.md) | PostGIS GiST, Geohash | ⚪ Queued | — | — |
| **Phase 2 (Med)** | Commerce | [Online Auction / Bidding](../system-design/problems/04_booking_and_commerce/02_Design_Online_Auction.md) | Contention, OCC, SSE | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Commerce | [Ticketmaster](../system-design/problems/04_booking_and_commerce/01_Design_Ticketmaster.md) | Contention, Locks, Waiting Room | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Commerce | [Payment System & Ledger](../system-design/problems/04_booking_and_commerce/03_Design_Payment_System_Ledger.md) | Double-Entry, Outbox, Idempotency | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Core Infra | [Distributed Task Scheduler](../system-design/problems/01_core_infrastructure/04_Design_Distributed_Task_Scheduler.md) | Leases, Fencing, Time-Buckets | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Core Infra | [AI / LLM RAG Platform](../system-design/problems/01_core_infrastructure/06_Design_AI_RAG_Platform.md) | Hybrid BM25+HNSW, RRF, SSE | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Media | [YouTube / Netflix](../system-design/problems/03_media_and_storage/02_Design_YouTube_Netflix.md) | Pre-signed URLs, Transcoding, CDN | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Media | [Dropbox / Google Drive](../system-design/problems/03_media_and_storage/03_Design_Dropbox_Google_Drive.md) | Chunking, Dedup, Delta Sync | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Real-Time | [WhatsApp / Chat](../system-design/problems/05_realtime_and_geo/02_Design_WhatsApp_Chat.md) | WebSockets, Ordering, Offline | ⚪ Queued | — | — |
| **Phase 3 (Hard)** | Real-Time | [Uber](../system-design/problems/05_realtime_and_geo/03_Design_Uber.md) | H3/Geo, Dispatch, High-Write | ⚪ Queued | — | — |

---

## 🔧 Brownfield Enhancement Readiness Matrix (8 Scenarios)

Use [problems/_BROWNFIELD_TEMPLATE.md](../system-design/problems/_BROWNFIELD_TEMPLATE.md) for timed `45`-minute zero-downtime migration drills.

| # | Scenario | Primary Patterns | Difficulty | Status | Best Time | Self-Score |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 01 | [Scale Melting E-Commerce Monolith](../system-design/problems/06_brownfield_enhancements/01_Scale_Melting_Monolith_Ecommerce.md) | CDN, PgBouncer, Cache-Aside, Strangler | Medium | ⚪ Queued | — | — |
| 02 | [Extract Search from Legacy SaaS](../system-design/problems/06_brownfield_enhancements/02_Extract_Search_From_Legacy_SaaS.md) | Strangler Fig, Debezium CDC, Hybrid Search | Medium | ⚪ Queued | — | — |
| 03 | [Zero-Downtime DB Migration & Sharding](../system-design/problems/06_brownfield_enhancements/03_Zero_Downtime_DB_Migration_Sharding.md) | 4-Step Cutover, Expand & Contract | Hard | ⚪ Queued | — | — |
| 04 | [Decouple Sync Payments & Webhooks](../system-design/problems/06_brownfield_enhancements/04_Decouple_Sync_Third_Party_Payments_Webhooks.md) | Bulkheads, Outbox, Circuit Breakers | Medium | ⚪ Queued | — | — |
| 05 | [Migrate On-Prem to Multi-Region Cloud](../system-design/problems/06_brownfield_enhancements/05_Migrate_OnPrem_To_Cloud_Multi_Region.md) | Hybrid Burst, Geo-Routing, Read Replicas | Hard | ⚪ Queued | — | — |
| 06 | [Upgrade Polling to Real-Time Updates](../system-design/problems/06_brownfield_enhancements/06_Replace_Polling_With_Realtime_Updates.md) | SSE/WebSockets, Redis Pub/Sub, Canary | Medium | ⚪ Queued | — | — |
| 07 | [Add Enterprise Multi-Tenancy to SaaS](../system-design/problems/06_brownfield_enhancements/07_Introduce_Multi_Tenancy_B2B_SaaS.md) | RLS, Shuffle Sharding, VIP Silo | Hard | ⚪ Queued | — | — |
| 08 | [Harden Legacy API (Rate Limit & Idempotency)](../system-design/problems/06_brownfield_enhancements/08_Harden_Legacy_API_Rate_Limit_Idempotency.md) | Token Bucket, `Idempotency-Key`, Gateway | Medium | ⚪ Queued | — | — |

---

## 📝 Timed Session & Mock Interview Log

| Date | Track | Problem | Mode (Solo / Mock) | V1 Time | Total Time | Avg Score (1–4) | Key Bottleneck Missed / Action Item |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| — | — | — | — | — | — | — | *Log your first 45-minute timed run here.* |
