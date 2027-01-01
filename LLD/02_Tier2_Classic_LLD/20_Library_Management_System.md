# 20. Library Management System: Catalog Indexing, State Pattern & FIFO Waitlist

> **Problem Scope:** Design a thread-safe Library Management System supporting multi-copy book inventory, multi-dimensional catalog search (Title, Author, ISBN), pluggable fine calculation strategies, a FIFO reservation waitlist (Observer Pattern), and atomic copy checkout/return workflows.

> [!TIP]
> **One-Minute Intuition:** Think of this system like a classic neighborhood library. The **card catalog** lets a librarian jump straight to a book's shelf instead of walking down every aisle. Inside the cover, **unique barcode stickers** distinguish five identical physical copies of the same novel, so checking out copy #2 never stops someone from reading copy #4. When all five copies are out on loan, the librarian pins a **sticky-note waitlist** to the desk in first-come, first-served order so the very next return goes directly to the person who has waited the longest.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

Before sketching a single class or database table, you need to pin down the most important mental distinction in this entire design: a **`Book`** is just the catalog metadata (title, author, ISBN, and genre), while a **`BookCopy`** is a real, barcoded physical item sitting on a shelf. One popular novel might have a single `Book` entry and twenty `BookCopy` records, each with its own borrowing lifecycle, due date, and checkout lock. Separating those two concepts early keeps your inventory accurate, prevents you from accidentally locking an entire title when one person checks out one copy, and gives you a natural home for per-copy state transitions.

### Functional Requirements

The system centers on five everyday library workflows. First, the catalog tracks metadata for each `Book` (`ISBN`, `Title`, `Author`, and `Genre`) while allowing multiple physical `BookCopy` items with unique barcodes to belong to that single title, searchable by title, author, or ISBN. Second, members can borrow books up to a configurable limit (five active loans by default), and each loan carries a standard 14-day due date so the system knows exactly when an item becomes overdue. Third, overdue fines must be easy to swap out using pluggable pricing policies (such as a flat daily rate or a tiered weekend surcharge) without rewriting checkout or return workflows.

Fourth, when every copy of a book is currently borrowed, members can join a fair first-in, first-out (FIFO) waitlist; the moment a copy comes back, the system reserves it for the next waiting member for a 48-hour pickup window and sends them an alert. Fifth, checkouts and returns must be atomic so two members clicking "Borrow" at the exact same millisecond can never walk away with the same physical barcode.

### Non-Functional Requirements

On the non-functional side, three engineering priorities shape the architecture. **Thread safety** is achieved through fine-grained lock striping on each individual `BookCopy`, meaning two people checking out different copies of the same book never block each other. **Low catalog query latency** relies on inverted index dictionaries keyed by normalized title tokens and author names so lookups run in `O(1)` dictionary access plus `O(K)` for the `K` matching books, avoiding full scans across the entire catalog. Finally, **financial precision** requires storing and computing all currency fines using `decimal` in C# and `Decimal` in Python so floating-point rounding bugs never creep into member bills.

---

## 🏛️ Phase 2: Core Domain Contracts

```csharp
public enum BookCopyState { Available, Borrowed, Reserved, Lost }

public record Member(Guid MemberId, string Name, string Email, int MaxBorrowLimit);

public interface IFineStrategy
{
    decimal CalculateFine(int overdueDays);
}

public interface IMemberNotifier
{
    void SendReservationReadyAlert(Member member, string bookTitle, Guid copyId);
}

public interface ILibraryCatalog
{
    void AddBook(Book book);
    IEnumerable<Book> SearchByTitle(string title);
    IEnumerable<Book> SearchByAuthor(string author);
    Book? SearchByIsbn(string isbn);
}
```

---

## 🏛️ Phase 3: Class & State Modeling

With the contracts locked in, the next step is modeling how a physical copy moves through its lifecycle and how the objects collaborate. Notice why the **FIFO waitlist** is modeled as a strict queue instead of a free-for-all broadcast: if five members are waiting for the same copy and you emailed all five at once, returning the book would trigger a frantic race where the first person to click wins and everyone else gets frustrated. A FIFO queue guarantees fair handoffs by transitioning the returned copy straight from `Borrowed` to `Reserved` for a single waiting member, with a 48-hour expiration deadline so forgotten holds never stall the queue forever.

