# 13. High-Throughput Async Logger: Chain of Responsibility, Decorator & Bounded Channel Pipeline

> **Problem Scope:** Design a thread-safe, high-throughput in-memory logging framework supporting level-based filtering (Chain of Responsibility), multi-destination routing (Console, File, and Webhook sinks), message formatting decorators (Timestamps, Correlation IDs, and PII Redaction), and lock-free asynchronous batched writing using bounded queues.

### Physical Analogy: The Restaurant Kitchen Ticket Rail

Think of a busy restaurant kitchen during the Friday dinner rush. Waiters represent your application's request threads, and the sizzling stove represents slow disk or network I/O. If a waiter had to walk into the kitchen, stand at the stove, and personally cook every steak before taking the next table's order, the dining room would grind to a halt.

Instead, waiters simply clip an order slip onto a **bounded kitchen ticket rail** in `O(1)` time and immediately return to serving guests. In the back, a dedicated cook pulls a **batch of tickets** off the rail at once and fires them together on the grill. If the rail ever fills up during a massive spike, the restaurant has to enforce a clear policy—just like backpressure in a logger:

- **`DropOldest`:** Slide the stalest ticket off the rail to make room for the newest order (best when fresh telemetry matters most).
- **`DropWrite`:** Turn away the incoming ticket so older orders already on the rail remain intact (best when preserving the start of an outage is critical).
- **`Wait`:** Ask the waiter to pause briefly at the pass until the cook frees a slot (best for audit logs where zero loss is mandatory and latency can bend).

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Before writing a single line of code, lock down both the user-facing capabilities and the operational guarantees that keep the logger safe under production load.

### Functional Requirements

The framework needs to model standard hierarchical log levels (`DEBUG < INFO < WARN < ERROR < FATAL`) so callers can emit structured events at the right severity without scattering conditional checks across business logic. Each output destination—such as the console, a rolling file, or a remote alert webhook—must be able to define its own minimum threshold. That way, verbose `DEBUG` or `INFO` noise stays on the console or out of disk entirely, while `WARN` messages persist to disk and `FATAL` incidents trigger immediate alerts.

Formatting should be decoupled from log capture through composable decorators. Rather than forcing callers to manually concatenate UTC timestamps, thread IDs, correlation IDs, or redaction logic into every log string, the pipeline enriches and sanitizes a structured `LogMessage` right before emission. Finally, the logger must support graceful shutdown: when the application stops, it should stop accepting new writes and flush every already-queued entry before exiting so valuable diagnostic context is not silently lost.

### Non-Functional Requirements

The single most important operational rule is that **application request threads must never block on physical disk or network I/O**. A single disk fsync or stalled HTTP call can take tens to hundreds of milliseconds; if thousands of concurrent web requests contend on a shared file lock while waiting for that I/O, the entire thread pool starves, tail latency explodes, and healthy endpoints begin timing out. Every `Log(...)` call on the hot path must therefore finish as a fast, `O(1)` in-memory append.

To protect the process from running out of memory during a traffic spike or sink outage, the in-memory queue must be strictly bounded (for example, `10,000` entries) and paired with an explicit backpressure policy (`DropOldest`, `DropWrite`, or `Wait`). On the consumer side, **batching trades a tiny, controlled amount of visibility latency for dramatically higher sequential I/O throughput**. Instead of waking up the OS kernel and flushing to disk once per log line, the background worker collects up to `100` messages or waits up to `200ms`, then writes the entire batch in one sequential operation.

---

## 🏛️ Phase 2: Core Domain Contracts

Keeping the core contracts small and immutable separates hot-path producers from slow-path sinks and formatters. Callers depend only on `ILogger`, which keeps application code decoupled from channel internals and makes unit testing straightforward.

