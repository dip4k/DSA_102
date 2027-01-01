# 37. High-Throughput URL Shortener & Real-Time Analytics System (TinyURL / Bitly)

## 📌 Context & Motivation
Picture a busy **coat-check ticket desk** at a sold-out theater. Instead of inventing a unique label from scratch or shouting down the hallway to check if another clerk already wrote "Blue-12," every clerk pulls pre-printed numbered claim stubs from a sealed roll of 10,000 tickets. When a guest comes back to pick up their coat, the clerk glances straight at the front rack to hand the coat over immediately, while an assistant drops a quick tally mark into a side bucket so the pickup line never stalls.

A **URL Shortener System (TinyURL / Bitly)** works the exact same way at internet scale. It is a classic Senior and Staff Backend & Distributed Systems LLD problem asked across **Google, Microsoft, Meta, Amazon, and Stripe** because it tests far more than turning a long string into a short string. While novice candidates often treat this as a quick hashing script, interviewers are evaluating whether you can combine five production-grade ideas into one clean, resilient design:

1. **Bijective Base62 Encoding & ID Generation**: Converting unique numbers into compact 7-character URLs (`62^7` = 3,521,614,606,208 unique codes, over 3.52 trillion) with no collision retry loops.
2. **Distributed ID Generation**: Choosing between Distributed Atomic Range Allocation (ZooKeeper/Etcd/Redis token batches), Twitter Snowflake, and cryptographic hashing with collision checks.
3. **Cache-Aside Architecture**: Putting a fast memory tier (in-process LRU or Redis) in front of persistent storage so 100,000+ read QPS stay under a 5ms redirect latency budget.
4. **Non-Blocking Asynchronous Click Analytics**: Dropping click events, geolocations, and referrers into a bounded background channel so analytics never slow down the user's redirect.
5. **HTTP 301 vs. 302/307 Redirect Semantics**: Weighing browser-side caching savings against accurate server-side click tracking.

---

## 🏛️ Phase 1: Scope & Non-Functional Requirements (NFRs)

Before sketching a single class, lock down what the system must do and how hard it must work under real traffic. A URL shortener looks deceptively simple until you realize that reads and writes behave like two completely different workloads, and a single HTTP status-code choice can silently break your entire analytics product.

### Functional Requirements
Every user interaction falls into five core capabilities. First, the service must **shorten an arbitrary long URL** into a compact 7-character short code. Second, marketing teams and power users need **custom aliases** (such as `tiny.url/blackfriday`) with deterministic collision rejection if someone already claimed that name. Third, the hot read path must **resolve a short code and return the original URL** with sub-5ms latency. Fourth, links need optional **expiration timestamps (TTL)** so temporary campaign URLs stop redirecting and return `HTTP 410 Gone` once they expire. Finally, the service must capture **asynchronous click analytics**—including timestamp, referrer, and user agent—without adding measurable latency to the redirect response.

### Non-Functional Requirements
This system operates at a **100:1 read-to-write ratio**, meaning roughly 100,000 redirects per second for every 1,000 new links created. Because reads dominate so heavily, the redirect path follows the **Cache-Aside pattern** to meet a **sub-5ms SLA**, checking in-memory cache first and falling back to durable storage only on a cache miss. On the write side, generating codes via **bijective Base62 conversion over unique 64-bit sequence IDs** guarantees zero collisions by construction—no wasted database probes to check whether a random string is already taken.

Equally important is isolating **non-blocking observability** from the synchronous request-response path: a slow analytics store must never stall a redirect. Finally, the service should return **HTTP 302 Found** (or **HTTP 307 Temporary Redirect**) rather than **HTTP 301 Permanent Redirect**. Even though a 301 redirect saves server bandwidth, browsers cache 301 responses locally for a very long time (often indefinitely) and jump straight to the destination URL on repeat visits, completely bypassing your backend and destroying click analytics accuracy.

> 💭 **Thinking Out Loud:** "Before we talk about storage or hashing, I want to confirm whether accurate click analytics is a hard requirement. Because it is, we should use HTTP 302 Found instead of 301 Permanent Redirect—301 causes browsers to cache the destination locally and bypass our servers on repeat clicks, which would quietly starve our analytics pipeline."

---

## 🏛️ Phase 2: Core Domain Contracts