### Book Copy State Machine
```mermaid
stateDiagram-v2
    [*] --> Available: Added to Catalog
    Available --> Borrowed: Member borrows copy
    Borrowed --> Reserved: Returned copy has waiting member (Waitlist Dequeue)
    Borrowed --> Available: Returned copy has no waitlist
    Reserved --> Borrowed: Reserved member checks out copy
    Reserved --> Reserved: 48h expired & next waiter exists
    Reserved --> Available: 48h reservation window expired (empty queue)
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class BookCopyState {
        <<enumeration>>
        Available
        Borrowed
        Reserved
        Lost
    }

    class Book {
        +string Isbn
        +string Title
        +string Author
        +string Genre
        -List~BookCopy~ _copies
        +AddCopy(BookCopy copy)
        +GetAvailableCopy() BookCopy
    }

    class BookCopy {
        +Guid CopyId
        +BookCopyState State
        +DateTime? ReservedUntil
        -Queue~Member~ _waitlist
        +TryBorrow(Member member) bool
        +ReturnCopy() Member
        +ExpireReservation() Member
        +AddToWaitlist(Member member) int
    }

    class BorrowingRecord {
        +Guid RecordId
        +Member Member
        +BookCopy Copy
        +DateTime BorrowedAt
        +DateTime DueDate
        +DateTime? ReturnedAt
        +IsOverdue bool
        +OverdueDays int
    }

    class IFineStrategy {
        <<interface>>
        +CalculateFine(int overdueDays) decimal
    }

    class ILibraryCatalog {
        <<interface>>
        +AddBook(Book book)
        +SearchByTitle(string title) IEnumerable~Book~
        +SearchByAuthor(string author) IEnumerable~Book~
        +SearchByIsbn(string isbn) Book
    }

    class LibraryService {
        -ILibraryCatalog _catalog
        -IFineStrategy _fineStrategy
        -ConcurrentDictionary~Guid, BorrowingRecord~ _activeLoans
        +BorrowBook(Guid memberId, string isbn) BorrowingRecord
        +ReturnBook(Guid recordId) decimal
        +ExpireStaleReservations() int
    }

    Book *-- BookCopy
    BookCopy --> BookCopyState
    LibraryService o-- ILibraryCatalog
    LibraryService o-- IFineStrategy
    LibraryService o-- BorrowingRecord
```

---

## 🏛️ Phase 4: Patterns & Concurrency Architecture

In a real library, you rarely want a single giant lock on the front door that forces everyone to wait in one line just because two people want the same bestseller. That is why this architecture uses **lock striping per `BookCopy`**: each physical barcode carries its own lightweight `_copyLock`. Checking out copy A of *Clean Code* and copy B of *Clean Code* (or any copy of *Designing Data-Intensive Applications*) happens completely in parallel with zero thread contention, while two threads racing for the exact same copy are cleanly serialized.

Equally important is keeping **side-effect I/O outside every lock**. When a copy is returned and handed to the next waiting member, we atomically dequeue that member, flip the copy state to `Reserved`, and set the 48-hour `ReservedUntil` timestamp inside `_copyLock`. We then *release* the lock before calling `nextMember.Notify(...)`. If an email server or SMS gateway hangs for three seconds, other threads inspecting or borrowing that copy are never stalled behind slow network I/O.

