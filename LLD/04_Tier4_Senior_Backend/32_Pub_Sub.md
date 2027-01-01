# 32. In-Memory Pub/Sub Message Broker: Bounded Channels, Consumer Groups & Backpressure

> **Problem Scope:** Design a high-performance in-memory Publish/Subscribe (Pub/Sub) message broker (Kafka / RabbitMQ Lite) supporting multiple topics, independent per-subscriber fanout via bounded channels, and configurable slow-consumer backpressure policies—plus a clear extension path to consumer-group load balancing.

> **Everyday Analogy — The Newspaper Printing Press:** Imagine a high-speed printing press feeding multiple separate conveyor belts, one for each subscriber (such as an Email service and an Analytics service). When a fresh newspaper comes off the press, a copy drops onto every belt in parallel. If the Analytics belt jams because its workers are temporarily slow, the press does not halt; it keeps feeding the Email belt at full speed. Because each belt has a fixed length (a bounded buffer), a `DropOldest` policy simply slides the oldest unread paper off the end of the jammed belt to make room for the newest edition, rather than letting papers pile up until they flood the entire building and crash the press.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

### Plain-English Glossary (Decoding the Jargon)
Before diving into contracts and code, it helps to define three terms that interviewers use constantly in messaging discussions:
- **Fanout** means broadcasting a copy of every published message to every independent subscriber on a topic, rather than handing the message to just one reader.
- **Backpressure** is the safety valve a system applies when publishers produce messages faster than a subscriber can process them—deciding whether to slow the publisher down (`Wait`), discard the newest incoming message (`DropNewest`), or evict the oldest unread message (`DropOldest`).
- **Dead Letter Queue (DLQ)** is a side-channel quarantine queue where repeatedly failing messages are parked after exhausting retry attempts, so a single "poison pill" message cannot block the main queue forever.

### Functional Requirements & Scope Clarity
In this guide, we build an in-memory broker that manages named topics, registers independent subscribers, and delivers messages asynchronously through isolated per-subscriber bounded channels. When a publisher posts a message to a topic, the broker performs an `O(1)` enqueue onto each subscriber's private channel so publishing stays fast and predictable.

This core implementation focuses on **per-subscriber fanout**: every registered subscriber receives its own full copy of the topic's message stream. In production brokers like Apache Kafka or RabbitMQ, a **consumer group** extends this exact model by placing multiple competing workers behind a single shared channel (or partitioned offset log) so that each message is processed once per group rather than once per worker. Keeping the two concepts distinct makes it easy to explain both what this in-memory code demonstrates directly and how you would extend it for horizontal load balancing.

We also design the domain contracts to support configurable **bounded buffers** (`DropOldest`, `DropNewest`, and `Wait`) so each subscriber explicitly declares what happens when its queue fills up. Finally, in a full production extension, **message acknowledgment (Ack / Nack)** pairs with retry counters so unacknowledged messages route to a Dead Letter Queue (DLQ) after hitting a maximum retry threshold instead of vanishing silently.