```csharp
public interface ITokenGenerator
{
    long NextId();
}

public interface ICacheStore
{
    Task<UrlMapping?> GetAsync(string shortCode);
    Task SetAsync(string shortCode, UrlMapping mapping, TimeSpan? ttl = null);
    Task InvalidateAsync(string shortCode);
}

public interface IAnalyticsService
{
    ValueTask TrackClickAsync(ClickEvent clickEvent);
    long GetTotalClicks(string shortCode);
    IReadOnlyDictionary<string, int> GetReferrerStats(string shortCode);
}

public interface IUrlShortenerService
{
    Task<string> ShortenUrlAsync(string originalUrl, string userId, string? customAlias = null, TimeSpan? ttl = null);
    Task<string?> ResolveUrlAsync(string shortCode, string? referrer = null);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

### Class Diagram

```mermaid
classDiagram
    class UrlMapping {
        +string ShortCode
        +string OriginalUrl
        +string CreatedByUserId
        +DateTime CreatedAtUtc
        +DateTime? ExpiresAtUtc
        +bool IsActive
        +long ClickCount
        +IsExpired(DateTime now) bool
    }

    class ClickEvent {
        +string ShortCode
        +DateTime ClickedAtUtc
        +string Referrer
        +string UserAgent
    }

    class Base62Encoder {
        +Encode(long value)$ string
        +Decode(string shortCode)$ long
    }

    class ITokenGenerator {
        <<interface>>
        +NextId() long
    }

    class AtomicRangeTokenGenerator {
        -long _current
        -long _maxRangeLimit
        -int _rangeBatchSize
        +NextId() long
    }

    class UrlShortenerService {
        -ITokenGenerator _tokenGen
        -ICacheStore _cache
        -IAnalyticsService _analytics
        +ShortenUrlAsync(string originalUrl, string userId) Task~string~
        +ResolveUrlAsync(string shortCode, string referrer) Task~string~
    }

    ITokenGenerator <|.. AtomicRangeTokenGenerator
    UrlShortenerService --> ITokenGenerator : allocates IDs
    UrlShortenerService --> UrlMapping : creates
    UrlShortenerService --> ClickEvent : publishes
```

### Cache-Aside & Analytics Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Browser
    participant Service as UrlShortenerService
    participant Cache as ICacheStore (LRU / Redis)
    participant DB as Persistent Storage
    participant Channel as Channel of ClickEvent
    participant Analytics as Background Analytics Engine

    User->>Service: ResolveUrl("promo24")
    Service->>Cache: TryGet("promo24")
    alt Cache Hit
        Cache-->>Service: UrlMapping
    else Cache Miss
        Service->>DB: QueryByShortCode("promo24")
        DB-->>Service: UrlMapping
        Service->>Cache: Set("promo24", UrlMapping, TTL)
    end

    alt URL Expired or Inactive
        Service-->>User: Error: 410 Gone / Expired
    else URL Valid
        Service->>Channel: WriteAsync(ClickEvent) [Non-blocking]
        Service-->>User: HTTP 302 Redirect to Original URL
    end

    par Async Processing
        Channel-->>Analytics: Consume ClickEvent
        Analytics->>Analytics: Increment metrics, aggregate referrers & geo
    end
```

> 💭 **Thinking Out Loud:** "Notice how I separated `ClickEvent` publication from database lookup with an in-process channel. Just like the coat-check assistant dropping a tally mark into a side bucket, `ResolveUrlAsync` hands off the redirect as soon as it validates expiration—if the analytics engine falls behind during a viral spike, the user's browser still gets its 302 redirect immediately."

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

### 1. ID Generation Strategy Comparison
Choosing how to mint short codes is the single most common fork in a URL shortener interview. Many candidates reach straight for **MD5 or SHA-256 hashing**, truncating the digest to 7 characters. That feels stateless and clever at first, because hashing the same URL always produces the same output—but by the Birthday Paradox, collisions show up far sooner than intuition suggests. Once collisions occur, every write has to query the database, detect the clash, append a salt or counter, re-hash, and retry in a loop, turning a cheap write into unpredictable database churn.

The second common proposal is **Twitter Snowflake**, which packs a 41-bit timestamp, 10-bit node ID, and 12-bit sequence into a 64-bit integer. Snowflake is fantastic for time-sortable database primary keys, yet those bit shifts produce huge numbers around `10^18`. When you encode an 18-digit integer in Base62, you end up with 10 to 11 characters—too long when the product explicitly asks for compact 7-character links.

**Distributed Atomic Range Allocation** gives us the best of both worlds, just like handing each coat-check clerk a sealed roll of 10,000 numbered stubs. A coordinator such as ZooKeeper, Etcd, or Redis assigns each application server a disjoint block of IDs (say `1,000,000,000` through `1,000,009,999`). The server hands out numbers from pure local memory with zero network calls per write, zero collisions across nodes, and minimal numeric magnitude so every code fits comfortably inside 7 characters.