```csharp
public enum LogLevel { Debug = 1, Info = 2, Warn = 3, Error = 4, Fatal = 5 }

public enum BackpressureMode { DropOldest, DropWrite, Wait }

public record LogMessage(
    LogLevel Level,
    string Message,
    DateTime TimestampUtc,
    string CorrelationId,
    int ThreadId
);

public interface ILogFormatter
{
    string Format(LogMessage message);
}

public interface ILogSink
{
    LogLevel MinimumLevel { get; }
    Task EmitBatchAsync(IReadOnlyList<LogMessage> messages, CancellationToken ct);
}

public interface ILogger
{
    void Log(LogLevel level, string message, string? correlationId = null);
}
```

---

## 🏛️ Phase 3: Class & Pipeline Modeling

### High-Throughput Producer-Consumer Architecture

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 16}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart LR
    subgraph Producers["⚡ Producer Threads"]
        T1["🧵 Thread 1"]
        T2["🧵 Thread 2"]
        T3["🧵 Thread 3"]
    end

    subgraph Pipeline["📦 Bounded Queue"]
        Channel["Channel / Queue<br/>Cap: 10,000"]
    end

    subgraph Consumer["⚙️ Background Worker"]
        Worker["Batch Reader<br/>100 items or 200ms"]
    end

    subgraph Sinks["🎯 Output Sinks"]
        S1["Console (&gt;= Info)"]
        S2["File (&gt;= Warn)"]
        S3["Webhook (== Fatal)"]
    end

    T1 -->|"O(1) Enqueue"| Channel
    T2 -->|"O(1) Enqueue"| Channel
    T3 -->|"O(1) Enqueue"| Channel
    Channel --> Worker
    Worker -->|"Batch Emit"| S1
    Worker -->|"Batch Emit"| S2
    Worker -->|"Batch Emit"| S3

    style Channel fill:#e1f5fe,stroke:#0288d1,color:#01579b
    style Worker fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S2 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style S3 fill:#ffebee,stroke:#c62828,color:#b71c1c
```

### Domain Class Diagram

```mermaid
classDiagram
    class ILogger {
        <<interface>>
        +Log(LogLevel, string, string) void
    }

    class ILogFormatter {
        <<interface>>
        +Format(LogMessage) string
    }

    class PlainTextFormatter {
        +Format(LogMessage) string
    }

    class RedactingFormatter {
        -ILogFormatter _inner
        +Format(LogMessage) string
    }

    class ILogSink {
        <<interface>>
        +LogLevel MinimumLevel
        +EmitBatchAsync(IReadOnlyList~LogMessage~, CancellationToken) Task
    }

    class ConsoleSink {
        -ILogFormatter _formatter
        +EmitBatchAsync(IReadOnlyList~LogMessage~, CancellationToken) Task
    }

    class FileSink {
        -string _filePath
        -ILogFormatter _formatter
        +EmitBatchAsync(IReadOnlyList~LogMessage~, CancellationToken) Task
    }

    class AsyncLogEngine {
        -Channel~LogMessage~ _channel
        -IReadOnlyList~ILogSink~ _sinks
        -Task _consumerTask
        +Log(LogLevel, string, string) void
        +StopAsync() Task
        +DisposeAsync() ValueTask
    }

    ILogger <|.. AsyncLogEngine
    ILogFormatter <|.. PlainTextFormatter
    ILogFormatter <|.. RedactingFormatter
    RedactingFormatter o-- ILogFormatter
    ILogSink <|.. ConsoleSink
    ILogSink <|.. FileSink
    ConsoleSink --> ILogFormatter
    FileSink --> ILogFormatter
    AsyncLogEngine o-- ILogSink
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

The engine is built around three complementary patterns that each isolate a single concern so the codebase stays easy to evolve under changing requirements.

