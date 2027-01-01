# 🏗️ System Design Practice Worksheet: Design WhatsApp / Chat

> **Category:** Real-Time & Geo | **Difficulty:** Hard | **Timebox:** 45 Minutes
> **Primary Patterns:** Real-Time Updates (WebSockets), Message Ordering, Offline Delivery

---

## 1. Requirements (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Before jumping into boxes and databases, I want to narrow down the scope so we build the right system for the next 40 minutes. Chat looks simple on the surface, but maintaining hundreds of millions of persistent connections, guaranteeing strict message ordering, and handling offline mobile devices cleanly are the real challenges. Let me lock in the core features, clarify what we will leave out, and check the numbers that shape our storage and memory footprint."*

Think of a global chat platform like a massive hotel combined with a personal diary. When someone wants to reach you, the system does not shout your message over 500 million open hallway intercom channels; instead, a **hotel front desk switchboard (Redis)** keeps a quick note of your exact **hallway phone extension (gateway IP)** so the sender's server can ring your device directly. Inside each conversation, messages are stamped like **numbered pages in a diary (`seq_id`)** rather than by wall-clock time—so if your phone ever sees page 45 right after page 43, it immediately knows page 44 went missing on the network and can ask the server to fill in the gap.

### Functional Requirements
1. **1-on-1 & Group Messaging:** Users can send and receive real-time text messages and media attachments (images, videos, voice notes) in direct chats and in group chats supporting up to 1,024 members.
2. **Offline Delivery & Sync:** When a recipient is offline, the system durably queues incoming messages, triggers mobile push notifications via APNs or FCM, and reliably syncs all missed messages in order when the client reconnects.
3. **Delivery & Read Receipts:** Senders see real-time message lifecycle transitions from `Sent` (single tick, persisted by server) to `Delivered` (double grey tick, received by recipient's device) and `Read` (double blue tick, opened by recipient).
4. **Online Presence & Last Seen:** Users can see whether their contacts are currently online or view their `Last Seen` timestamp, backed by lightweight heartbeat expiration rather than expensive database writes.
5. **Multi-Device Sync (Deep Dive):** A user can link up to 4 companion devices (Web or Desktop) that receive messages and sync read receipts independently, even when the primary phone is offline.
- **Out of Scope:** Real-time voice and video calling (WebRTC), ephemeral Status/Stories feeds, and the full cryptographic implementation details of End-to-End Encryption (we will acknowledge the Signal Protocol / X3DH / Double Ratchet conceptually without designing the key-exchange math).

### Non-Functional Requirements
| Requirement | Target / Expectation | Why It Matters for Design |
| :--- | :--- | :--- |
| **Scale** | 2 Billion DAU, 500M peak concurrent connections, 100B messages/day (~1.15M avg / ~3M peak msgs/sec) | Forces stateful edge WebSocket gateways, horizontal write scaling (Cassandra), and async group fan-out. |
| **Consistency vs. Availability** | `99.99%` availability (`AP` for presence and typing indicators; `CP` per conversation partition for message ordering) | Presence can be slightly stale during partitions, but messages within a single chat must never reorder or silently drop. |
| **Latency** | `p99 <= 100–200 ms` for online 1-on-1 message delivery | Requires persistent bidirectional connections (WebSockets/MQTT) and direct gateway-to-gateway routing instead of polling. |
| **Durability & Ordering** | Zero message loss once `Sent` is acknowledged; strict per-conversation causal ordering and effectively-once rendering | Demands write-ahead durability, monotonic per-conversation sequence IDs (`seq_id`, a strictly increasing counter per chat), and client-generated idempotency keys (`client_msg_id`, a unique ID attached by the app so retries never create duplicates). |

### Back-of-the-Envelope Estimation (Only What Drives Design)
- **Message Throughput (Write & Fan-Out QPS):** Processing `100 Billion messages/day` averages `100 * 10^9 / 86,400` ≈ `1.15 Million messages/sec`. Assuming a `2.5x–3x` peak-to-average multiplier during evening hours or global events, the ingestion tier must absorb roughly `3 Million messages/sec`.
- **Text & Metadata Storage:** At ~`200 bytes` per message (IDs, timestamps, and encrypted ciphertext), daily text volume is `100 * 10^9 * 200 B` = `20 TB/day` (~`7.3 PB/year`). While classic WhatsApp deletes messages from server queues after delivery to all devices, modern multi-device and cloud-synced chat architectures must budget for durable distributed storage.
- **Media Storage (S3 / Blob):** If 10% of messages carry compressed media (`10 Billion/day`) averaging `100 KB` each, media generates `1 PB/day`. This immediately proves that binary blobs must never pass through chat routing servers and must be offloaded directly to Object Storage and a CDN.
- **Connection Memory Footprint:** Holding `500 Million` concurrent WebSocket connections at ~`10 KB` of kernel/user-space state per socket requires roughly `5 TB` of cluster RAM. With tuned Linux/Netty/Go/BEAM nodes handling `500K–1M` sockets each, we need a fleet of `500–1,000` WebSocket Gateway nodes.

---

## 2. Core Entities (~4 minutes)

> 💭 **Thinking Out Loud:**
> *"Now that we know the scale and access patterns, I want to split our data across the right storage engines. Relational metadata like users, devices, and group membership has low write QPS and benefits from ACID transactions in PostgreSQL. By contrast, billions of daily messages and offline queues are append-heavy and partition-friendly, which fits Apache Cassandra or ScyllaDB. Finally, ephemeral connection mappings and presence heartbeats belong in Redis."*

| Entity | Key Fields | Storage & Role |
| :--- | :--- | :--- |
| **`User`** | `user_id`, `phone_number`, `display_name`, `last_seen_at` | **PostgreSQL** — Core identity and profile metadata. |
| **`UserDevice`** | `device_id`, `user_id`, `push_token`, `platform`, `last_active_at` | **PostgreSQL** — Tracks up to 5 active devices per user for multi-device fan-out and APNs/FCM push tokens. |
| **`Conversation`** | `conversation_id`, `type`, `title`, `created_at` | **PostgreSQL** — Represents a 1-on-1 or group chat room. |
| **`ConversationMember`** | `conversation_id`, `user_id`, `role`, `joined_at` | **PostgreSQL** — Maps users to conversations for authorization and group fan-out lookups. |
| **`Message`** | `conversation_id`, `seq_id`, `message_id`, `client_msg_id`, `sender_id`, `content`, `media_id` | **Cassandra** — Append-heavy chat log partitioned by `conversation_id` and clustered by monotonic `seq_id`. |
| **`OfflineInbox`** | `user_id`, `device_id`, `seq_id`, `conversation_id`, `payload` | **Cassandra** — Per-device undelivered queue drained and deleted once the device acknowledges receipt. |
| **`Session & Presence`** | `session:{user_id}:{device_id}`, `presence:{user_id}`, `idem:{conv_id}:{client_msg_id}` | **Redis** — Ephemeral gateway routing table, TTL-based online status, and fast retry deduplication. |

### Concrete Schema & Indexes

Splitting our data across three specialized storage engines keeps every operation fast and predictable instead of forcing one database to do everything poorly. PostgreSQL handles low-volume relational records like accounts, linked devices, and group membership where strong transactions matter most. Apache Cassandra absorbs the massive stream of incoming messages and offline delivery queues by grouping each chat's rows together under a single partition key. Because server clocks on different machines naturally drift slightly apart (wall-clock drift), each message also carries a **monotonic per-conversation `seq_id`**—a strictly increasing counter (`1, 2, 3...`) assigned per chat so cause-and-effect (causal) order is always crystal clear—plus a **`client_msg_id`** idempotency key that lets the server recognize and safely ignore retried copies of the exact same message. Finally, Redis holds short-lived routing lookups in RAM so we never touch disk just to find out which gateway owns a live socket.

#### Relational Metadata (PostgreSQL DDL)

#### Relational Metadata (PostgreSQL DDL)
```sql
CREATE TABLE users (
    user_id         UUID PRIMARY KEY,
    phone_number    VARCHAR(20) UNIQUE NOT NULL,
    display_name    VARCHAR(100) NOT NULL,
    last_seen_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE user_devices (
    device_id       UUID PRIMARY KEY,
    user_id         UUID NOT NULL REFERENCES users(user_id),
    push_token      TEXT,
    platform        VARCHAR(16) NOT NULL, -- 'ios', 'android', 'web'
    last_active_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_user_devices_user_id ON user_devices(user_id);

CREATE TABLE conversations (
    conversation_id UUID PRIMARY KEY,
    type            VARCHAR(16) NOT NULL, -- 'direct', 'group'
    title           VARCHAR(128),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE conversation_members (
    conversation_id UUID NOT NULL REFERENCES conversations(conversation_id),
    user_id         UUID NOT NULL REFERENCES users(user_id),
    role            VARCHAR(16) NOT NULL DEFAULT 'member', -- 'admin', 'member'
    joined_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (conversation_id, user_id)
);
CREATE INDEX idx_conv_members_user_id ON conversation_members(user_id);
```

#### High-Throughput Message & Offline Inbox Store (Cassandra CQL)
```sql
-- Partitioned by conversation_id for strict per-chat ordering and fast history range scans.
-- For ultra-active groups, add a time bucket (e.g., yyyymm) to the partition key to prevent unbounded partitions.
CREATE TABLE messages (
    conversation_id UUID,
    seq_id          BIGINT,          -- Monotonic per-conversation sequence ID
    message_id      UUID,            -- Server-generated unique ID
    client_msg_id   UUID,            -- Client-generated idempotency key
    sender_id       UUID,
    payload_type    TEXT,            -- 'text', 'image', 'video', 'receipt'
    content         TEXT,            -- Encrypted ciphertext or text
    media_id        UUID,            -- Reference to S3/CDN object if media
    created_at      TIMESTAMP,
    PRIMARY KEY ((conversation_id), seq_id)
) WITH CLUSTERING ORDER BY (seq_id DESC);

-- Offline / Undelivered Inbox per User Device (drained and deleted upon client ACK)
CREATE TABLE offline_inbox (
    user_id         UUID,
    device_id       UUID,
    seq_id          BIGINT,
    conversation_id UUID,
    message_id      UUID,
    payload         BLOB,
    created_at      TIMESTAMP,
    PRIMARY KEY ((user_id, device_id), seq_id)
) WITH CLUSTERING ORDER BY (seq_id ASC);
```

#### Ephemeral Connection, Presence & Idempotency Store (Redis)
- **Session Registry:** Each active socket stores `session:{user_id}:{device_id}` pointing to `{ "gateway": "gw-42.internal:8443", "conn_epoch": 9812 }`, with a `60s` TTL that is continuously refreshed by WebSocket heartbeats so dead connections expire automatically.
- **Presence:** Each online user maintains `presence:{user_id}` with `{ "status": "online", "last_seen": 1700000000 }` and a `45s` TTL, allowing the system to track liveness in memory without writing every heartbeat to disk.
- **Idempotency Cache:** Every recently processed message records `idem:{conversation_id}:{client_msg_id}` mapped to its assigned `seq_id` for `24h`, which lets the server catch duplicate retries from flaky mobile networks before touching Cassandra.

---

## 3. API / System Interface (~5 minutes)

> 💭 **Thinking Out Loud:**
> *"Because chat requires sub-second server pushes, our primary data plane uses persistent WebSockets rather than repeated HTTP polling. However, we still want clean REST endpoints for initial connection bootstrapping, reconnect catch-up pagination, HTTP fallback when WebSockets are blocked, and direct-to-S3 media uploads."*

### Interface 1: Persistent WebSocket Transport & Frames
Clients upgrade a TLS connection to a persistent WebSocket and exchange lightweight JSON or Protobuf frames.
```http
GET /v1/ws/connect
Authorization: Bearer <jwt_token>
X-Device-Id: <device_uuid>

-> 101 Switching Protocols
```
- **Error Responses:** `401 Unauthorized` if the JWT is invalid or expired; `429 Too Many Requests` (with a `Retry-After` header) during regional reconnect storms.

```json
// Client -> Server Frame (SEND_MESSAGE)
{
  "type": "SEND_MESSAGE",
  "conversation_id": "c9f1a2b3-...",
  "client_msg_id": "7d444840-...",
  "content": "<encrypted_ciphertext_or_text>",
  "media_id": null
}

// Server -> Client Frame (SERVER_ACK)
{
  "type": "SERVER_ACK",
  "client_msg_id": "7d444840-...",
  "message_id": "e102a4f0-...",
  "seq_id": 42,
  "status": "SENT"
}
```

### Interface 2: Send Message (HTTP Fallback / Idempotent)
Used when a client is behind a restrictive corporate firewall or sends a message right as a WebSocket drops.
```http
POST /v1/conversations/{conversation_id}/messages
Authorization: Bearer <jwt_token>
Idempotency-Key: <client_msg_id>
Content-Type: application/json

{
  "content": "<encrypted_ciphertext_or_text>",
  "media_id": null
}

-> 201 Created
{
  "message_id": "e102a4f0-...",
  "seq_id": 42,
  "status": "SENT"
}
```
- **Other Status Codes:** `200 OK` if the `Idempotency-Key` was already processed (returns the original `message_id` and `seq_id`); `409 Conflict` if the user was concurrently removed from the group; `413 Payload Too Large` if the text frame exceeds `64 KB`; `429 Too Many Requests` if per-user or per-group rate limits are exceeded.

### Interface 3: Sync Missed Messages (Reconnect Catch-Up)
```http
GET /v1/conversations/{conversation_id}/messages?after_seq=40&limit=100
Authorization: Bearer <jwt_token>

-> 200 OK
{
  "messages": [
    { "seq_id": 41, "message_id": "...", "sender_id": "...", "content": "..." },
    { "seq_id": 42, "message_id": "...", "sender_id": "...", "content": "..." }
  ],
  "has_more": false
}
```
- **Error Responses:** `403 Forbidden` if the authenticated user is not a member of `conversation_id`.

### Interface 4: Request Media Upload Presigned URL (Handling Large Blobs)
```http
POST /v1/media/upload-url
Authorization: Bearer <jwt_token>
Content-Type: application/json

{
  "mime_type": "image/jpeg",
  "size_bytes": 2450000,
  "sha256": "a3f5..."
}

-> 200 OK
{
  "media_id": "99b2c1d0-...",
  "presigned_put_url": "https://s3.amazonaws.com/chat-media/...",
  "expires_in": 900
}
```
- **Error Responses:** `413 Payload Too Large` if the file exceeds allowed limits (e.g., `16 MB` for images or `100 MB` for videos); `415 Unsupported Media Type` for disallowed MIME types.

---

## 4. High-Level Design & Data Flow (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Let's evolve our architecture in three deliberate stages. We will start with a simple baseline to prove the end-to-end flow, then introduce WebSocket gateways, Redis session routing, Cassandra, and S3 to solve connection and storage bottlenecks, and finally add Kafka, async fan-out workers, push notifications, and a CDN for global production resilience."*

When you sketch a chat system in an interview, starting simple helps you explain *why* every extra box exists instead of dropping buzzwords on the whiteboard. Remember the hotel switchboard analogy: at small scale a single receptionist can remember every guest and handle every message, but as soon as millions of devices stay connected at once, you have to separate lightweight connection handling from durable storage and background delivery.

### Version 1: Simple (Baseline MVP)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Mobile / Web Client"] --> LB["⚖️ Load Balancer"]
    LB --> App["⚙️ Single Chat Server"]
    App --> PG[("🗄️ PostgreSQL")]
```
- **Block Explanation:**
  - **Mobile / Web Client:** Connects over HTTP polling or a single WebSocket endpoint to send and fetch messages.
  - **Load Balancer:** Terminates TLS and forwards traffic to the backend chat server.
  - **Single Chat Server:** Handles authentication, in-memory connection state, message routing, and database reads/writes synchronously.
  - **PostgreSQL:** Stores users, conversations, and all chat messages in a single relational database.
- **Where It Breaks:** A single chat server hits OS file-descriptor and memory limits around `50K–100K` sockets—nowhere near `500M` concurrent users. HTTP polling wastes mobile battery and adds seconds of latency, while PostgreSQL chokes under millions of random writes per second and large history scans.

To break past that single-server ceiling, we split responsibilities by bottleneck. Lightweight WebSocket Gateways take over the job of holding open half a billion sockets, Redis steps in as the fast switchboard mapping each user to their current gateway, Cassandra absorbs the append-heavy message stream, and S3 pulls bulky photos and videos completely off the chat path.

### Version 2: Better (Scaled Core)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> NLB["⚖️ L4 Load Balancer"]
    NLB --> GW["🔌 WebSocket Gateways"]
    GW <--> Redis[("⚡ Redis Sessions & Pub/Sub")]
    GW --> Chat["⚙️ Chat Service"]
    Chat --> Cass[("🗄️ Cassandra Messages & Inbox")]
    Client -.->|"Presigned URL"| S3[("📦 S3 Media Bucket")]
```
- **Block Explanation:**
  - **L4 Load Balancer (NLB/Envoy):** Distributes long-lived TCP/WebSocket connections across a horizontal cluster of gateway nodes without inspecting every frame.
  - **WebSocket Gateways:** Lightweight stateful edge nodes whose only job is holding open TCP sockets, running heartbeats, and forwarding frames.
  - **Redis Sessions & Pub/Sub:** Tracks which gateway holds each `user_id:device_id` and routes real-time payloads between Sender's Gateway and Recipient's Gateway.
  - **Chat Service & Cassandra:** Assigns monotonic `seq_id` values, writes messages durably to Cassandra, and inserts undelivered messages into `offline_inbox` when a recipient has no active session.
  - **S3 Media Bucket:** Offloads large binary images and videos completely from the chat servers using client-side presigned URLs.
- **Where It Breaks:** Large group chats (250–1,024 members) cause synchronous fan-out spikes that block Chat Service threads. A single-region Redis Pub/Sub tier becomes a bottleneck and single point of failure under global traffic, and regional network blips trigger reconnect storms that overwhelm authentication and Cassandra catch-up queries.

In production, global traffic and bursty group chats demand two more upgrades: placing WebSocket clusters close to users in multiple regions to cut round-trip latency, and inserting an asynchronous Kafka event bus between ingestion and downstream fan-out. That decoupling lets the Chat Service acknowledge a sender immediately while background workers safely absorb group deliveries and push notifications at their own pace.

### Version 3: Enhanced (Production / Staff-Level)
```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 12}}}%%
flowchart LR
    Client["📱 Client"] --> Edge["🌐 Geo-DNS & L4 Edge"]
    Edge --> GW["🔌 Multi-Region WS Gateways"]
    GW <--> Redis[("⚡ Sharded Redis Registry")]
    GW --> Chat["⚙️ Chat Service"]
    Chat --> Cass[("🗄️ Multi-DC Cassandra")]
    Chat --> Kafka["📨 Kafka Event Bus"]
    Kafka --> Workers["👥 Group Fan-Out & Push Workers"]
    Workers --> Push["🔔 APNs / FCM"]
    Client -.-> CDN["🚀 CDN / S3 Media"]
```
- **Block Explanation:**
  - **Geo-DNS & Multi-Region WS Gateways:** Routes users to the closest regional gateway cluster, reducing handshake and frame latency worldwide while enforcing edge token-bucket rate limiting.
  - **Kafka Event Bus:** Decouples message ingestion from expensive downstream work—group fan-out, push notifications, and analytics—providing durable buffering and backpressure protection.
  - **Group Fan-Out & Push Workers:** Consume group message events asynchronously from Kafka, look up cached member lists, route real-time frames to online members' gateways, and trigger APNs/FCM alerts for offline devices.
  - **Multi-DC Cassandra & CDN:** Replicates durable message logs across regions and caches encrypted media blobs at edge PoPs via CloudFront/CDN for fast downloads.

| HLD Version | What Changed | Bottleneck Solved | Trade-Off Added |
| :--- | :--- | :--- | :--- |
| **V1: Simple** | Single App Server + PostgreSQL | None (baseline MVP) | Hits OS socket limits (~100K) and DB write IOPS ceiling immediately |
| **V2: Better** | WS Gateways + Redis + Cassandra + S3 | Socket scaling, horizontal write throughput, and binary media offloading | Synchronous group fan-out spikes and single-region Redis contention |
| **V3: Enhanced** | Multi-Region Edge + Kafka + Async Workers + CDN | Group fan-out amplification, global latency, and reconnect/push backpressure | Operational complexity, cross-region replication lag, and eventual consistency for global state |

### Step-by-Step Data Flow
1. **Online 1-on-1 Write & Delivery Flow:** Alice's client sends a `SEND_MESSAGE` frame with a `client_msg_id` over her persistent WebSocket to `Gateway 1`. `Gateway 1` forwards it to the `Chat Service`, which checks Redis (`idem:{conv_id}:{client_msg_id}`) for duplicates, assigns the next monotonic `seq_id`, persists the row to Cassandra `messages`, and immediately returns `SERVER_ACK` (`Sent`) to Alice. Next, the service checks Redis for Bob's active `session:{bob_id}:{device_id}`; finding Bob on `Gateway 42`, it pushes the message directly to `Gateway 42`, which delivers it over Bob's open WebSocket and sends a `DELIVERED` receipt back to Alice.
2. **Offline Delivery & Reconnect Catch-Up Flow:** If Bob has no active Redis session, the `Chat Service` writes the message payload to Bob's `offline_inbox` in Cassandra and publishes an event to Kafka. A Push Worker consumes the event and dispatches a wake-up notification through APNs or FCM. When Bob later regains connectivity and opens a WebSocket, his client sends its `last_seq_id` per conversation (or drains `offline_inbox` in batches via `GET /v1/conversations/{id}/messages?after_seq=...`), deletes acknowledged entries from `offline_inbox`, and seamlessly switches to live WebSocket frames.
3. **Media Upload & Download Flow:** Before sending a photo, Alice encrypts the image locally with a random AES-256 key and calls `POST /v1/media/upload-url` to obtain a presigned S3 URL. She uploads the encrypted blob directly to S3, then sends a normal chat message containing only the `{ media_id, cdn_url, aes_key, sha256 }` metadata. Bob's client receives the lightweight message, downloads the encrypted blob from the nearest CDN edge, verifies the SHA-256 hash, and decrypts it locally.

---

## 5. Deep Dives (~15 minutes)

> 💭 **Thinking Out Loud:**
> *"Our Version 3 architecture covers the end-to-end flow, so now let's zoom in on the three hardest problems an interviewer will probe: how we route messages across 500M open connections without melting Redis, how we guarantee strict ordering on flaky mobile networks, and how we handle group fan-out and multi-device sync without blowing up storage or latency."*

Each of the following three deep dives follows the same decision pattern you should use in a live interview: name the concrete bottleneck, compare the tempting naïve alternative against the production design, and trace the exact mechanism that keeps the system reliable at scale.

### Deep Dive 1: Real-Time Connection Routing & Presence
- **The Challenge:** Alice is connected to `Gateway 1` and Bob is connected to `Gateway 42`. How do we locate Bob and deliver a frame in under `100 ms`, while also tracking "Online / Last Seen" status for 2 billion users without overwhelming the database?
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Redis Pub/Sub per User Channel** | Simple to implement; gateways subscribe to `user:{id}` channels on connect. | Creates 500M+ active subscriptions in Redis and does not scale cleanly across multi-region clusters. | ❌ Rejected |
| **Session Registry + Direct Gateway gRPC Mesh** | `O(1)` lookup in sharded Redis (`user -> gateway_ip`); frames travel directly over persistent internal gRPC/TCP streams between gateways. | Requires gateways to maintain an internal mesh and handle stale session entries on abrupt disconnects. | ✅ Chosen |

- **How It Works:** When a client connects to a gateway, the gateway registers `session:{user_id}:{device_id} -> gateway_ip` in a sharded Redis Cluster with a `60s` TTL, refreshed by lightweight `30s` WebSocket heartbeats. To route a message, the Chat Service or sender gateway reads Bob's gateway address from Redis and pushes the frame directly over a persistent internal gRPC stream to `Gateway 42`. For **Online Presence**, we avoid `O(N * contacts)` broadcast storms on login by using **lazy subscription-based presence**—meaning the server only pushes a user's online or offline change to contacts who actively have that chat screen open right now, rather than notifying everyone in their address book whenever they unlock their phone. Behind the scenes, `presence:{user_id}` is simply refreshed in Redis with a `45s` TTL on each heartbeat.

### Deep Dive 2: Message Ordering, Idempotency & Offline Delivery
- **The Challenge:** Mobile networks frequently drop packets, causing clients to retry sends, while two participants in a group chat can send messages at the exact same millisecond. Relying on server wall-clock timestamps (`DateTime.UtcNow`) fails because clocks drift across distributed nodes.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Global Snowflake IDs** | Zero coordination across partitions; roughly time-ordered globally. | Cannot detect missing gaps in a specific chat (`seq 44` missing between `43` and `45`). | ❌ Rejected |
| **Per-Conversation Monotonic Sequencer** | Guarantees strict `1, 2, 3...` gap-free ordering per chat; clients instantly detect missed frames and self-heal. | Requires routing writes for a single `conversation_id` to a single sequencer/Kafka partition. | ✅ Chosen |

- **How It Works:** All writes for a given `conversation_id` are routed via consistent hashing (or Kafka partition key = `conversation_id`) to a single sequencer that assigns `seq_id = 1, 2, 3...`. Because this **monotonic per-conversation `seq_id`** increments cleanly without relying on server clocks (which suffer from **wall-clock drift** across machines), it behaves like numbered pages in a diary: if a client receives `seq_id = 45` while its local cursor is at `43`, it immediately knows page `44` was dropped and fetches the gap via REST. To prevent duplicates during network retries, the client attaches a UUIDv4 **`client_msg_id` idempotency key** (`Idempotency-Key`). Before assigning a new `seq_id`, the server checks `idem:{conversation_id}:{client_msg_id}` in Redis and returns the original `SERVER_ACK` if found, turning at-least-once network delivery into effectively-once rendering.

### Deep Dive 3: Group Chat Fan-Out, Media Offloading & Multi-Device Sync
- **The Challenge:** A single message to a 1,000-member group or a user with 4 linked devices multiplies network delivery and encryption work.
- **Options Considered:**

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Pure Fan-Out on Write (Copy Full Message per User)** | Fast single-table reads when a user comes online. | Massive write and storage amplification for large groups (`1,000x` full payload writes). | ❌ Rejected |
| **Hybrid Fan-Out (Single Log + Lightweight Pointers)** | Message is stored **once** in `messages`; Kafka workers push lightweight notifications to online gateways and pointers to `offline_inbox`. | Slightly more complex worker pipeline and requires a separate mega-channel strategy above `10K+` members. | ✅ Chosen |

- **How It Works:** For WhatsApp groups (up to `1,024` members), the Chat Service uses **hybrid fan-out**—storing the full message body **once** in the shared Cassandra `messages` log while emitting an event to Kafka so workers only deliver tiny notifications to online gateways and lightweight pointers into `offline_inbox` for offline devices (instead of duplicating the full message 1,000 times on disk). For **Multi-Device Sync**, the primary phone is no longer a proxy: the sender's client fetches the public pre-keys for all of the recipient's linked devices (up to 4) and encrypts the small text payload N times (client-side fan-out), while any media attachment is encrypted and uploaded once to S3/CDN.

---

> [!TIP]
> **Interview Talk-Track — The Reconnect Storm Pitch:**
> *"If a regional fiber cut drops 500,000 open WebSockets at once, the biggest danger isn't the outage itself—it's every phone hammering our auth and database layers the exact second connectivity returns. In the client SDK, I pair **exponential backoff with random jitter** so reconnections spread smoothly over tens of seconds instead of arriving as a single wave. Once a socket reopens, I run **prioritized active-chat sync**: the client fetches missed messages for the conversation currently on screen and the most recent threads first, while lazily pulling older background history only when the user scrolls to it."*

---

## 6. Failure Modes & Graceful Degradation

| Component Failure | Impact on Users | Mitigation / Fallback |
| :--- | :--- | :--- |
| **Gateway Node Crash / Thundering Herd Reconnect** | Up to 500K–1M connected clients drop simultaneously and attempt immediate reconnection, risking an auth and DB outage. | Enforce client-side **exponential backoff with random jitter**, L4 connection draining during deploys, and prioritized sync (sync recent active chats before older history). |
| **Hot-Partition / Celebrity Group Chat** | A 1,024-member group sending 500 msgs/sec creates a hot Cassandra partition and starves other chats sharing the same Kafka partition. | Time-bucket Cassandra partition keys (`(conversation_id, yyyymm)`), apply per-group token-bucket rate limits, and isolate high-volume groups onto dedicated worker pools. |
| **Split-Brain Presence / Stale Session Registry** | A user enters an airplane/tunnel without sending TCP `FIN` and reconnects to `Gateway 9` before `Gateway 4`'s Redis key expires; `Gateway 4` could accidentally delete `Gateway 9`'s new session. | Tag each connection with a monotonically increasing **`connection_epoch`** (a version number for that login) and delete sessions via an atomic **Lua compare-and-delete (CAS)** script in Redis, so `Gateway 4` only deletes the key if the stored epoch still matches its own—never wiping out `Gateway 9`'s newer session. |
| **Kafka / Push Worker Lag** | Offline users experience delayed APNs/FCM push notifications, though online 1-on-1 WebSocket delivery remains unaffected. | Isolate 1-on-1 online delivery on the fast path bypassing Kafka group workers; auto-scale consumer groups and shed non-critical analytics events under backpressure. |

---

## 7. Common Follow-Up Curveballs ("What If?" Q&A)

1. **What if a user has 4 linked devices (Phone, Mac, Web, iPad) and reads a message on their Mac—how do the blue ticks and unread badges sync?**
   - *Answer:* Read receipts and unread-cursor updates are modeled as regular control messages (`RECEIPT_SYNC`) sent to the user's own other devices via their `user_id` session entries in Redis. Each linked device processes the sync frame locally, clearing its unread badge and sending the `Read` receipt back to the original sender.
2. **What if the interviewer asks for full-text search across chat history when messages are End-to-End Encrypted?**
   - *Answer:* Because End-to-End Encryption (E2EE) ensures the server only ever sees scrambled ciphertext, server-side search engines like Elasticsearch cannot read or index message bodies. Instead, full-text search must run **client-side** using an on-device **SQLite FTS5 index**—SQLite's built-in fast full-text search table living right inside the phone's local database—which is why WhatsApp relies on local device storage and encrypted user-controlled cloud backups.
3. **What if a user is in a region that blocks WebSockets or is on a flaky 2G mobile network?**
   - *Answer:* The client SDK should implement graceful transport fallback (`WebSockets -> HTTP Long Polling -> SSE + HTTP POST`) without changing higher-level chat semantics. Additionally, replacing verbose JSON with compact binary framing (such as Protobuf over MQTT/TCP) cuts packet overhead and preserves mobile battery life on slow networks.

> [!TIP]
> **Senior Signals vs. Red Flags**
> - **✅ Senior Signal:** Immediately identifies **persistent bidirectional connections (WebSockets/MQTT)** and the **Connection Routing Problem** (`user -> gateway`), separates **binary media (Presigned URL -> S3 -> CDN)** from the chat path, uses **per-conversation monotonic `seq_id`** instead of wall-clock timestamps, and pairs `client_msg_id` idempotency with **jittered reconnect backoff** and **Lua CAS session cleanup**.
> - **❌ Red Flag:** Proposes **HTTP short-polling** for 500M users, streams 50 MB videos directly through Chat Servers, sorts messages globally using `DateTime.UtcNow`, or loops synchronously over 1,000 group members inside the API request thread.