| Strategy | Implementation | Length | Pros | Cons / Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **MD5 / SHA-256 Hash Substring** | `Base62(MD5(url)[0..6])` | 7 chars | Stateless; reproducible for identical URLs. | ❌ High collision probability via Birthday Paradox; requires expensive collision resolution loops in DB. |
| **Twitter Snowflake** | 41b Timestamp + 10b Node + 12b Sequence | 10-11 chars | Globally distributed; time-sortable. | ❌ High numeric magnitude (`~10^18`) produces URLs with 10+ characters, violating "short URL" requirements. |
| **Central ZooKeeper Range Allocator** | Assigns blocks of 1,000,000 IDs to app nodes | 6-7 chars | Sequential local in-memory increments; guaranteed zero collisions; minimum character length. | ✅ **Industry Standard (TinyURL / Bitly)**. Nodes allocate local ranges without central network calls on every request. |

### 2. Base62 Bijective Conversion
Base62 uses the 62 URL-safe alphanumeric characters `[0-9a-zA-Z]`, avoiding symbols like `+`, `/`, or `=` that require percent-encoding in browsers. Each character position multiplies capacity by 62: a 6-character code supports `62^6` = **56.8 billion** unique URLs, while a 7-character code expands to `62^7` = **3.52 trillion** unique URLs. Even if your platform generates 1,000 new short links every single second around the clock, 7 characters will not run out for more than 110 years. Because every non-negative integer encodes to exactly one Base62 string and decodes back to the exact same integer, the conversion is a clean, reversible bijection with no ambiguity.

### 3. Asynchronous Producer-Consumer Pipeline
Recording click metrics directly inside the redirect handler would couple a fast, read-only cache hit to a slower aggregation write. Instead, `UrlShortenerService` pushes each `ClickEvent` into a bounded `System.Threading.Channels.Channel<ClickEvent>`, which acts as a thread-safe in-memory shock absorber between web threads and the background analytics worker.

Setting a finite capacity protects the process from running out of memory if a viral link suddenly triggers a flood of clicks. When the buffer fills up, applying `BoundedChannelFullMode.DropOldest` lets the newest click overwrite the oldest unconsumed event instead of blocking the producer thread—explicitly trading a tiny sliver of analytics completeness during extreme surges to keep redirect availability and tail latency rock-solid. Meanwhile, a single dedicated background consumer reads events from the channel and updates click totals and referrer histograms cleanly off the request path.

> 💭 **Thinking Out Loud:** "I'm choosing range allocation over MD5 hashing and Snowflake because hashing forces collision-check round trips and Snowflake IDs encode to 10+ characters. With pre-allocated batches, every write is a fast local counter increment that stays within 7 Base62 characters. And for analytics, bounding the channel with `DropOldest` ensures a traffic spike can shed a few old tally marks without ever stalling a user's redirect."

---

## 🏛️ Phase 5: Idiomatic Production Implementations

### Plain-English Mental Model: Base62 Conversion Walkthrough
Before reading the code, trace how Base62 turns a small decimal integer into a reversible short code—it works just like converting a number to binary (base 2) or hex (base 16), except we divide by **62** and pick digits from `0-9` (values `0–9`), `a-z` (values `10–35`), and `A-Z` (values `36–61`). Let us encode the number **`125`**:

1. **First division:** `125 / 62 = 2` with remainder **`1`**. Index `1` in our alphabet is `'1'`.
2. **Second division:** `2 / 62 = 0` with remainder **`2`**. Index `2` in our alphabet is `'2'`. Now the quotient is `0`, so we stop.
3. **Reverse the digits:** Because remainders come out least-significant first (`'1'`, then `'2'`), reversing them gives **`"21"`**.
4. **Pad to 7 characters:** Left-padding with `'0'` produces the fixed-width short code **`"0000021"`**.
5. **Decode back to prove reversibility:** Reading left to right, leading zeros add `0`, leaving `2 * 62^1 + 1 * 62^0 = 124 + 1 = 125`. Every unique number round-trips cleanly back to itself.

### Primary: Production C# (.NET 8/9)

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Text;
using System.Threading;
using System.Threading.Channels;
using System.Threading.Tasks;

namespace TinyUrl.SystemDesign;