First, **Producer-Consumer over a bounded queue** replaces the naive `lock (fileLock)` design with a lock-free or finely synchronized handoff buffer (`System.Threading.Channels` in C# and `queue.Queue` in Python). Request threads drop an immutable `LogMessage` into memory and leave immediately, while a single dedicated background consumer owns all downstream I/O. Setting `SingleReader = true` on the .NET channel eliminates unnecessary reader-side synchronization overhead, and bounding the capacity guarantees that a sudden traffic burst cannot balloon heap memory into an out-of-memory crash.

Second, a **Chain of Responsibility across `ILogSink` implementations** keeps routing flexible and open for extension. When the background worker finishes collecting a batch, it dispatches that same batch to every registered sink in order. Each sink independently checks whether a message meets its `MinimumLevel` and isolates its own exceptions so a failing network sink never tears down local console or file logging. Adding a new destination like OpenTelemetry or Datadog requires only a new `ILogSink` implementation with zero changes to the engine loop.

Third, the **Decorator Pattern on `ILogFormatter`** keeps cross-cutting string transformations clean and composable. Rather than embedding timestamp formatting, newline sanitization, or credit-card redaction directly inside every sink, a `RedactingFormatter` wraps a `PlainTextFormatter` (or JSON formatter) and transforms the output string on the way out. Finally, **graceful shutdown via `StopAsync()`** closes the writer side of the channel first so no new items can enter, then awaits the background consumer task as it drains every remaining buffered message and flushes the final partial batch before the process exits.

> **45-Minute Interview Talk Track (Defending Backpressure & `StopAsync()` Drain):**
> "In a live service, logging must never take down the request path it is meant to observe. That is why I bound the in-memory channel and choose an explicit backpressure mode based on the workload: for high-volume operational telemetry, I default to `DropOldest` so request threads stay strictly non-blocking and operators always see the freshest failure signals; for compliance or billing audit trails where losing a single entry is unacceptable, I switch to `Wait` (or a dedicated durable queue) and size the buffer to absorb short spikes. On shutdown, I never cancel the reader token immediately because that risks throwing away the final in-flight batch. Instead, `StopAsync()` marks the writer as complete and awaits the consumer task until the buffer is completely empty, which gives us deterministic, zero-loss draining during rolling deployments and container restarts."

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Both implementations below are complete, runnable, and aligned with the same contracts: level filtering, composable redaction formatting, configurable backpressure (`DropOldest`, `DropWrite`, `Wait`), batched flushing, and deterministic graceful drain on shutdown.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Channels;
using System.Threading.Tasks;

namespace HighThroughputLogging;

public enum LogLevel { Debug = 1, Info = 2, Warn = 3, Error = 4, Fatal = 5 }

public enum BackpressureMode
{
    DropOldest, // Evicts oldest queued entry so fresh logs survive and producers never block.
    DropWrite,  // Drops the incoming entry when full, preserving earlier logs without blocking.
    Wait        // Applies backpressure to producers until the consumer frees capacity.
}

public record LogMessage(
    LogLevel Level,
    string Message,
    DateTime TimestampUtc,
    string CorrelationId,
    int ThreadId
);

// -------------------- Formatters (Decorator Pattern) --------------------
public interface ILogFormatter
{
    string Format(LogMessage message);
}

public class PlainTextFormatter : ILogFormatter
{
    public string Format(LogMessage message)
    {
        // Escape CR/LF to mitigate log injection attacks (CWE-117).
        var safeMessage = message.Message
            .Replace("\r", "\\r", StringComparison.Ordinal)
            .Replace("\n", "\\n", StringComparison.Ordinal);

        return $"[{message.TimestampUtc:yyyy-MM-dd HH:mm:ss.fff}] " +
               $"[{message.Level}] [TID:{message.ThreadId}] [{message.CorrelationId}] {safeMessage}";
    }
}

public class RedactingFormatter : ILogFormatter
{
    private static readonly Regex CardPattern = new(@"\b\d{4}-\d{4}-\d{4}-\d{4}\b", RegexOptions.Compiled);
    private readonly ILogFormatter _inner;

    public RedactingFormatter(ILogFormatter inner)
    {
        _inner = inner ?? throw new ArgumentNullException(nameof(inner));
    }

    public string Format(LogMessage message)
    {
        // Decorate the inner formatted line so redaction works with any formatter.
        var formatted = _inner.Format(message);
        return CardPattern.Replace(formatted, "[REDACTED]");
    }
}

// -------------------- Sinks (Chain of Responsibility) --------------------
public interface ILogSink
{
    LogLevel MinimumLevel { get; }
    Task EmitBatchAsync(IReadOnlyList<LogMessage> messages, CancellationToken ct);
}

public class ConsoleSink : ILogSink
{
    private readonly ILogFormatter _formatter;
    public LogLevel MinimumLevel { get; }

    public ConsoleSink(LogLevel minimumLevel = LogLevel.Info, ILogFormatter? formatter = null)
    {
        MinimumLevel = minimumLevel;
        _formatter = formatter ?? new RedactingFormatter(new PlainTextFormatter());
    }

    public Task EmitBatchAsync(IReadOnlyList<LogMessage> messages, CancellationToken ct)
    {
        // Safe without a console lock because AsyncLogEngine uses a single background reader.
        foreach (var msg in messages.Where(m => m.Level >= MinimumLevel))
        {
            Console.ForegroundColor = msg.Level switch
            {
                LogLevel.Error or LogLevel.Fatal => ConsoleColor.Red,
                LogLevel.Warn => ConsoleColor.Yellow,
                LogLevel.Info => ConsoleColor.White,
                _ => ConsoleColor.Gray
            };

            Console.WriteLine(_formatter.Format(msg));
            Console.ResetColor();
        }
        return Task.CompletedTask;
    }
}

public class FileSink : ILogSink
{
    private readonly string _filePath;
    private readonly ILogFormatter _formatter;
    public LogLevel MinimumLevel { get; }

    public FileSink(string filePath, LogLevel minimumLevel = LogLevel.Warn, ILogFormatter? formatter = null)
    {
        _filePath = filePath ?? throw new ArgumentNullException(nameof(filePath));
        MinimumLevel = minimumLevel;
        _formatter = formatter ?? new RedactingFormatter(new PlainTextFormatter());
    }

    public async Task EmitBatchAsync(IReadOnlyList<LogMessage> messages, CancellationToken ct)
    {
        var filtered = messages.Where(m => m.Level >= MinimumLevel).ToList();
        if (filtered.Count == 0) return;

        var sb = new StringBuilder(filtered.Count * 128);
        foreach (var msg in filtered)
        {
            sb.AppendLine(_formatter.Format(msg));
        }

        // In ultra-high-volume production systems, keep a persistent StreamWriter open
        // and rotate files by size/date instead of reopening on every batch.
        await File.AppendAllTextAsync(_filePath, sb.ToString(), Encoding.UTF8, ct);
    }
}

// -------------------- High-Throughput Async Log Engine --------------------
public interface ILogger
{
    void Log(LogLevel level, string message, string? correlationId = null);
}

public sealed class AsyncLogEngine : ILogger, IAsyncDisposable
{
    private readonly Channel<LogMessage> _channel;
    private readonly IReadOnlyList<ILogSink> _sinks;
    private readonly BackpressureMode _backpressureMode;
    private readonly Task _consumerTask;
    private readonly int _batchSize;
    private readonly TimeSpan _flushInterval;
    private int _stopped;

    public AsyncLogEngine(
        IEnumerable<ILogSink> sinks,
        int bufferCapacity = 10_000,
        int batchSize = 100,
        TimeSpan? flushInterval = null,
        BackpressureMode backpressureMode = BackpressureMode.DropOldest)
    {
        if (bufferCapacity <= 0) throw new ArgumentOutOfRangeException(nameof(bufferCapacity));
        if (batchSize <= 0) throw new ArgumentOutOfRangeException(nameof(batchSize));

        _sinks = sinks.ToList();
        _batchSize = batchSize;
        _flushInterval = flushInterval ?? TimeSpan.FromMilliseconds(200);
        _backpressureMode = backpressureMode;

        var fullMode = backpressureMode switch
        {
            // DropOldest: best for live telemetry where recent failures matter most.
            BackpressureMode.DropOldest => BoundedChannelFullMode.DropOldest,
            // DropWrite: preserves earlier incident context while keeping hot paths non-blocking.
            BackpressureMode.DropWrite => BoundedChannelFullMode.DropWrite,
            // Wait: enforces zero loss by slowing producers when the channel hits capacity.
            BackpressureMode.Wait => BoundedChannelFullMode.Wait,
            _ => throw new ArgumentOutOfRangeException(nameof(backpressureMode))
        };

        var options = new BoundedChannelOptions(bufferCapacity)
        {
            FullMode = fullMode,
            SingleReader = true,  // Enables lock-free consumer optimizations inside Channel<T>.
            SingleWriter = false  // Multiple application request threads write concurrently.
        };

        _channel = Channel.CreateBounded<LogMessage>(options);
        _consumerTask = Task.Run(ProcessQueueAsync);
    }

    public void Log(LogLevel level, string message, string? correlationId = null)
    {
        // Fast-path rejection once shutdown has begun so callers never enqueue into a closed pipe.
        if (Volatile.Read(ref _stopped) == 1) return;

        var logMessage = new LogMessage(
            Level: level,
            Message: message,
            TimestampUtc: DateTime.UtcNow,
            CorrelationId: correlationId ?? "N/A",
            ThreadId: Environment.CurrentManagedThreadId
        );

        if (_backpressureMode == BackpressureMode.Wait)
        {
            // Wait mode blocks until space frees up (or the channel completes during shutdown).
            if (!_channel.Writer.TryWrite(logMessage))
            {
                _channel.Writer.WriteAsync(logMessage).AsTask().GetAwaiter().GetResult();
            }
            return;
        }

        // DropOldest and DropWrite are strictly O(1) non-blocking memory writes.
        _channel.Writer.TryWrite(logMessage);
    }

    private async Task ProcessQueueAsync()
    {
        var batch = new List<LogMessage>(_batchSize);

        // Keep running until the writer is completed AND every buffered message has been drained.
        while (true)
        {
            bool channelCompleted = false;

            try
            {
                using var timeoutCts = new CancellationTokenSource(_flushInterval);

                // Drain immediately available items up to batchSize without allocating extra tasks.
                while (batch.Count < _batchSize)
                {
                    if (!await _channel.Reader.WaitToReadAsync(timeoutCts.Token))
                    {
                        // Returns false only when Writer.Complete() was called and the queue is empty.
                        channelCompleted = true;
                        break;
                    }

                    while (batch.Count < _batchSize && _channel.Reader.TryRead(out var item))
                    {
                        batch.Add(item);
                    }
                }
            }
            catch (OperationCanceledException)
            {
                // Flush interval elapsed: emit whatever partial batch was gathered so far.
            }
            catch (Exception ex)
            {
                Console.Error.WriteLine($"[AsyncLogEngine] Consumer read exception: {ex.Message}");
            }

            if (batch.Count > 0)
            {
                await DispatchBatchAsync(batch);
                batch.Clear();
            }

            if (channelCompleted)
            {
                break;
            }
        }
    }

    private async Task DispatchBatchAsync(IReadOnlyList<LogMessage> batch)
    {
        foreach (var sink in _sinks)
        {
            try
            {
                await sink.EmitBatchAsync(batch, CancellationToken.None);
            }
            catch (Exception ex)
            {
                // Isolate sink failures so a broken webhook never starves console or file logs.
                Console.Error.WriteLine($"[AsyncLogEngine] Sink {sink.GetType().Name} failed: {ex.Message}");
            }
        }
    }

    public async Task StopAsync()
    {
        // Idempotent guard makes calling StopAsync() followed by DisposeAsync() safe.
        if (Interlocked.Exchange(ref _stopped, 1) == 1)
        {
            await _consumerTask;
            return;
        }

        // Complete the writer WITHOUT cancelling the reader so every queued message drains cleanly.
        _channel.Writer.TryComplete();
        await _consumerTask;
    }

    public async ValueTask DisposeAsync()
    {
        await StopAsync();
    }
}
```

---

### Python (3.11+) Secondary Implementation

Using `queue.Queue` and a dedicated `threading.Thread` gives synchronous Python web apps (Flask, Django, FastAPI sync endpoints, and CLI workers) true non-blocking logging without requiring an active `asyncio` event loop on every caller thread.

```python
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum, IntEnum
import queue
import re
import sys
import threading
import time
from typing import List, Optional


class LogLevel(IntEnum):
    DEBUG = 1
    INFO = 2
    WARN = 3
    ERROR = 4
    FATAL = 5


class BackpressureMode(Enum):
    DROP_OLDEST = "drop_oldest"  # Evicts oldest entry so recent logs survive without blocking.
    DROP_WRITE = "drop_write"    # Drops incoming entry when full, preserving earlier logs.
    WAIT = "wait"                # Blocks producer until consumer frees a slot (zero loss).


@dataclass(frozen=True)
class LogMessage:
    level: LogLevel
    message: str
    timestamp_utc: datetime
    correlation_id: str
    thread_id: int


# -------------------- Formatters (Decorator Pattern) --------------------
class LogFormatter(ABC):
    @abstractmethod
    def format(self, message: LogMessage) -> str:
        pass


class PlainTextFormatter(LogFormatter):
    def format(self, message: LogMessage) -> str:
        # Escape control characters to prevent log injection (CWE-117).
        safe_msg = message.message.replace("\r", "\\r").replace("\n", "\\n")
        ts = message.timestamp_utc.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        return f"[{ts}] [{message.level.name}] [TID:{message.thread_id}] [{message.correlation_id}] {safe_msg}"


class RedactingFormatter(LogFormatter):
    _CARD_PATTERN = re.compile(r"\b\d{4}-\d{4}-\d{4}-\d{4}\b")

    def __init__(self, inner: LogFormatter) -> None:
        self._inner = inner

    def format(self, message: LogMessage) -> str:
        return self._CARD_PATTERN.sub("[REDACTED]", self._inner.format(message))


# -------------------- Sinks (Chain of Responsibility) --------------------
class LogSink(ABC):
    def __init__(self, minimum_level: LogLevel) -> None:
        self.minimum_level = minimum_level

    @abstractmethod
    def emit_batch(self, messages: List[LogMessage]) -> None:
        pass


class ConsoleSink(LogSink):
    def __init__(
        self,
        minimum_level: LogLevel = LogLevel.INFO,
        formatter: Optional[LogFormatter] = None,
    ) -> None:
        super().__init__(minimum_level)
        self._formatter = formatter or RedactingFormatter(PlainTextFormatter())

    def emit_batch(self, messages: List[LogMessage]) -> None:
        for msg in messages:
            if msg.level >= self.minimum_level:
                print(self._formatter.format(msg))


class FileSink(LogSink):
    def __init__(
        self,
        file_path: str,
        minimum_level: LogLevel = LogLevel.WARN,
        formatter: Optional[LogFormatter] = None,
    ) -> None:
        super().__init__(minimum_level)
        self.file_path = file_path
        self._formatter = formatter or RedactingFormatter(PlainTextFormatter())

    def emit_batch(self, messages: List[LogMessage]) -> None:
        lines = [
            self._formatter.format(msg) + "\n"
            for msg in messages
            if msg.level >= self.minimum_level
        ]
        if not lines:
            return

        # Writing the entire batch in one call amortizes syscall and file-open overhead.
        with open(self.file_path, "a", encoding="utf-8") as f:
            f.writelines(lines)


# -------------------- Thread-Safe Bounded Queue Log Engine --------------------
class AsyncLogEngine:
    def __init__(
        self,
        sinks: List[LogSink],
        buffer_capacity: int = 10_000,
        batch_size: int = 100,
        flush_interval_sec: float = 0.2,
        backpressure_mode: BackpressureMode = BackpressureMode.DROP_OLDEST,
    ) -> None:
        if buffer_capacity <= 0:
            raise ValueError("buffer_capacity must be positive")
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")

        self.sinks = list(sinks)
        self.batch_size = batch_size
        self.flush_interval_sec = flush_interval_sec
        self.backpressure_mode = backpressure_mode
        self._queue: queue.Queue[LogMessage] = queue.Queue(maxsize=buffer_capacity)
        self._stop_event = threading.Event()
        self._state_lock = threading.Lock()
        self._stopped = False
        self._worker = threading.Thread(target=self._process_queue, name="async-log-worker", daemon=False)
        self._worker.start()

    def log(self, level: LogLevel, message: str, correlation_id: Optional[str] = None) -> None:
        if self._stopped:
            return

        msg = LogMessage(
            level=level,
            message=message,
            timestamp_utc=datetime.now(timezone.utc),
            correlation_id=correlation_id or "N/A",
            thread_id=threading.get_native_id(),
        )

        if self.backpressure_mode == BackpressureMode.WAIT:
            # Blocks the calling thread until the background worker frees a slot.
            self._queue.put(msg, block=True)
            return

        try:
            self._queue.put_nowait(msg)
        except queue.Full:
            if self.backpressure_mode == BackpressureMode.DROP_WRITE:
                # Preserve existing queued messages and discard the newest entry.
                return

            # DROP_OLDEST: evict one stale entry, then retry without blocking.
            try:
                self._queue.get_nowait()
            except queue.Empty:
                pass
            try:
                self._queue.put_nowait(msg)
            except queue.Full:
                pass

    def _process_queue(self) -> None:
        batch: List[LogMessage] = []

        # Keep looping until stop() is requested AND the queue is completely drained.
        while not self._stop_event.is_set() or not self._queue.empty():
            deadline = time.monotonic() + self.flush_interval_sec

            while len(batch) < self.batch_size:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break

                try:
                    # Wait only briefly during shutdown so remaining items flush immediately.
                    wait_timeout = 0.05 if self._stop_event.is_set() else remaining
                    item = self._queue.get(timeout=wait_timeout)
                    batch.append(item)

                    # Greedily pull any immediately available items into the same batch.
                    while len(batch) < self.batch_size:
                        try:
                            batch.append(self._queue.get_nowait())
                        except queue.Empty:
                            break
                except queue.Empty:
                    if self._stop_event.is_set():
                        break

            if batch:
                self._dispatch_batch(batch)
                batch.clear()

    def _dispatch_batch(self, batch: List[LogMessage]) -> None:
        for sink in self.sinks:
            try:
                sink.emit_batch(batch)
            except Exception as exc:
                # Isolate sink failures so one broken destination cannot stall the rest.
                print(f"[AsyncLogEngine] Sink {type(sink).__name__} failed: {exc}", file=sys.stderr)

    def stop(self) -> None:
        with self._state_lock:
            if self._stopped:
                return
            self._stopped = True
            self._stop_event.set()

        # Block until the background worker drains every queued entry and exits cleanly.
        self._worker.join()
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

A strong senior answer goes beyond the happy path and anticipates how the logger behaves when infrastructure misbehaves or requirements expand. The table below captures the five highest-signal failure modes interviewers probe during follow-ups.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Sudden Process Crash (OOM/SIGKILL)** | Buffered logs in memory are lost without reaching disk. | For mission-critical `FATAL` entries, bypass the buffer with a direct synchronous write alongside normal async queueing. |
| **Network Sink Outage (Splunk / Datadog)** | HTTP timeouts block the shared background worker, starving File and Console sinks. | Wrap remote sinks in a Circuit Breaker (such as Polly v8 in C#) and isolate slow destinations behind their own per-sink channels. |
| **Log Injection Attacks (CWE-117)** | Malicious user input contains `\r\n[ERROR] Fake Log Entry`. | Escape control characters (`\r`, `\n`) inside `PlainTextFormatter` so user data can never forge a new log line. |
| **Unbounded Queue Memory Leak** | Traffic spikes push millions of entries into RAM and trigger an OOM kill. | Enforce strict capacity limits (`BoundedChannelOptions` or `queue.Queue(maxsize=...)`) with `DropOldest`, `DropWrite`, or sampling. |
| **Sensitive Data Exposure (PII / PCI)** | Passwords or credit card numbers end up written in cleartext. | Wrap formatters with `RedactingFormatter` to mask sensitive patterns (`4111-1111-1111-1111 -> [REDACTED]`) before any sink emits bytes. |