### Non-Functional Requirements
Our primary runtime goal is **zero thread-pool starvation**. If a broker dispatches messages using synchronous `await subscriber.OnMessageAsync()` loops, a single slow database subscriber immediately stalls the publisher and delays every healthy subscriber standing behind it in line. By routing every delivery through non-blocking async channels (`System.Threading.Channels.Channel<T>` in C# and `asyncio.Queue` in Python), publishers hand off work in microseconds and return immediately without holding locks.

Our second critical goal is **memory safety and Out-of-Memory (OOM) prevention**. During traffic spikes or downstream outages, a fast publisher can easily emit tens of thousands of messages per second while a stalled subscriber drains only a handful. An unbounded queue quietly absorbs that entire backlog into RAM until the process hits an OOM crash and takes down healthy services along with it. Enforcing a strict maximum capacity on every subscriber channel guarantees a predictable memory ceiling.

Finally, the broker preserves **FIFO message ordering** within each subscriber channel (and, in a partitioned distributed broker, per topic partition key), ensuring downstream state transitions are never reordered unexpectedly.

---

## 🏛️ Phase 2: Core Domain Contracts

```csharp
public record Message(string Id, string Payload, DateTimeOffset TimestampUtc);

public enum BackpressurePolicy { DropOldest, DropNewest, Wait }

public interface ISubscriber
{
    string Id { get; }
    Task OnMessageAsync(Message message, CancellationToken ct);
}

public interface IMessageBroker : IAsyncDisposable
{
    void CreateTopic(string topicName, int bufferCapacity = 1000, BackpressurePolicy policy = BackpressurePolicy.DropOldest);
    void Subscribe(string topicName, ISubscriber subscriber);
    void Unsubscribe(string topicName, string subscriberId);
    ValueTask PublishAsync(string topicName, Message message);
}
```

---

## 🏛️ Phase 3: Class & Pipeline Modeling

### Asynchronous Pub/Sub Pipeline Architecture
```mermaid
flowchart LR
    subgraph Publishers["Publishers (Producers)"]
        P1["Publisher A"]
        P2["Publisher B"]
    end

    subgraph Topic_Layer["Topic: 'orders'"]
        Router["Topic Dispatcher"]
    end

    subgraph Subscriber_Channels["Isolated Bounded Channels"]
        Ch1["Sub 1 Bounded Channel<br/>(Capacity = 1,000)"]
        Ch2["Sub 2 Bounded Channel<br/>(Capacity = 1,000)"]
    end

    subgraph Consumers["Subscribers (Consumers)"]
        S1["Subscriber 1: EmailService<br/>(Dedicated Background Worker)"]
        S2["Subscriber 2: AnalyticsService<br/>(Dedicated Background Worker)"]
    end

    P1 -->|O(1) TryWrite| Router
    P2 -->|O(1) TryWrite| Router
    Router -->|Fanout Copy| Ch1
    Router -->|Fanout Copy| Ch2
    Ch1 --> S1
    Ch2 --> S2
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class Message {
        +string Id
        +string Payload
        +DateTimeOffset TimestampUtc
    }

    class ISubscriber {
        <<interface>>
        +string Id
        +OnMessageAsync(Message, CancellationToken) Task
    }

    class SubscriptionWorker {
        -Channel~Message~ _channel
        -ISubscriber _subscriber
        -Task _consumerTask
        +Enqueue(Message) bool
        +StopAsync() Task
    }

    class Topic {
        +string Name
        -ConcurrentDictionary~string, SubscriptionWorker~ _subscriptions
        +Subscribe(ISubscriber, int capacity)
        +Unsubscribe(string id)
        +Publish(Message)
    }

    class MessageBroker {
        -ConcurrentDictionary~string, Topic~ _topics
        +CreateTopic(string name)
        +Subscribe(string topic, ISubscriber sub)
        +PublishAsync(string topic, Message msg)
    }

    SubscriptionWorker o-- ISubscriber
    Topic *-- SubscriptionWorker
    MessageBroker *-- Topic
    Topic ..> Message
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

The central design choice in this broker is **isolating every subscriber behind its own bounded `Channel<T>`** instead of awaiting subscribers inside a shared loop. When a topic uses synchronous fanout—calling `await subscriber.OnMessageAsync(msg)` for each subscriber one after another—the entire topic moves at the speed of its slowest member. One slow database subscriber experiencing a five-second network stall blocks the publisher from finishing its call and delays every healthy sibling subscriber waiting behind it. By handing each subscriber a dedicated conveyor belt (its own bounded channel), the topic dispatcher simply calls `TryWrite()` for each subscriber and moves on immediately.

Because each channel has a hard capacity limit, **backpressure decoupling** protects the host process from runaway memory growth. During a traffic spike or downstream outage, a slow subscriber's channel fills up to its configured ceiling without affecting anyone else's belt. Under `DropOldest`, the channel automatically evicts the stalest unread message to make room for fresh telemetry, keeping memory flat and avoiding Out-of-Memory (OOM) crashes. When losing messages is unacceptable, switching that subscriber to `Wait` pushes backpressure upstream—and when horizontal throughput matters more than every worker seeing every event, multiple workers can share a single channel (consumer-group load balancing) instead of each owning a full fanout copy.

To drain those channels concurrently, each subscription spawns a **dedicated background consumer worker** (`Task` in C#, `asyncio.Task` in Python) that continuously awaits new items from its private reader. Wrapping each invocation of `OnMessageAsync` inside a `try/catch` boundary guarantees fault isolation: if the Analytics subscriber throws an unhandled exception, the worker logs the failure and keeps running without crashing the publisher or interrupting the Email subscriber.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Channels;
using System.Threading.Tasks;

namespace PubSubBrokerEngine;

public record Message(string Id, string Payload, DateTimeOffset TimestampUtc);

public enum BackpressurePolicy { DropOldest, DropNewest, Wait }

public interface ISubscriber
{
    string Id { get; }
    Task OnMessageAsync(Message message, CancellationToken ct);
}

// -------------------- Isolated Subscriber Channel Worker --------------------
internal sealed class SubscriptionWorker : IAsyncDisposable
{
    private readonly Channel<Message> _channel;
    private readonly ISubscriber _subscriber;
    private readonly CancellationTokenSource _cts = new();
    private readonly Task _workerTask;

    public string SubscriberId => _subscriber.Id;

    public SubscriptionWorker(
        ISubscriber subscriber,
        int bufferCapacity = 1000,
        BackpressurePolicy policy = BackpressurePolicy.DropOldest)
    {
        _subscriber = subscriber ?? throw new ArgumentNullException(nameof(subscriber));

        var fullMode = policy switch
        {
            BackpressurePolicy.DropNewest => BoundedChannelFullMode.DropWrite,
            BackpressurePolicy.Wait => BoundedChannelFullMode.Wait,
            _ => BoundedChannelFullMode.DropOldest
        };

        var options = new BoundedChannelOptions(bufferCapacity)
        {
            FullMode = fullMode,
            // SingleReader = true lets Channel<T> skip reader-side locking because only this worker's ConsumeLoopAsync reads from it.
            SingleReader = true,
            // SingleWriter = false keeps writes thread-safe because multiple publishers may fan out to the same topic concurrently.
            SingleWriter = false
        };

        _channel = Channel.CreateBounded<Message>(options);
        _workerTask = Task.Run(ConsumeLoopAsync);
    }

    public bool TryEnqueue(Message message) => _channel.Writer.TryWrite(message);

    private async Task ConsumeLoopAsync()
    {
        // WaitToReadAsync returns false only after Writer.Complete() is called AND all queued items are drained.
        while (!_cts.Token.IsCancellationRequested && await _channel.Reader.WaitToReadAsync(_cts.Token))
        {
            while (_channel.Reader.TryRead(out var message))
            {
                try
                {
                    await _subscriber.OnMessageAsync(message, _cts.Token);
                }
                catch (Exception ex)
                {
                    // Isolate subscriber failures so an exception here never crashes the publisher or stops sibling subscribers.
                    Console.Error.WriteLine($"[Subscriber {_subscriber.Id}] Processing error: {ex.Message}");
                }
            }
        }
    }

    public async ValueTask DisposeAsync()
    {
        // Step 1: Close the writer FIRST so no new messages enter the channel and WaitToReadAsync can terminate once empty.
        _channel.Writer.TryComplete();

        // Step 2: Signal cancellation after closing the writer so any stuck OnMessageAsync call can abort cleanly.
        // Note: For strict zero-drop draining on shutdown, await _workerTask with a grace timeout BEFORE calling _cts.Cancel().
        _cts.Cancel();

        try
        {
            // Step 3: Always await the background worker so shutdown waits for resources to unwind cleanly.
            await _workerTask;
        }
        catch (OperationCanceledException) { }
        finally
        {
            _cts.Dispose();
        }
    }
}

// -------------------- Topic Aggregate --------------------
public sealed class Topic : IAsyncDisposable
{
    public string Name { get; }
    private readonly ConcurrentDictionary<string, SubscriptionWorker> _subscriptions = new();
    private readonly int _defaultCapacity;
    private readonly BackpressurePolicy _defaultPolicy;

    public Topic(string name, int defaultCapacity = 1000, BackpressurePolicy defaultPolicy = BackpressurePolicy.DropOldest)
    {
        Name = name ?? throw new ArgumentNullException(nameof(name));
        _defaultCapacity = defaultCapacity;
        _defaultPolicy = defaultPolicy;
    }

    public void Subscribe(ISubscriber subscriber, int? capacity = null, BackpressurePolicy? policy = null)
    {
        var cap = capacity ?? _defaultCapacity;
        var pol = policy ?? _defaultPolicy;
        var worker = new SubscriptionWorker(subscriber, cap, pol);

        if (!_subscriptions.TryAdd(subscriber.Id, worker))
        {
            // Subscriber ID already registered
            worker.DisposeAsync().AsTask().GetAwaiter().GetResult();
            throw new InvalidOperationException($"Subscriber {subscriber.Id} already subscribed to topic {Name}.");
        }
    }

    public async Task UnsubscribeAsync(string subscriberId)
    {
        if (_subscriptions.TryRemove(subscriberId, out var worker))
        {
            await worker.DisposeAsync();
        }
    }

    public void Publish(Message message)
    {
        foreach (var worker in _subscriptions.Values)
        {
            worker.TryEnqueue(message);
        }
    }

    public async ValueTask DisposeAsync()
    {
        foreach (var worker in _subscriptions.Values)
        {
            await worker.DisposeAsync();
        }
        _subscriptions.Clear();
    }
}

// -------------------- Message Broker Orchestrator --------------------
public sealed class MessageBroker : IAsyncDisposable
{
    private readonly ConcurrentDictionary<string, Topic> _topics = new(StringComparer.OrdinalIgnoreCase);

    public void CreateTopic(string topicName, int bufferCapacity = 1000, BackpressurePolicy policy = BackpressurePolicy.DropOldest)
    {
        _topics.GetOrAdd(topicName, name => new Topic(name, bufferCapacity, policy));
    }

    public void Subscribe(string topicName, ISubscriber subscriber, int? capacity = null, BackpressurePolicy? policy = null)
    {
        var topic = _topics.GetOrAdd(topicName, name => new Topic(name));
        topic.Subscribe(subscriber, capacity, policy);
    }

    public async Task UnsubscribeAsync(string topicName, string subscriberId)
    {
        if (_topics.TryGetValue(topicName, out var topic))
        {
            await topic.UnsubscribeAsync(subscriberId);
        }
    }

    public void Publish(string topicName, Message message)
    {
        if (_topics.TryGetValue(topicName, out var topic))
        {
            topic.Publish(message);
        }
    }

    public async ValueTask DisposeAsync()
    {
        foreach (var topic in _topics.Values)
        {
            await topic.DisposeAsync();
        }
        _topics.Clear();
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
import sys
from typing import Dict, List, Optional
import uuid

class BackpressurePolicy(Enum):
    DROP_OLDEST = "DROP_OLDEST"
    DROP_NEWEST = "DROP_NEWEST"

@dataclass(frozen=True)
class Message:
    id: str
    payload: str
    timestamp_utc: datetime

class Subscriber(ABC):
    @property
    @abstractmethod
    def id(self) -> str:
        pass

    @abstractmethod
    async def on_message(self, message: Message) -> None:
        pass

# -------------------- Isolated Subscription Worker --------------------
class SubscriptionWorker:
    def __init__(self, subscriber: Subscriber, capacity: int = 1000, policy: BackpressurePolicy = BackpressurePolicy.DROP_OLDEST):
        self.subscriber = subscriber
        self.capacity = capacity
        self.policy = policy
        # Bounded asyncio.Queue enforces a strict memory ceiling; None acts as a sentinel to stop the worker gracefully.
        self.queue: asyncio.Queue[Optional[Message]] = asyncio.Queue(maxsize=capacity)
        self._is_running = True
        self._task: Optional[asyncio.Task] = None

    def start(self) -> None:
        self._task = asyncio.create_task(self._consume_loop())

    def try_enqueue(self, message: Message) -> bool:
        try:
            # Non-blocking enqueue keeps publishing O(1) and prevents a slow subscriber from stalling the publisher.
            self.queue.put_nowait(message)
            return True
        except asyncio.QueueFull:
            if self.policy == BackpressurePolicy.DROP_OLDEST:
                try:
                    # Slide the oldest unread item off the full belt to make room for fresher data.
                    self.queue.get_nowait()
                    self.queue.put_nowait(message)
                    return True
                except (asyncio.QueueEmpty, asyncio.QueueFull):
                    return False
            return False

    async def _consume_loop(self) -> None:
        # Drain remaining queued messages after _is_running flips to False until the sentinel None is reached.
        while self._is_running or not self.queue.empty():
            msg = await self.queue.get()
            if msg is None:
                break
            try:
                await self.subscriber.on_message(msg)
            except Exception as e:
                # Isolate subscriber failures so one broken handler never interrupts sibling subscribers or the publisher.
                print(f"[Subscriber {self.subscriber.id}] Error: {e}", file=sys.stderr)

    async def stop(self) -> None:
        # Stop accepting new work first, enqueue the sentinel to wake the consumer loop, then await clean drain/exit.
        self._is_running = False
        await self.queue.put(None)
        if self._task:
            await self._task

# -------------------- Topic & Broker --------------------
class Topic:
    def __init__(self, name: str, default_capacity: int = 1000):
        self.name = name
        self.default_capacity = default_capacity
        self._workers: Dict[str, SubscriptionWorker] = {}

    def subscribe(self, subscriber: Subscriber, capacity: Optional[int] = None) -> None:
        cap = capacity or self.default_capacity
        worker = SubscriptionWorker(subscriber, cap)
        worker.start()
        self._workers[subscriber.id] = worker

    async def unsubscribe(self, subscriber_id: str) -> None:
        worker = self._workers.pop(subscriber_id, None)
        if worker:
            await worker.stop()

    def publish(self, message: Message) -> None:
        for worker in self._workers.values():
            worker.try_enqueue(message)

    async def stop_all(self) -> None:
        for worker in self._workers.values():
            await worker.stop()
        self._workers.clear()

class MessageBroker:
    def __init__(self):
        self._topics: Dict[str, Topic] = {}

    def create_topic(self, topic_name: str, capacity: int = 1000) -> None:
        if topic_name not in self._topics:
            self._topics[topic_name] = Topic(topic_name, capacity)

    def subscribe(self, topic_name: str, subscriber: Subscriber, capacity: Optional[int] = None) -> None:
        if topic_name not in self._topics:
            self._topics[topic_name] = Topic(topic_name)
        self._topics[topic_name].subscribe(subscriber, capacity)

    def publish(self, topic_name: str, message: Message) -> None:
        topic = self._topics.get(topic_name)
        if topic:
            topic.publish(message)

    async def stop(self) -> None:
        for topic in self._topics.values():
            await topic.stop_all()
        self._topics.clear()
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Slow Consumer Head-of-Line Blocking** | Slow subscriber processing takes 10s, blocking `Publish()` for all other subscribers. | Dedicated per-subscriber `Channel<Message>`. Publish calls `TryWrite()`, taking `< 1 microsecond` and returning immediately. |
| **Queue Overflow Memory Leak (OOM)** | Fast publisher outputs 100k msg/s; slow subscriber falls behind, consuming gigabytes of RAM. | Enforce strict capacity limit per channel (`BoundedChannelOptions`) with `DropOldest` or backpressure wait. |
| **Subscriber Crash / Throw Exception** | An unhandled exception in Subscriber A crashes the entire publisher thread. | Exception isolation: subscriber execution is wrapped in a try/catch block inside its isolated consumer worker loop. |
| **Process Termination Message Loss** | In-flight messages in channels dropped on graceful shutdown. | In `DisposeAsync()`, complete channel writers and wait for background workers to drain remaining items before exiting. |
| **Scaling to Distributed Cluster** | Multiple server instances require synchronized message bus. | Transition in-memory broker to **Apache Kafka** or **Azure Service Bus** using partition keys for FIFO order. |