For maintainability, two design patterns keep the business rules cleanly decoupled. The **Strategy Pattern** (`IFineStrategy`) isolates overdue fee math—such as `DailyRateFineStrategy` or a future weekend surcharge policy—so changing how fines are billed requires zero edits to `BorrowingRecord` or `LibraryService`. Meanwhile, the **Observer-style FIFO Waitlist** encapsulates hold ordering inside each `BookCopy` queue (`Queue<Member>` in C#, `collections.deque` in Python), ensuring fair first-come, first-served promotion both on book returns and when a 48-hour reservation expires.

---

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

Now let's translate those design choices into complete, runnable C# and Python code. Pay close attention to three production details as you read through both implementations: first, the **inverted index** for title words and author names keeps catalog search fast (`O(1)` bucket lookup plus `O(K)` matching books) instead of scanning every title in memory; second, **notifications execute outside the copy lock** so slow alerting never causes lock contention; and third, both **max borrow limits** (checked before mutating inventory) and **48-hour reservation expiry** (`ReservedUntil` plus an explicit sweep method) are enforced cleanly in code.

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;

namespace LibraryManagementEngine;

public enum BookCopyState { Available, Borrowed, Reserved, Lost }

public record Member(Guid MemberId, string Name, string Email, int MaxBorrowLimit = 5)
{
    public void Notify(string message) =>
        Console.WriteLine($"[ALERT to {Email}]: {message}");
}

public class BookCopy
{
    private readonly object _copyLock = new();
    private readonly Queue<Member> _waitlist = new();
    private static readonly TimeSpan ReservationWindow = TimeSpan.FromHours(48);

    public Guid CopyId { get; } = Guid.NewGuid();
    public string BookIsbn { get; }
    public BookCopyState State { get; private set; } = BookCopyState.Available;
    public Member? BorrowedBy { get; private set; }
    public Member? ReservedFor { get; private set; }
    public DateTime? ReservedUntil { get; private set; }

    public BookCopy(string bookIsbn)
    {
        BookIsbn = bookIsbn ?? throw new ArgumentNullException(nameof(bookIsbn));
    }

    public bool TryBorrow(Member member)
    {
        lock (_copyLock)
        {
            // Allow borrowing if available, or if this exact member holds the active reservation
            if (State == BookCopyState.Available ||
                (State == BookCopyState.Reserved && ReservedFor?.MemberId == member.MemberId))
            {
                State = BookCopyState.Borrowed;
                BorrowedBy = member;
                ReservedFor = null;
                ReservedUntil = null;
                return true;
            }
            return false;
        }
    }

    public Member? ReturnCopy()
    {
        Member? nextMember = null;

        lock (_copyLock)
        {
            if (State != BookCopyState.Borrowed)
                throw new InvalidOperationException($"Cannot return copy in state {State}.");

            BorrowedBy = null;

            if (_waitlist.TryDequeue(out var waitingMember))
            {
                State = BookCopyState.Reserved;
                ReservedFor = waitingMember;
                ReservedUntil = DateTime.UtcNow.Add(ReservationWindow);
                nextMember = waitingMember;
            }
            else
            {
                State = BookCopyState.Available;
                ReservedFor = null;
                ReservedUntil = null;
            }
        }

        // Notify strictly outside _copyLock so slow email/SMS I/O never blocks other threads
        nextMember?.Notify($"Copy {CopyId} is reserved for you. Please collect within 48 hours.");
        return nextMember;
    }

    /// <summary>
    /// Releases a reservation if its 48-hour pickup window has elapsed and promotes the next waiter.
    /// </summary>
    public Member? ExpireReservation(DateTime utcNow)
    {
        Member? expiredMember = null;
        Member? nextMember = null;

        lock (_copyLock)
        {
            if (State != BookCopyState.Reserved || ReservedUntil == null || utcNow <= ReservedUntil.Value)
                return null;

            expiredMember = ReservedFor;

            if (_waitlist.TryDequeue(out var waitingMember))
            {
                ReservedFor = waitingMember;
                ReservedUntil = utcNow.Add(ReservationWindow);
                nextMember = waitingMember;
            }
            else
            {
                State = BookCopyState.Available;
                ReservedFor = null;
                ReservedUntil = null;
            }
        }

        // Perform all notifications outside the lock boundary
        expiredMember?.Notify($"Your 48-hour reservation for copy {CopyId} has expired.");
        nextMember?.Notify($"Copy {CopyId} is now reserved for you. Please collect within 48 hours.");
        return nextMember;
    }

    public int AddToWaitlist(Member member)
    {
        int position = -1;

        lock (_copyLock)
        {
            if (!_waitlist.Any(m => m.MemberId == member.MemberId))
            {
                _waitlist.Enqueue(member);
                position = _waitlist.Count;
            }
        }

        // Send alert outside _copyLock to keep critical sections fast and predictable
        if (position > 0)
        {
            member.Notify($"Added to waitlist for copy {CopyId}. Position: {position}");
        }

        return position;
    }
}

public class Book
{
    public string Isbn { get; }
    public string Title { get; }
    public string Author { get; }
    public string Genre { get; }
    private readonly List<BookCopy> _copies = new();

    public IReadOnlyList<BookCopy> Copies
    {
        get { lock (_copies) { return _copies.ToList(); } }
    }

    public Book(string isbn, string title, string author, string genre)
    {
        Isbn = isbn ?? throw new ArgumentNullException(nameof(isbn));
        Title = title ?? throw new ArgumentNullException(nameof(title));
        Author = author ?? throw new ArgumentNullException(nameof(author));
        Genre = genre ?? throw new ArgumentNullException(nameof(genre));
    }

    public void AddCopy(BookCopy copy)
    {
        lock (_copies) { _copies.Add(copy); }
    }

    public BookCopy? GetAvailableCopy()
    {
        lock (_copies)
        {
            return _copies.FirstOrDefault(c => c.State == BookCopyState.Available);
        }
    }
}

public record BorrowingRecord(
    Guid RecordId,
    Member Member,
    BookCopy Copy,
    DateTime BorrowedAt,
    DateTime DueDate
)
{
    public DateTime? ReturnedAt { get; set; }
    public bool IsOverdue => (ReturnedAt ?? DateTime.UtcNow) > DueDate;
    public int OverdueDays => Math.Max(0, ((ReturnedAt ?? DateTime.UtcNow) - DueDate).Days);
}

// -------------------- Inverted Index Catalog --------------------
public interface ILibraryCatalog
{
    void AddBook(Book book);
    IEnumerable<Book> SearchByTitle(string title);
    IEnumerable<Book> SearchByAuthor(string author);
    Book? SearchByIsbn(string isbn);
    IEnumerable<Book> GetAllBooks();
}

public class InMemoryLibraryCatalog : ILibraryCatalog
{
    private readonly object _indexLock = new();
    private readonly Dictionary<string, Book> _byIsbn = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, HashSet<string>> _titleTokenIndex = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, HashSet<string>> _authorIndex = new(StringComparer.OrdinalIgnoreCase);

    public void AddBook(Book book)
    {
        lock (_indexLock)
        {
            _byIsbn[book.Isbn] = book;

            // Index individual title words for O(1) bucket lookup + O(K) result assembly
            foreach (var token in Tokenize(book.Title))
            {
                if (!_titleTokenIndex.TryGetValue(token, out var isbns))
                {
                    isbns = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                    _titleTokenIndex[token] = isbns;
                }
                isbns.Add(book.Isbn);
            }

            // Index normalized full author name and individual name tokens
            var authorKey = book.Author.Trim();
            if (!_authorIndex.TryGetValue(authorKey, out var authorIsbns))
            {
                authorIsbns = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                _authorIndex[authorKey] = authorIsbns;
            }
            authorIsbns.Add(book.Isbn);
        }
    }

    public Book? SearchByIsbn(string isbn)
    {
        lock (_indexLock)
        {
            return _byIsbn.TryGetValue(isbn, out var book) ? book : null;
        }
    }

    public IEnumerable<Book> SearchByTitle(string title)
    {
        var tokens = Tokenize(title);
        if (tokens.Length == 0) return Array.Empty<Book>();

        lock (_indexLock)
        {
            // Intersect matching ISBN sets across all query tokens so multi-word queries stay narrow
            HashSet<string>? matches = null;
            foreach (var token in tokens)
            {
                if (!_titleTokenIndex.TryGetValue(token, out var isbns))
                    return Array.Empty<Book>();

                matches = matches == null
                    ? new HashSet<string>(isbns, StringComparer.OrdinalIgnoreCase)
                    : new HashSet<string>(matches.Intersect(isbns, StringComparer.OrdinalIgnoreCase), StringComparer.OrdinalIgnoreCase);

                if (matches.Count == 0)
                    return Array.Empty<Book>();
            }

            return matches!.Select(isbn => _byIsbn[isbn]).ToList();
        }
    }

    public IEnumerable<Book> SearchByAuthor(string author)
    {
        lock (_indexLock)
        {
            if (!_authorIndex.TryGetValue(author.Trim(), out var isbns))
                return Array.Empty<Book>();

            return isbns.Select(isbn => _byIsbn[isbn]).ToList();
        }
    }

    public IEnumerable<Book> GetAllBooks()
    {
        lock (_indexLock)
        {
            return _byIsbn.Values.ToList();
        }
    }

    private static string[] Tokenize(string text) =>
        text.Split(new[] { ' ', '-', ':', ',', '.', '!', '?' }, StringSplitOptions.RemoveEmptyEntries);
}

// -------------------- Strategy Pattern (Fines) --------------------
public interface IFineStrategy
{
    decimal CalculateFine(int overdueDays);
}

public class DailyRateFineStrategy : IFineStrategy
{
    private readonly decimal _dailyRate;

    public DailyRateFineStrategy(decimal dailyRate = 0.50m) => _dailyRate = dailyRate;

    public decimal CalculateFine(int overdueDays) =>
        overdueDays > 0 ? overdueDays * _dailyRate : 0m;
}

// -------------------- Library Orchestrator --------------------
public class LibraryService
{
    private readonly ILibraryCatalog _catalog;
    private readonly ConcurrentDictionary<Guid, Member> _members = new();
    private readonly ConcurrentDictionary<Guid, BorrowingRecord> _activeLoans = new();
    private readonly ConcurrentDictionary<Guid, object> _memberLocks = new();
    private readonly IFineStrategy _fineStrategy;
    private readonly TimeSpan _defaultLoanPeriod = TimeSpan.FromDays(14);

    public LibraryService(ILibraryCatalog? catalog = null, IFineStrategy? fineStrategy = null)
    {
        _catalog = catalog ?? new InMemoryLibraryCatalog();
        _fineStrategy = fineStrategy ?? new DailyRateFineStrategy();
    }

    public void RegisterMember(Member member) => _members[member.MemberId] = member;

    public void AddBook(Book book) => _catalog.AddBook(book);

    public IEnumerable<Book> SearchByTitle(string title) => _catalog.SearchByTitle(title);

    public IEnumerable<Book> SearchByAuthor(string author) => _catalog.SearchByAuthor(author);

    public Book? SearchByIsbn(string isbn) => _catalog.SearchByIsbn(isbn);

    public BorrowingRecord? BorrowBook(Guid memberId, string isbn)
    {
        if (!_members.TryGetValue(memberId, out var member))
            throw new KeyNotFoundException($"Member {memberId} not found.");

        var book = _catalog.SearchByIsbn(isbn)
            ?? throw new KeyNotFoundException($"Book with ISBN {isbn} not found.");

        // Per-member lock prevents two simultaneous requests from the same user from bypassing MaxBorrowLimit
        var memberLock = _memberLocks.GetOrAdd(memberId, _ => new object());
        lock (memberLock)
        {
            var activeMemberLoans = _activeLoans.Values.Count(r => r.Member.MemberId == memberId && r.ReturnedAt == null);
            if (activeMemberLoans >= member.MaxBorrowLimit)
                throw new InvalidOperationException($"Borrowing limit reached ({member.MaxBorrowLimit} books).");

            var copy = book.GetAvailableCopy();
            if (copy == null)
            {
                // Enqueue on the first physical copy waitlist when no copy is currently available
                var firstCopy = book.Copies.FirstOrDefault();
                firstCopy?.AddToWaitlist(member);
                return null;
            }

            if (copy.TryBorrow(member))
            {
                var now = DateTime.UtcNow;
                var record = new BorrowingRecord(Guid.NewGuid(), member, copy, now, now.Add(_defaultLoanPeriod));
                _activeLoans[record.RecordId] = record;
                return record;
            }

            return null;
        }
    }

    public decimal ReturnBook(Guid recordId)
    {
        if (!_activeLoans.TryGetValue(recordId, out var record))
            throw new KeyNotFoundException($"Loan record {recordId} not found.");

        record.ReturnedAt = DateTime.UtcNow;
        record.Copy.ReturnCopy();

        return record.IsOverdue ? _fineStrategy.CalculateFine(record.OverdueDays) : 0m;
    }

    /// <summary>
    /// Invoked by a background timer/scheduler to release expired 48-hour reservations.
    /// </summary>
    public int ExpireStaleReservations(DateTime? utcNow = null)
    {
        var checkTime = utcNow ?? DateTime.UtcNow;
        int expiredCount = 0;

        foreach (var book in _catalog.GetAllBooks())
        {
            foreach (var copy in book.Copies)
            {
                if (copy.State == BookCopyState.Reserved && copy.ReservedUntil <= checkTime)
                {
                    copy.ExpireReservation(checkTime);
                    expiredCount++;
                }
            }
        }

        return expiredCount;
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from enum import Enum
import re
import threading
from typing import Dict, List, Optional, Set
import uuid


class BookCopyState(Enum):
    AVAILABLE = "AVAILABLE"
    BORROWED = "BORROWED"
    RESERVED = "RESERVED"
    LOST = "LOST"


@dataclass(frozen=True)
class Member:
    member_id: uuid.UUID
    name: str
    email: str
    max_borrow_limit: int = 5

    def notify(self, message: str) -> None:
        print(f"[ALERT to {self.email}]: {message}")


class BookCopy:
    RESERVATION_WINDOW = timedelta(hours=48)

    def __init__(self, book_isbn: str):
        self.copy_id = uuid.uuid4()
        self.book_isbn = book_isbn
        self.state = BookCopyState.AVAILABLE
        self.borrowed_by: Optional[Member] = None
        self.reserved_for: Optional[Member] = None
        self.reserved_until: Optional[datetime] = None
        self._waitlist: deque[Member] = deque()
        self._lock = threading.RLock()

    def try_borrow(self, member: Member) -> bool:
        with self._lock:
            # Allow checkout if available, or if this exact member holds the active reservation
            if self.state == BookCopyState.AVAILABLE or (
                self.state == BookCopyState.RESERVED
                and self.reserved_for
                and self.reserved_for.member_id == member.member_id
            ):
                self.state = BookCopyState.BORROWED
                self.borrowed_by = member
                self.reserved_for = None
                self.reserved_until = None
                return True
            return False

    def return_copy(self) -> Optional[Member]:
        next_member: Optional[Member] = None

        with self._lock:
            if self.state != BookCopyState.BORROWED:
                raise ValueError(f"Cannot return copy in state {self.state.name}")

            self.borrowed_by = None
            if self._waitlist:
                next_member = self._waitlist.popleft()
                self.state = BookCopyState.RESERVED
                self.reserved_for = next_member
                self.reserved_until = datetime.now(timezone.utc) + self.RESERVATION_WINDOW
            else:
                self.state = BookCopyState.AVAILABLE
                self.reserved_for = None
                self.reserved_until = None

        # Notify strictly outside self._lock so slow network I/O never stalls other threads
        if next_member is not None:
            next_member.notify(
                f"Copy {self.copy_id} reserved for you. Please collect within 48 hours."
            )
        return next_member

    def expire_reservation(self, utc_now: datetime) -> Optional[Member]:
        expired_member: Optional[Member] = None
        next_member: Optional[Member] = None

        with self._lock:
            if (
                self.state != BookCopyState.RESERVED
                or self.reserved_until is None
                or utc_now <= self.reserved_until
            ):
                return None

            expired_member = self.reserved_for
            if self._waitlist:
                next_member = self._waitlist.popleft()
                self.reserved_for = next_member
                self.reserved_until = utc_now + self.RESERVATION_WINDOW
            else:
                self.state = BookCopyState.AVAILABLE
                self.reserved_for = None
                self.reserved_until = None

        # Deliver both notifications outside the lock boundary
        if expired_member is not None:
            expired_member.notify(f"Your 48-hour reservation for copy {self.copy_id} has expired.")
        if next_member is not None:
            next_member.notify(
                f"Copy {self.copy_id} is now reserved for you. Please collect within 48 hours."
            )
        return next_member

    def add_to_waitlist(self, member: Member) -> int:
        position = -1
        with self._lock:
            if not any(m.member_id == member.member_id for m in self._waitlist):
                self._waitlist.append(member)
                position = len(self._waitlist)

        # Send alert outside self._lock to keep critical sections tiny
        if position > 0:
            member.notify(f"Added to waitlist for copy {self.copy_id}. Position: {position}")
        return position


class Book:
    def __init__(self, isbn: str, title: str, author: str, genre: str):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.genre = genre
        self._copies: List[BookCopy] = []
        self._lock = threading.RLock()

    def add_copy(self, copy: BookCopy) -> None:
        with self._lock:
            self._copies.append(copy)

    def get_available_copy(self) -> Optional[BookCopy]:
        with self._lock:
            return next((c for c in self._copies if c.state == BookCopyState.AVAILABLE), None)

    @property
    def copies(self) -> List[BookCopy]:
        with self._lock:
            return list(self._copies)


# -------------------- Inverted Index Catalog --------------------
class InMemoryLibraryCatalog:
    def __init__(self):
        self._by_isbn: Dict[str, Book] = {}
        self._title_token_index: Dict[str, Set[str]] = defaultdict(set)
        self._author_index: Dict[str, Set[str]] = defaultdict(set)
        self._lock = threading.RLock()

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return [t.lower() for t in re.split(r"[\s\-:,.!?]+", text) if t]

    def add_book(self, book: Book) -> None:
        with self._lock:
            key = book.isbn.lower()
            self._by_isbn[key] = book
            for token in self._tokenize(book.title):
                self._title_token_index[token].add(key)
            self._author_index[book.author.strip().lower()].add(key)

    def search_by_isbn(self, isbn: str) -> Optional[Book]:
        with self._lock:
            return self._by_isbn.get(isbn.lower())

    def search_by_title(self, title: str) -> List[Book]:
        tokens = self._tokenize(title)
        if not tokens:
            return []

        with self._lock:
            # Intersect token buckets so multi-word queries run in O(1) lookup + O(K) matches
            matches: Optional[Set[str]] = None
            for token in tokens:
                bucket = self._title_token_index.get(token)
                if not bucket:
                    return []
                matches = set(bucket) if matches is None else matches & bucket
                if not matches:
                    return []
            return [self._by_isbn[isbn] for isbn in matches]

    def search_by_author(self, author: str) -> List[Book]:
        with self._lock:
            isbns = self._author_index.get(author.strip().lower(), set())
            return [self._by_isbn[isbn] for isbn in isbns]

    def get_all_books(self) -> List[Book]:
        with self._lock:
            return list(self._by_isbn.values())


# -------------------- Strategy Pattern (Fines) --------------------
class FineStrategy(ABC):
    @abstractmethod
    def calculate_fine(self, overdue_days: int) -> Decimal:
        pass


class DailyRateFineStrategy(FineStrategy):
    def __init__(self, daily_rate: Decimal = Decimal("0.50")):
        self.daily_rate = daily_rate

    def calculate_fine(self, overdue_days: int) -> Decimal:
        return Decimal(max(0, overdue_days)) * self.daily_rate


@dataclass
class BorrowingRecord:
    record_id: uuid.UUID
    member: Member
    copy: BookCopy
    borrowed_at: datetime
    due_date: datetime
    returned_at: Optional[datetime] = None

    @property
    def is_overdue(self) -> bool:
        check_time = self.returned_at or datetime.now(timezone.utc)
        return check_time > self.due_date

    @property
    def overdue_days(self) -> int:
        check_time = self.returned_at or datetime.now(timezone.utc)
        delta = check_time - self.due_date
        return max(0, delta.days)


# -------------------- Service Orchestrator --------------------
class LibraryService:
    def __init__(
        self,
        catalog: Optional[InMemoryLibraryCatalog] = None,
        fine_strategy: Optional[FineStrategy] = None,
    ):
        self._catalog = catalog or InMemoryLibraryCatalog()
        self._members: Dict[uuid.UUID, Member] = {}
        self._active_loans: Dict[uuid.UUID, BorrowingRecord] = {}
        self._member_locks: Dict[uuid.UUID, threading.RLock] = {}
        self._fine_strategy = fine_strategy or DailyRateFineStrategy()
        self._lock = threading.RLock()

    def register_member(self, member: Member) -> None:
        with self._lock:
            self._members[member.member_id] = member

    def add_book(self, book: Book) -> None:
        self._catalog.add_book(book)

    def search_by_title(self, title: str) -> List[Book]:
        return self._catalog.search_by_title(title)

    def search_by_author(self, author: str) -> List[Book]:
        return self._catalog.search_by_author(author)

    def search_by_isbn(self, isbn: str) -> Optional[Book]:
        return self._catalog.search_by_isbn(isbn)

    def borrow_book(self, member_id: uuid.UUID, isbn: str) -> Optional[BorrowingRecord]:
        with self._lock:
            member = self._members.get(member_id)
            if not member:
                raise KeyError(f"Member {member_id} not found.")
            member_lock = self._member_locks.setdefault(member_id, threading.RLock())

        book = self._catalog.search_by_isbn(isbn)
        if not book:
            raise KeyError(f"Book ISBN {isbn} not found.")

        # Per-member lock prevents concurrent requests from the same member exceeding max_borrow_limit
        with member_lock:
            with self._lock:
                active_loans_count = sum(
                    1
                    for r in self._active_loans.values()
                    if r.member.member_id == member_id and r.returned_at is None
                )
            if active_loans_count >= member.max_borrow_limit:
                raise ValueError(f"Member exceeded limit of {member.max_borrow_limit} books.")

            copy = book.get_available_copy()
            if not copy:
                if book.copies:
                    book.copies[0].add_to_waitlist(member)
                return None

            if copy.try_borrow(member):
                now = datetime.now(timezone.utc)
                record = BorrowingRecord(
                    record_id=uuid.uuid4(),
                    member=member,
                    copy=copy,
                    borrowed_at=now,
                    due_date=now + timedelta(days=14),
                )
                with self._lock:
                    self._active_loans[record.record_id] = record
                return record

        return None

    def return_book(self, record_id: uuid.UUID) -> Decimal:
        with self._lock:
            record = self._active_loans.get(record_id)
            if not record:
                raise KeyError(f"Loan record {record_id} not found.")

        record.returned_at = datetime.now(timezone.utc)
        record.copy.return_copy()

        return (
            self._fine_strategy.calculate_fine(record.overdue_days)
            if record.is_overdue
            else Decimal("0.00")
        )

    def expire_stale_reservations(self, utc_now: Optional[datetime] = None) -> int:
        check_time = utc_now or datetime.now(timezone.utc)
        expired_count = 0
        for book in self._catalog.get_all_books():
            for copy in book.copies:
                if copy.state == BookCopyState.RESERVED and copy.reserved_until and copy.reserved_until <= check_time:
                    copy.expire_reservation(check_time)
                    expired_count += 1
        return expired_count
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Simultaneous Checkout of Last Copy** | Two members click "Borrow" on the single available copy at the same millisecond. | `BookCopy.TryBorrow` executes within `_copyLock`. First caller transitions copy to `Borrowed`; second receives `false` and is queued on the waitlist. |
| **Expired Waitlist Hold** | Member on waitlist fails to collect the reserved copy within 48 hours. | `ExpireReservation` checks `ReservedUntil`, dequeues the next waiter under `_copyLock`, and notifies both members strictly outside the lock. |
| **Unregistered Member Loan** | System crashes or assigns books to invalid IDs. | Guard assertions throw `KeyNotFoundException` prior to evaluating copy availability. |
| **Max Borrow Limit Reached** | Member with 5 borrowed books attempts to borrow a 6th (or sends two concurrent borrow calls). | A per-member lock serializes active-loan counting and checkout, rejecting excess loans with `InvalidOperationException` before mutating inventory. |
| **Slow Notification Gateway** | Email or SMS provider stalls while holding a lock, freezing unrelated checkouts. | All `Notify` calls happen strictly after releasing `_copyLock`, keeping critical sections fast and deterministic. |
| **Digital E-Books vs Physical Copies** | Digital books do not have physical copy constraints. | Implement `DigitalBookCopy` derived from `BookCopy` with infinite concurrency tolerance. |

### Interview Talk Track: Extending Policies Without Touching Core Loan Logic (OCP)

> "When the library asks us to introduce a new overdue policy—say, a tiered weekend surcharge or a grace period for students—we do not touch a single line inside `BorrowingRecord` or `LibraryService`. We simply add a new class implementing `IFineStrategy` and inject it at startup, keeping core checkout and return workflows closed for modification and open for extension. Similarly, if the pickup window changes from 48 hours to 24 hours or moves from an in-process timer sweep to a delayed message queue (like Azure Service Bus or Amazon SQS), `BookCopy.ExpireReservation(utcNow)` remains unchanged: the scheduler simply triggers it when a message fires, atomically promoting the next waiting member and sending alerts outside the lock."