public sealed class UrlMapping
{
    public string ShortCode { get; }
    public string OriginalUrl { get; }
    public string CreatedByUserId { get; }
    public DateTime CreatedAtUtc { get; }
    public DateTime? ExpiresAtUtc { get; }
    public bool IsActive { get; set; }

    public UrlMapping(
        string shortCode,
        string originalUrl,
        string createdByUserId,
        DateTime createdAtUtc,
        DateTime? expiresAtUtc = null)
    {
        ShortCode = shortCode;
        OriginalUrl = originalUrl;
        CreatedByUserId = createdByUserId;
        CreatedAtUtc = createdAtUtc;
        ExpiresAtUtc = expiresAtUtc;
        IsActive = true;
    }

    public bool IsExpired(DateTime currentUtc) =>
        ExpiresAtUtc.HasValue && currentUtc >= ExpiresAtUtc.Value;
}

public sealed record ClickEvent(
    string ShortCode,
    DateTime ClickedAtUtc,
    string Referrer,
    string UserAgent);

public static class Base62Encoder
{
    private const string Alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

    public static string Encode(long value)
    {
        if (value == 0) return Alphabet[0].ToString();

        var sb = new StringBuilder();
        while (value > 0)
        {
            int remainder = (int)(value % 62);
            sb.Append(Alphabet[remainder]);
            value /= 62;
        }

        // Pad to ensure consistent 7-character length
        while (sb.Length < 7)
        {
            sb.Append('0');
        }

        char[] arr = sb.ToString().ToCharArray();
        Array.Reverse(arr);
        return new string(arr);
    }

    public static long Decode(string shortCode)
    {
        long result = 0;
        foreach (char c in shortCode)
        {
            int digit = Alphabet.IndexOf(c);
            if (digit < 0) throw new ArgumentException($"Invalid Base62 character: {c}");
            result = result * 62 + digit;
        }
        return result;
    }
}

public interface ITokenGenerator
{
    long NextId();
}

public sealed class AtomicRangeTokenGenerator : ITokenGenerator
{
    private long _current;
    private long _maxLimit;
    private readonly int _batchSize;
    private readonly object _lock = new();

    public AtomicRangeTokenGenerator(int batchSize = 10000)
    {
        _batchSize = batchSize;
        AllocateNextRange();
    }

    private void AllocateNextRange()
    {
        // MOCK CAVEAT: This local stand-in resets _current to 1_000_000_000L on every refill,
        // which would repeat IDs after exhausting the first batch. In distributed production,
        // replace this with an external atomic incrementer (e.g., Redis INCRBY, ZooKeeper, or Etcd):
        // long start = Redis.IncrBy("url_id_token_counter", _batchSize);
        _current = 1000000000L; // Start at 1 Billion for clean 7-char URLs
        _maxLimit = _current + _batchSize;
    }

    public long NextId()
    {
        lock (_lock)
        {
            if (_current >= _maxLimit)
            {
                AllocateNextRange();
            }
            return _current++;
        }
    }
}

public interface ICacheStore
{
    Task<UrlMapping?> GetAsync(string shortCode);
    Task SetAsync(string shortCode, UrlMapping mapping, TimeSpan? ttl = null);
}

public sealed class MemoryCacheStore : ICacheStore
{
    private readonly ConcurrentDictionary<string, UrlMapping> _cache = new();

    public Task<UrlMapping?> GetAsync(string shortCode)
    {
        _cache.TryGetValue(shortCode, out var val);
        return Task.FromResult(val);
    }

    public Task SetAsync(string shortCode, UrlMapping mapping, TimeSpan? ttl = null)
    {
        _cache[shortCode] = mapping;
        return Task.CompletedTask;
    }
}

public interface IAnalyticsService : IAsyncDisposable
{
    ValueTask TrackClickAsync(ClickEvent clickEvent);
    long GetTotalClicks(string shortCode);
    IReadOnlyDictionary<string, int> GetReferrerStats(string shortCode);
}

public sealed class AsyncAnalyticsService : IAnalyticsService
{
    private readonly Channel<ClickEvent> _channel;
    private readonly ConcurrentDictionary<string, long> _totalClicks = new();
    private readonly ConcurrentDictionary<string, ConcurrentDictionary<string, int>> _referrerStats = new();
    private readonly Task _consumerTask;
    private readonly CancellationTokenSource _cts = new();

    public AsyncAnalyticsService(int capacity = 50000)
    {
        var options = new BoundedChannelOptions(capacity)
        {
            FullMode = BoundedChannelFullMode.DropOldest,
            SingleWriter = false,
            SingleReader = true
        };
        _channel = Channel.CreateBounded<ClickEvent>(options);
        _consumerTask = Task.Run(ConsumeChannelAsync);
    }

