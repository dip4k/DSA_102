# 33. In-Memory Transactional Key-Value Store (Redis / DynamoDB Lite)

> **Problem Scope:** Design an in-memory transactional key-value store (Atlassian / Stripe / Redis Lite) supporting fundamental CRUD (`Set`, `Get`, `Delete`), arbitrary nested transaction scopes (`Begin`, `Commit`, `Rollback`), tombstone deletion markers, and `O(1)` delta-state stack layering without deep-cloning global storage.

### Intuitive Mental Model: Stacked Acetate Sheets Over a Ledger Book

Imagine a permanent, ink-written **ledger book** sitting on your desk. That book is your committed global store—every entry written on its pages is durable and visible to everyone. Now suppose you want to make a batch of speculative edits without ruining the ledger. Instead of photocopying the entire thousand-page book every time you start a transaction (which wastes enormous time and paper), you lay a **transparent acetate sheet** on top of the book and write only your changes on it with a dry-erase marker.

When you open a **nested transaction**, you simply drop another blank acetate sheet right on top of the stack. If you look up a key, you peek straight down through the stack from the topmost sheet to the ledger book and stop at the very first entry you see. That way, newer edits naturally shadow older ones without overwriting them.

Deleting a key inside a transaction presents a subtle trap: if you just erase the key from the top acetate sheet, looking down through the stack will reveal the old value sitting underneath on a lower sheet or in the ledger book. To prevent that ghost value from peeking through, you place a **red "X" sticker** (a **tombstone** represented by `null` in C# or `None` in Python) on the top sheet. The moment a lookup sees the red "X", it stops immediately and reports that the key does not exist. Rolling back simply lifts the top sheet off the stack and throws it away, leaving every earlier sheet and the ledger book completely untouched.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

In a live senior interview, start by pinning down the exact contract of the store and its transaction semantics before writing a single line of code. Think carefully about how nested scopes behave when someone reads, deletes, rolls back, or commits, because subtle differences here are where interviewers probe deepest.

### Functional Requirements
- **Basic Key-Value CRUD:** The store must support `Set(key, value)` to insert or overwrite a string pair, `Get(key)` to return the current value (or `null` / `None` if absent), and `Delete(key)` to remove a key. Keys must be non-empty, and callers should not be allowed to pass `null` / `None` as a regular value because that sentinel is reserved internally for deletion markers.
- **Nested Transaction Management:** Callers need `Begin()` to open a new nested transaction scope, `Rollback()` to abort and discard only the most recently opened scope while restoring the prior state, and `Commit()` to finalize changes.
- **Commit Semantics (Confirm With Your Interviewer!):** In this design, `Commit()` **flattens all active nested scopes** in chronological order into the permanent global store and clears the stack—matching classic Redis `MULTI`/`EXEC` all-or-nothing durability semantics. However, some Atlassian and Stripe interviewers explicitly ask for **savepoint-style single-level commit**, where `Commit()` merges only the innermost scope into its parent scope so the outer transaction can still roll back later. Always clarify which contract the interviewer expects before coding.
- **Transaction Visibility & Isolation:** Changes written inside an active transaction must be immediately visible to subsequent reads inside that same scope and any deeper child scopes, while remaining invisible in the permanent global store until committed.

### Non-Functional Requirements
- **Performance & Memory Bounds:** `Begin()` must run in strictly `O(1)` time and `O(1)` memory, which rules out copying the entire dictionary on every transaction start. `Set(key, value)` and `Delete(key)` run in `O(1)` hash-table time, `Rollback()` runs in `O(1)` by popping the top scope, `Get(key)` runs in `O(D)` where `D` is the current nesting depth (effectively `O(1)` for shallow nesting like `D <= 5`), and `Commit()` runs in `O(M)` where `M` is the total number of distinct key-entry updates across the active scopes.
- **Thread Safety:** Because multiple threads could read or mutate the single-node store concurrently, access to the transaction stack and global dictionary must be synchronized with a lock so state transitions never interleave or corrupt memory.
- **Explicit Error Handling:** Invoking `Commit()` or `Rollback()` when no transaction is open must fail fast with a clear domain exception (`InvalidOperationException` in C# and `ValueError` in Python) rather than silently doing nothing or throwing a confusing empty-stack error.

---

## 🏛️ Phase 2: Core Domain Contracts

Keeping the public contract lean makes the store easy to test, mock, and swap behind a thread-safe or persistent implementation later. The `ITransactionalKeyValueStore` interface exposes only the six operations and one state inspection property needed by callers, keeping internal details like delta dictionaries and tombstone markers completely hidden.

```csharp
namespace KeyValueStoreEngine;

/// <summary>
/// Public contract for an in-memory key-value store supporting nested transactions.
/// Implemented by TransactionalKeyValueStore in Phase 5.
/// </summary>
public interface ITransactionalKeyValueStore
{
    bool IsInTransaction { get; }
    void Set(string key, string value);
    string? Get(string key);
    void Delete(string key);
    void Begin();
    void Commit();
    void Rollback();
}
```

> [!NOTE]
> The single source of truth for `ITransactionalKeyValueStore` lives right here in Phase 2. Phase 5 focuses purely on the concrete C# and Python implementations so the contract is never duplicated across sections.

---

## 🏛️ Phase 3: Class & State Modeling

To visualize how reads resolve across layers without copying data, picture the transaction stack sitting directly above the committed global dictionary. Every lookup starts at the newest scope on top and walks downward until it hits either a real value, a tombstone marker, or the global store.

### Transaction Stack Layering Architecture

```mermaid
flowchart TD
    L2["📄 Scope Level 2 (Innermost)<br/>{ a: '30', b: '50' }"]
    L1["📄 Scope Level 1 (Outer)<br/>{ a: '20', c: null (Tombstone) }"]
    G["📘 Global Store (Committed)<br/>{ a: '10', c: 'hello', d: 'world' }"]

    Q1["🔍 Get('a')"] -->|1. Hit L2| R1["✅ Returns '30'"]
    Q2["🔍 Get('c')"] -->|1. Miss L2, Hit L1| R2["🛑 Tombstone -> Returns null"]
    Q3["🔍 Get('d')"] -->|1. Miss L2 & L1, Hit Global| R3["✅ Returns 'world'"]

    L2 --> L1
    L1 --> G

    style L2 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style L1 fill:#fff8e1,stroke:#f9a825,color:#e65100
    style G fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R1 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style R2 fill:#ffebee,stroke:#c62828,color:#b71c1c
    style R3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
```

### Domain Class Diagram

The class structure intentionally stays minimal: one interface contract and one concrete store owning the base dictionary, the stack of delta dictionaries, and a synchronization lock.

```mermaid
classDiagram
    direction TB

    class ITransactionalKeyValueStore {
        <<interface>>
        +IsInTransaction bool
        +Set(string key, string value)
        +Get(string key) string
        +Delete(string key)
        +Begin()
        +Commit()
        +Rollback()
    }

    class TransactionalKeyValueStore {
        -Dictionary~string, string~ _globalStore
        -Stack~Dictionary~string, string?~~ _transactionStack
        -object _syncLock
        +IsInTransaction bool
        +Set(string, string)
        +Get(string) string
        +Delete(string)
        +Begin()
        +Commit()
        +Rollback()
    }

    ITransactionalKeyValueStore <|.. TransactionalKeyValueStore
```

---

## 🏛️ Phase 4: Patterns & Algorithmic Strategy

A great way to explain your design in an interview is to walk from the naive idea to the optimal one so the interviewer sees *why* each data structure exists.

1. **Why Delta-State Layering Beats Deep Cloning (Memento as Hash Maps):**
   The most intuitive naive approach is to deep-clone the entire global dictionary every time `Begin()` is called and push that snapshot onto a stack. That works functionally, but if the store holds 1,000,000 keys and a transaction only updates two of them, you just burned `O(N)` CPU time and `O(N)` RAM copying 999,998 untouched entries. Delta-state layering solves this by pushing an empty dictionary onto `_transactionStack` and recording only the keys actually mutated inside that scope. `Begin()` drops immediately to `O(1)` time and `O(1)` space, and `Rollback()` becomes a single `O(1)` stack pop that completely isolates every nested scope from the layers below it.

2. **Why `null` / `None` Tombstones Prevent Stale Fallback Reads:**
   Suppose `"c"` exists in the global store with the value `"hello"`. Inside a transaction, a caller executes `Delete("c")`. If we simply called `Remove("c")` on the top delta dictionary, the key `"c"` would disappear from that sheet—and the very next `Get("c")` would miss the top sheet, fall through to the global store, and mistakenly resurrect `"hello"`! By writing a `null` (or `None`) tombstone marker into the top delta dictionary, `TryGetValue` / `in` detects that the key *was* explicitly touched in this scope, immediately terminates the downward search, and returns `null` / `None`.

3. **Why Rollback Isolates Nested Scopes Naturally:**
   Each scope dictionary captures only changes made after its own `Begin()` call. When `Rollback()` pops the top dictionary, every write and tombstone created inside that inner scope vanishes in one atomic step, while the parent scope underneath retains all of its own uncommitted writes and tombstones completely undisturbed.

4. **Commit Strategy Trade-Off: Full Stack Flatten vs. Single-Level Parent Merge:**
   This is one of the highest-frequency follow-up questions in Stripe and Atlassian interviews, so it pays to know both options cold:

| Commit Strategy | What `Commit()` Does | Time Complexity | Best When / Real-World Parallel |
| :--- | :--- | :--- | :--- |
| **Flatten All Scopes to Global (Used Here)** | Replays every scope from oldest to newest directly into `_globalStore` and clears `_transactionStack`. | `O(M)` across all scopes | Matches Redis-style all-or-nothing batch commit where any `Commit()` finalizes the entire unit of work. |
| **Merge Top Scope into Parent** | Pops the innermost scope and copies its writes (including tombstones) into the parent scope; only writes to `_globalStore` when committing the outermost scope. | `O(m)` for innermost scope | Matches SQL savepoints (`SAVEPOINT` / `RELEASE`) where an outer transaction can still `Rollback()` an already-committed inner block. |

> [!TIP]
> Notice the subtle bug to avoid if you switch to **Merge Top Scope into Parent**: when merging the innermost scope into a non-global parent scope, you **must preserve `null` / `None` tombstones** instead of calling `Remove()`. Otherwise, a key deleted in the inner scope would accidentally fall through and become visible again from an even older scope or the global store!

### Concrete Step-by-Step Dry Run

Let us trace a realistic nested sequence—`Set('a', '10') -> Begin() -> Set('a', '20') -> Delete('c') -> Begin() -> Set('a', '30') -> Rollback() -> Commit()`—assuming the global store initially holds `{ c: 'hello', d: 'world' }`. Watch how each sheet stays completely isolated and how the tombstone prevents stale reads of `'c'`.

| Step | Operation | Global Store | Scope 1 (Outer) | Scope 2 (Inner) | Observable Result / Why It Works |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | Initial state | `{ c: 'hello', d: 'world' }` | *(none)* | *(none)* | Baseline committed keys exist in global store. |
| 1 | `Set('a', '10')` | `{ a: '10', c: 'hello', d: 'world' }` | *(none)* | *(none)* | No active transaction, so write goes straight to global store. |
| 2 | `Begin()` | `{ a: '10', c: 'hello', d: 'world' }` | `{}` | *(none)* | `O(1)` push of an empty delta sheet onto the stack. |
| 3 | `Set('a', '20')` | `{ a: '10', c: 'hello', d: 'world' }` | `{ a: '20' }` | *(none)* | Global `'a'` remains `'10'`; `Get('a')` hits Scope 1 and returns `'20'`. |
| 4 | `Delete('c')` | `{ a: '10', c: 'hello', d: 'world' }` | `{ a: '20', c: null }` | *(none)* | Places tombstone `null` on Scope 1; `Get('c')` stops here and returns `null`. |
| 5 | `Begin()` | `{ a: '10', c: 'hello', d: 'world' }` | `{ a: '20', c: null }` | `{}` | Opens nested Scope 2 without cloning Scope 1 or global store. |
| 6 | `Set('a', '30')` | `{ a: '10', c: 'hello', d: 'world' }` | `{ a: '20', c: null }` | `{ a: '30' }` | `Get('a')` hits Scope 2 (`'30'`); `Get('c')` misses Scope 2 and hits Scope 1 tombstone (`null`). |
| 7 | `Rollback()` | `{ a: '10', c: 'hello', d: 'world' }` | `{ a: '20', c: null }` | *(popped)* | Discards Scope 2 in `O(1)`; `Get('a')` instantly reverts to `'20'`, and `'c'` stays deleted. |
| 8 | `Commit()` | `{ a: '20', d: 'world' }` | *(cleared)* | *(none)* | Replays Scope 1 into global store: sets `'a'` to `'20'`, removes `'c'`, preserves `'d'`. |

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Both implementations below satisfy the `ITransactionalKeyValueStore` contract defined in Phase 2, guard against invalid keys and empty-stack calls, and use a lock to keep reads and writes consistent across threads. Notice how the inline comments explain *why* each branch exists rather than merely repeating what the syntax already says.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Generic;
using System.Linq;

namespace KeyValueStoreEngine;

/// <summary>
/// Thread-safe, in-memory transactional key-value store using delta-state stacking
/// and null tombstones. Implements ITransactionalKeyValueStore defined in Phase 2.
/// </summary>
public class TransactionalKeyValueStore : ITransactionalKeyValueStore
{
    // Permanent committed storage; never stores null values directly.
    private readonly Dictionary<string, string> _globalStore = new(StringComparer.Ordinal);

    // LIFO stack of uncommitted delta sheets. A null value is a tombstone meaning
    // "explicitly deleted in this scope — stop searching lower layers."
    private readonly Stack<Dictionary<string, string?>> _transactionStack = new();

    // Synchronizes mutations and reads across the stack and global store.
    private readonly object _syncLock = new();

    public bool IsInTransaction
    {
        get
        {
            lock (_syncLock)
            {
                return _transactionStack.Count > 0;
            }
        }
    }

    public void Set(string key, string value)
    {
        if (string.IsNullOrWhiteSpace(key))
            throw new ArgumentException("Key cannot be null or whitespace.", nameof(key));
        if (value is null)
            // Null is reserved internally as a deletion tombstone marker.
            throw new ArgumentNullException(nameof(value));

        lock (_syncLock)
        {
            if (_transactionStack.Count > 0)
            {
                // Stage the write only on the innermost sheet so outer layers stay untouched.
                _transactionStack.Peek()[key] = value;
            }
            else
            {
                _globalStore[key] = value;
            }
        }
    }

    public string? Get(string key)
    {
        if (string.IsNullOrWhiteSpace(key))
            throw new ArgumentException("Key cannot be null or whitespace.", nameof(key));

        lock (_syncLock)
        {
            // System.Collections.Generic.Stack<T> enumerates LIFO (newest scope to oldest),
            // so the first matching layer is guaranteed to be the latest visible state.
            foreach (var scope in _transactionStack)
            {
                if (scope.TryGetValue(key, out var stagedValue))
                {
                    // Return immediately even when stagedValue is null (tombstone),
                    // preventing fall-through to a stale value in an outer scope or global store.
                    return stagedValue;
                }
            }

            // Key was never touched in any active transaction; read the committed baseline.
            return _globalStore.TryGetValue(key, out var committedValue) ? committedValue : null;
        }
    }

    public void Delete(string key)
    {
        if (string.IsNullOrWhiteSpace(key))
            throw new ArgumentException("Key cannot be null or whitespace.", nameof(key));

        lock (_syncLock)
        {
            if (_transactionStack.Count > 0)
            {
                // Record a null tombstone instead of calling Remove() on the delta sheet;
                // removing the entry would expose older values sitting in underlying layers.
                _transactionStack.Peek()[key] = null;
            }
            else
            {
                // Outside a transaction, deleting immediately mutates permanent storage.
                _globalStore.Remove(key);
            }
        }
    }

    public void Begin()
    {
        lock (_syncLock)
        {
            // O(1) scope creation: allocate an empty delta map rather than cloning _globalStore.
            _transactionStack.Push(new Dictionary<string, string?>(StringComparer.Ordinal));
        }
    }

    public void Commit()
    {
        lock (_syncLock)
        {
            if (_transactionStack.Count == 0)
                throw new InvalidOperationException("No active transaction to commit.");

            // Stack enumerates newest-to-oldest, so Reverse() produces chronological order
            // (oldest-to-newest). This ensures inner writes and tombstones correctly override
            // earlier outer writes when flattened into _globalStore.
            var scopesInChronologicalOrder = _transactionStack.Reverse().ToList();

            foreach (var scope in scopesInChronologicalOrder)
            {
                foreach (var (key, value) in scope)
                {
                    if (value is null)
                    {
                        // Materialize the tombstone by removing the key from durable storage.
                        // Dictionary.Remove safely returns false if the key never existed.
                        _globalStore.Remove(key);
                    }
                    else
                    {
                        _globalStore[key] = value;
                    }
                }
            }

            // All nested scopes are now persisted; reset to non-transactional state.
            _transactionStack.Clear();
        }
    }

    public void Rollback()
    {
        lock (_syncLock)
        {
            if (_transactionStack.Count == 0)
                throw new InvalidOperationException("No active transaction to rollback.");

            // O(1) isolation: discard only the innermost delta sheet so parent scopes
            // and the committed global store remain completely intact.
            _transactionStack.Pop();
        }
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
import threading
from typing import Dict, List, Optional


class TransactionalKeyValueStore:
    """Thread-safe in-memory key-value store with nested transaction scopes.

    Uses delta-state dictionaries stacked above a committed base store and
    stores None as a tombstone marker for staged deletions.
    """

    def __init__(self) -> None:
        # Permanent committed store; never holds None as a regular value.
        self._global_store: Dict[str, str] = {}
        # LIFO list of delta dictionaries; None value indicates a staged deletion (tombstone).
        self._transaction_stack: List[Dict[str, Optional[str]]] = []
        # Re-entrant lock allows safe composition of internal helpers on the same thread.
        self._lock = threading.RLock()

    @property
    def is_in_transaction(self) -> bool:
        with self._lock:
            return len(self._transaction_stack) > 0

    def set(self, key: str, value: str) -> None:
        if not key or not key.strip():
            raise ValueError("Key cannot be empty or whitespace.")
        if value is None:
            # Reserve None exclusively as the internal tombstone sentinel.
            raise ValueError("Value cannot be None.")

        with self._lock:
            if self._transaction_stack:
                # Stage the write on the topmost delta sheet so lower scopes stay unchanged.
                self._transaction_stack[-1][key] = value
            else:
                self._global_store[key] = value

    def get(self, key: str) -> Optional[str]:
        if not key or not key.strip():
            raise ValueError("Key cannot be empty or whitespace.")

        with self._lock:
            # Scan newest-to-oldest so the first scope mentioning the key wins.
            for scope in reversed(self._transaction_stack):
                if key in scope:
                    # Return immediately even if scope[key] is None (tombstone);
                    # falling through would resurrect a stale value from a lower layer.
                    return scope[key]

            # Not modified in any active scope; read the committed global store.
            return self._global_store.get(key)

    def delete(self, key: str) -> None:
        if not key or not key.strip():
            raise ValueError("Key cannot be empty or whitespace.")

        with self._lock:
            if self._transaction_stack:
                # Write a None tombstone instead of popping the key from the delta dict;
                # popping would let older parent values show through on future reads.
                self._transaction_stack[-1][key] = None
            else:
                # Outside a transaction, remove directly from permanent storage.
                self._global_store.pop(key, None)

    def begin(self) -> None:
        with self._lock:
            # O(1) push of an empty delta sheet instead of copying _global_store.
            self._transaction_stack.append({})

    def commit(self) -> None:
        with self._lock:
            if not self._transaction_stack:
                raise ValueError("No active transaction to commit.")

            # List iterates oldest-to-newest (bottom to top), ensuring newer writes
            # and tombstones naturally overwrite earlier ones in _global_store.
            for scope in self._transaction_stack:
                for k, v in scope.items():
                    if v is None:
                        # Apply tombstone deletion; pop(..., None) safely ignores missing keys.
                        self._global_store.pop(k, None)
                    else:
                        self._global_store[k] = v

            # All nested scopes are now durable; clear the stack.
            self._transaction_stack.clear()

    def rollback(self) -> None:
        with self._lock:
            if not self._transaction_stack:
                raise ValueError("No active transaction to rollback.")

            # O(1) pop discards only the innermost scope, keeping parent scopes intact.
            self._transaction_stack.pop()
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

Once your core implementation passes unit tests, senior interviewers almost always pivot to failure modes and multi-client extensibility. Walking through these scenarios proactively demonstrates production maturity rather than just algorithmic correctness.

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Rollback / Commit Without `Begin()`** | Popping an empty stack crashes with a low-level collection exception. | Guard clause checks `_transactionStack.Count == 0` and throws `InvalidOperationException` (`ValueError` in Python). |
| **Deleting a Non-Existent Key** | Attempting to delete a missing key throws `KeyNotFoundException` or corrupts delta state. | Inside a transaction, simply stage `null` / `None`. On `Commit()`, `_globalStore.Remove(key)` / `pop(key, None)` handles missing keys cleanly. |
| **Deep Transaction Stack Latency** | `Get(key)` with 50+ nested scopes degrades to linear scans across 50 dictionaries. | Enforce a maximum nesting depth guard (e.g., throw when depth reaches 10–16) or maintain a collapsed read-through cache per scope. |
| **Rollback Restores Prior Scoped Value** | `Set('a', '10') -> Begin() -> Set('a', '20') -> Begin() -> Set('a', '30') -> Rollback()`. | Popping the innermost scope leaves Scope 1 intact, so `Get('a')` immediately returns `'20'` rather than jumping back to `'10'`. |
| **Multi-Threaded Concurrent Transactions** | Thread A calls `Begin()` and Thread B calls `Commit()`, accidentally committing or discarding Thread A's work. | Separate shared storage from per-connection transaction state by introducing a `TransactionSession` object per client connection/thread. |

### Interview Talk Track: Per-Connection Isolation & Nesting Depth Guards

When the interviewer asks *"How would you evolve this from a single-process toy store into a real service handling hundreds of concurrent clients?"*, walk through two targeted upgrades:

1. **Per-Connection `TransactionSession` Isolation:**
   Right now, `_syncLock` makes the single `_transactionStack` thread-safe against memory corruption, *not* logically isolated between clients. If Client A opens a transaction and Client B calls `Commit()`, Client B would accidentally flush Client A's half-finished writes! The clean fix is to keep `_globalStore` inside the shared engine while giving each client connection its own `TransactionSession` instance containing a private `_transactionStack`. Reads check the session's private stack first and then read `_globalStore` under a `ReaderWriterLockSlim` (or optimistic MVCC versioning), and only `Commit()` acquires a write lock on `_globalStore` to apply the session's deltas atomically.

2. **Maximum Nesting Depth Guards:**
   Unbounded `Begin()` calls—often caused by a buggy retry loop or forgotten `Commit()`—slow down every `Get()` call (`O(D)`) and leak memory. Enforcing an explicit `maxNestingDepth` constructor parameter (for example, `16` or `32`) and rejecting deeper `Begin()` calls with an `InvalidOperationException` keeps read latency tightly bounded and surfaces runaway transaction bugs immediately in staging instead of production.