    public ValueTask TrackClickAsync(ClickEvent clickEvent)
    {
        return _channel.Writer.WriteAsync(clickEvent);
    }

    private async Task ConsumeChannelAsync()
    {
        var reader = _channel.Reader;
        while (await reader.WaitToReadAsync(_cts.Token))
        {
            while (reader.TryRead(out var ev))
            {
                _totalClicks.AddOrUpdate(ev.ShortCode, 1, (_, current) => current + 1);

                var refMap = _referrerStats.GetOrAdd(ev.ShortCode, _ => new ConcurrentDictionary<string, int>());
                refMap.AddOrUpdate(ev.Referrer, 1, (_, count) => count + 1);
            }
        }
    }

    public long GetTotalClicks(string shortCode) =>
        _totalClicks.TryGetValue(shortCode, out long count) ? count : 0;

    public IReadOnlyDictionary<string, int> GetReferrerStats(string shortCode) =>
        _referrerStats.TryGetValue(shortCode, out var map) ? map : new Dictionary<string, int>();

    public async ValueTask DisposeAsync()
    {
        _channel.Writer.Complete();
        // MOCK CAVEAT: Cancelling _cts immediately interrupts WaitToReadAsync(_cts.Token)
        // before the consumer finishes draining any remaining buffered events in the channel.
        // In production graceful shutdown, let _consumerTask drain to completion (with a timeout)
        // and only cancel _cts if the shutdown deadline expires.
        _cts.Cancel();
        await Task.WhenAny(_consumerTask, Task.Delay(200));
        _cts.Dispose();
    }
}

public sealed class UrlShortenerService
{
    private readonly ITokenGenerator _tokenGenerator;
    private readonly ICacheStore _cache;
    private readonly IAnalyticsService _analytics;
    private readonly ConcurrentDictionary<string, UrlMapping> _database = new();

    public UrlShortenerService(
        ITokenGenerator tokenGenerator,
        ICacheStore cache,
        IAnalyticsService analytics)
    {
        _tokenGenerator = tokenGenerator;
        _cache = cache;
        _analytics = analytics;
    }

    public async Task<string> ShortenUrlAsync(
        string originalUrl,
        string userId,
        string? customAlias = null,
        TimeSpan? ttl = null)
    {
        if (string.IsNullOrWhiteSpace(originalUrl))
            throw new ArgumentException("Original URL cannot be empty.", nameof(originalUrl));

        string shortCode;
        if (!string.IsNullOrWhiteSpace(customAlias))
        {
            shortCode = customAlias.Trim();
            if (_database.ContainsKey(shortCode))
                throw new InvalidOperationException($"Custom alias '{shortCode}' already exists.");
        }
        else
        {
            long id = _tokenGenerator.NextId();
            shortCode = Base62Encoder.Encode(id);
        }

        DateTime now = DateTime.UtcNow;
        DateTime? expiresAt = ttl.HasValue ? now + ttl.Value : null;
        var mapping = new UrlMapping(shortCode, originalUrl, userId, now, expiresAt);

        _database[shortCode] = mapping;
        await _cache.SetAsync(shortCode, mapping, ttl);
        return shortCode;
    }

    public async Task<string?> ResolveUrlAsync(string shortCode, string? referrer = "direct")
    {
        // 1. Check L1 / L2 Cache
        var mapping = await _cache.GetAsync(shortCode);

        // 2. Cache Miss: Fallback to persistent DB
        if (mapping == null)
        {
            _database.TryGetValue(shortCode, out mapping);
            if (mapping != null)
            {
                await _cache.SetAsync(shortCode, mapping);
            }
        }

        if (mapping == null) return null; // 404 Not Found

        // 3. Expiration Check: 410 Gone
        if (mapping.IsExpired(DateTime.UtcNow))
            return null;

        // 4. Fire-and-forget asynchronous click analytics
        var clickEvent = new ClickEvent(shortCode, DateTime.UtcNow, referrer ?? "direct", "Mozilla/5.0");
        await _analytics.TrackClickAsync(clickEvent);

        return mapping.OriginalUrl;
    }
}

public static class Program
{
    public static async Task Main()
    {
        Console.WriteLine("=== 🚀 PRODUCTION URL SHORTENER & ANALYTICS SYSTEM ===\n");

        var tokenGenerator = new AtomicRangeTokenGenerator(batchSize: 5000);
        var cache = new MemoryCacheStore();
        await using var analytics = new AsyncAnalyticsService();
        var service = new UrlShortenerService(tokenGenerator, cache, analytics);

        // 1. Shorten standard URL
        string longUrl1 = "https://example.com/system-design/interview-mastery-guide";
        Console.WriteLine($"1. Shortening long URL: {longUrl1}");
        string code1 = await service.ShortenUrlAsync(longUrl1, "user_alice");
        Console.WriteLine($"   -> Generated Short Code: {code1} (tiny.url/{code1})");
        Console.WriteLine($"   -> Decoded Base62 ID: {Base62Encoder.Decode(code1)}\n");

        // 2. Shorten with Custom Alias
        string longUrl2 = "https://example.com/blackfriday-deals-2026";
        Console.WriteLine($"2. Shortening with custom alias 'blackfriday': {longUrl2}");
        string code2 = await service.ShortenUrlAsync(longUrl2, "user_bob", customAlias: "blackfriday");
        Console.WriteLine($"   -> Custom Short Code: {code2} (tiny.url/{code2})\n");

        // 3. Duplicate Custom Alias Collision Check
        Console.WriteLine("3. Testing duplicate alias collision for 'blackfriday':");
        try
        {
            await service.ShortenUrlAsync("https://competitor.com", "user_charlie", customAlias: "blackfriday");
        }
        catch (InvalidOperationException ex)
        {
            Console.WriteLine($"   ✅ Caught expected collision error: '{ex.Message}'\n");
        }

        // 4. Resolve URL & verify redirection
        Console.WriteLine($"4. Resolving short code '{code1}':");
        string? resolved = await service.ResolveUrlAsync(code1, referrer: "twitter.com");
        Console.WriteLine($"   -> Redirect Target: {resolved}\n");

        // 5. Test TTL Expiration
        Console.WriteLine("5. Testing TTL Expiration (1-second temporary link):");
        string tempCode = await service.ShortenUrlAsync("https://flashsale.com", "user_alice", ttl: TimeSpan.FromSeconds(1));
        Console.WriteLine($"   -> Created temporary link: {tempCode}");
        Console.WriteLine($"   -> Immediate resolve: {(await service.ResolveUrlAsync(tempCode) != null ? "Active" : "Expired")}");
        Console.WriteLine("   -> Waiting 1.5 seconds...");
        await Task.Delay(1500);
        Console.WriteLine($"   -> Resolve after TTL: {(await service.ResolveUrlAsync(tempCode) == null ? "✅ Expired / 410 Gone" : "Active")}\n");

        // 6. High-Throughput Async Analytics
        Console.WriteLine("6. Simulating 50 concurrent clicks across referrers...");
        string[] referrers = { "twitter.com", "linkedin.com", "google.com", "reddit.com" };
        var tasks = new List<Task>();
        for (int i = 0; i < 50; i++)
        {
            tasks.Add(service.ResolveUrlAsync(code2, referrer: referrers[i % referrers.Length]));
        }
        await Task.WhenAll(tasks);
        await Task.Delay(300); // Allow channel consumer to drain

        Console.WriteLine($"\n=== 📊 ANALYTICS FOR 'tiny.url/{code2}' ===");
        Console.WriteLine($"Total Clicks: {analytics.GetTotalClicks(code2)}");
        foreach (var (src, count) in analytics.GetReferrerStats(code2))
        {
            Console.WriteLine($"  • Referrer [{src}]: {count} clicks");
        }

        Console.WriteLine("\n=== URL Shortener Correctness & Non-Blocking Analytics Verified! ===");
    }
}
```

---

### Secondary: Production Python (3.11+)

```python
from __future__ import annotations
import time
import queue
import threading
from typing import Dict, Optional, Tuple


class Base62Encoder:
    ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

    @classmethod
    def encode(cls, value: int) -> str:
        if value == 0:
            return cls.ALPHABET[0].zfill(7)

        digits = []
        while value > 0:
            digits.append(cls.ALPHABET[value % 62])
            value //= 62

        while len(digits) < 7:
            digits.append("0")

        return "".join(reversed(digits))

    @classmethod
    def decode(cls, short_code: str) -> int:
        result = 0
        for char in short_code:
            idx = cls.ALPHABET.find(char)
            if idx == -1:
                raise ValueError(f"Invalid Base62 character: {char}")
            result = result * 62 + idx
        return result


class AtomicRangeTokenGenerator:
    """
    Simulates distributed range allocator (e.g. ZooKeeper / Etcd token range allocation).
    """
    def __init__(self, batch_size: int = 5000):
        self._batch_size = batch_size
        self._current = 1_000_000_000
        self._max_limit = self._current + batch_size
        self._lock = threading.Lock()

    def next_id(self) -> int:
        with self._lock:
            if self._current >= self._max_limit:
                self._current = self._max_limit
                self._max_limit = self._current + self._batch_size
            assigned_id = self._current
            self._current += 1
            return assigned_id


class UrlMapping:
    def __init__(self, short_code: str, original_url: str, user_id: str, ttl_seconds: Optional[float] = None):
        self.short_code = short_code
        self.original_url = original_url
        self.user_id = user_id
        self.created_at = time.time()
        self.expires_at = (self.created_at + ttl_seconds) if ttl_seconds else None

    def is_expired(self, current_time: float) -> bool:
        return self.expires_at is not None and current_time >= self.expires_at


class AsyncAnalyticsService:
    def __init__(self):
        self._queue: queue.Queue = queue.Queue(maxsize=10000)
        self._total_clicks: Dict[str, int] = {}
        self._referrer_stats: Dict[str, Dict[str, int]] = {}
        self._lock = threading.Lock()
        self._running = True

        self._worker_thread = threading.Thread(target=self._consume, daemon=True)
        self._worker_thread.start()

    def track_click(self, short_code: str, referrer: str) -> None:
        try:
            self._queue.put_nowait((short_code, referrer))
        except queue.Full:
            pass  # Drop oldest or discard under high contention to maintain redirect availability

    def _consume(self) -> None:
        while self._running:
            try:
                short_code, referrer = self._queue.get(timeout=0.1)
                with self._lock:
                    self._total_clicks[short_code] = self._total_clicks.get(short_code, 0) + 1
                    ref_map = self._referrer_stats.setdefault(short_code, {})
                    ref_map[referrer] = ref_map.get(referrer, 0) + 1
                self._queue.task_done()
            except queue.Empty:
                continue

    def get_stats(self, short_code: str) -> Tuple[int, Dict[str, int]]:
        with self._lock:
            clicks = self._total_clicks.get(short_code, 0)
            refs = dict(self._referrer_stats.get(short_code, {}))
            return clicks, refs


class UrlShortenerService:
    def __init__(self, token_gen: AtomicRangeTokenGenerator, analytics: AsyncAnalyticsService):
        self._token_gen = token_gen
        self._analytics = analytics
        self._db: Dict[str, UrlMapping] = {}
        self._cache: Dict[str, UrlMapping] = {}
        self._lock = threading.Lock()

    def shorten_url(self, original_url: str, user_id: str, custom_alias: Optional[str] = None, ttl_seconds: Optional[float] = None) -> str:
        if not original_url:
            raise ValueError("Original URL cannot be empty.")

        with self._lock:
            if custom_alias:
                short_code = custom_alias.strip()
                if short_code in self._db:
                    raise ValueError(f"Custom alias '{short_code}' already exists.")
            else:
                assigned_id = self._token_gen.next_id()
                short_code = Base62Encoder.encode(assigned_id)

            mapping = UrlMapping(short_code, original_url, user_id, ttl_seconds)
            self._db[short_code] = mapping
            self._cache[short_code] = mapping
            return short_code

    def resolve_url(self, short_code: str, referrer: str = "direct") -> Optional[str]:
        # 1. Cache hit
        mapping = self._cache.get(short_code)

        # 2. DB fallback
        if not mapping:
            mapping = self._db.get(short_code)
            if mapping:
                self._cache[short_code] = mapping

        if not mapping:
            return None  # 404

        # 3. Expiration check
        if mapping.is_expired(time.time()):
            return None  # 410 Gone

        # 4. Async non-blocking analytics
        self._analytics.track_click(short_code, referrer)

        return mapping.original_url


# Verification Driver
if __name__ == "__main__":
    print("=== 🚀 PYTHON URL SHORTENER VERIFICATION ===")
    token_gen = AtomicRangeTokenGenerator()
    analytics = AsyncAnalyticsService()
    service = UrlShortenerService(token_gen, analytics)

    # 1. Shorten Standard URL
    url1 = "https://python.org/doc/system-design"
    code1 = service.shorten_url(url1, "alice")
    print(f"Generated Short Code: {code1} -> {url1}")

    # 2. Shorten Custom Alias
    code2 = service.shorten_url("https://sale.com", "bob", custom_alias="flash2026")
    print(f"Custom Short Code: {code2}")

    # 3. Resolve & Track Analytics
    for _ in range(10):
        service.resolve_url(code2, referrer="twitter.com")
    for _ in range(5):
        service.resolve_url(code2, referrer="linkedin.com")

    time.sleep(0.3)  # Allow background worker to process
    total, refs = analytics.get_stats(code2)
    print(f"Stats for {code2}: Total Clicks = {total}, Referrers = {refs}")
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

Once your core design works cleanly, interviewers almost always pivot to adversarial traffic and global-scale growth. The matrix below summarizes the four defenses you should keep at your fingertips, followed by deeper prose explaining why each safeguard matters in production.

### Edge Cases Matrix

| Edge Case | Failure Mode | Defensive Architectural Handling |
| :--- | :--- | :--- |
| **Sequential Link Enumeration** | Competitors guess consecutive IDs (`0000001`, `0000002`) to scrape customer links. | Apply a reversible 64-bit Feistel cipher or bit-interleaving permutation to the numeric counter before Base62 encoding. This preserves strict bijection while generating unpredictable strings. |
| **Cache Penetration Attacks** | Malicious bots query millions of non-existent short codes (`tiny.url/random123`), bypassing cache and overwhelming DB. | 1. **Bloom Filter**: In-memory Bloom Filter containing all generated short codes; if absent, return 404 immediately.<br>2. **Null-Object Caching**: Cache `shortCode -> Null` with a 30-second TTL. |
| **TTL Link Purging at Scale** | Running `DELETE FROM urls WHERE expires_at < NOW()` causes catastrophic database table locks and I/O spikes. | 1. **Lazy Eviction**: If `is_expired(now)` triggers upon resolve, return 410 Gone and queue async tombstone deletion.<br>2. **Engine TTL**: Rely on native database TTL background compaction (e.g. DynamoDB TTL or Redis `EXPIRE`). |
| **HTTP 301 vs. 302 Trade-off** | Choosing HTTP 301 caches links in the browser, preventing server from recording analytics. | Explicitly enforce **HTTP 302 Found** (or 307 Temporary Redirect) with `Cache-Control: private, max-age=0` headers. |

### Why These Defenses Work at Scale
**Preventing sequential enumeration** matters because plain incrementing counters make your catalog trivially predictable: if a competitor sees `tiny.url/0000042`, they can script requests for `0000041` and `0000043` to estimate your daily growth rate or scrape private links. Running the counter through a reversible 64-bit **Feistel cipher** or bit-interleaving scramble before Base62 encoding turns sequential inputs into random-looking strings while preserving a strict one-to-one mapping—no extra database lookup or collision risk required.

**Stopping cache penetration** solves a quieter failure mode. Normal cache-aside designs protect against hot *existing* keys, yet an attacker flooding millions of *non-existent* codes (`tiny.url/zzzzz1`, `tiny.url/zzzzz2`) misses the cache every single time and hammers the database directly. Placing an in-memory **Bloom filter** in front of the cache rejects impossible keys in constant time with zero false negatives; pairing it with short-lived **null-object caching** (caching negative lookups for ~30 seconds) stops repeated probes for the same bogus code from ever hitting storage.

**Handling TTL expiration lazily** keeps cleanup off your critical database locks. A naive cron job running `DELETE FROM urls WHERE expires_at < NOW()` across billions of rows triggers heavy write amplification, replication lag, and table contention. Instead, **lazy eviction** checks `is_expired(now)` when a link is actually requested, immediately returns `HTTP 410 Gone`, and queues a lightweight asynchronous tombstone delete—while native engine TTL compaction (such as DynamoDB TTL or Redis `EXPIRE`) quietly sweeps untouched expired rows in the background.

### Architectural Extensions
1. **Multi-Region Token Allocation (Range Striping)**: Rather than coordinating across oceans on every write, assign each regional cluster a non-overlapping ID stride or dedicated range—for example, Region A allocates from `[1M, 2M]` while Region B allocates from `[2M, 3M]` (or uses modulo striping across regions). Because each region owns disjoint ticket rolls locally, link creation avoids cross-datacenter synchronization entirely while preserving global uniqueness.
2. **Real-Time Click Stream Aggregation**: An in-process `Channel<ClickEvent>` is ideal for a single service instance, but enterprise deployments need durability across restarts and multi-node rollups. Swapping the local channel behind `IAnalyticsService` for **Apache Kafka** or **AWS Kinesis** lets redirect servers publish events durably while stream consumers batch them into a columnar store such as **ClickHouse** or **Apache Pinot** for sub-second analytics sliced by country, device, and referrer.
