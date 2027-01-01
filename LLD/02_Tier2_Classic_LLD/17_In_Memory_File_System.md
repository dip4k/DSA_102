# 17. In-Memory File System: Composite Pattern, Trie Path Resolution & Concurrency

> **Problem Scope:** Design a hierarchical in-memory file system (LeetCode 588 / Unix VFS Lite) supporting directories, files, path resolution (`/a/b/c`), append/read file content, lexicographical directory listing, and multi-reader single-writer concurrency (`ReaderWriterLockSlim`).

> [!TIP]
> **One-Minute Intuition:** Picture an in-memory file system like nested physical filing cabinets and folders inside a quiet library. The root directory (`/`) is the main cabinet room, each directory is a labeled drawer or folder that can hold more folders or paper documents, and each file is a single document whose pages you can read or append to. Because most visitors only browse folder labels or read documents without changing anything, the library uses a shared-reading, single-writer desk lock: dozens of readers can browse at the same time, while anyone creating a folder or writing a new paragraph waits for exclusive access so nobody reads a half-updated folder.

Before we dive into code, it helps to see why a hierarchical path like `/var/log/app.log` maps so naturally to a tree of nodes. Every slash separates a parent container from one of its named children, which means resolving a path is simply walking down one branch of the tree from the root instead of scanning a flat list of full path strings. It also explains why this problem is a classic design test for handling path collisions—when someone tries to create a file and a directory with the exact same name inside the same parent folder—and for choosing the right lock when read operations vastly outnumber writes.

---

## 🏛️ Phase 1: Requirements & Non-Functional Requirements (NFRs)

### Functional Requirements
1. **Directory Navigation & Listing (`ls`):** When a caller provides a path that points to a file, return a single-element list containing only that file name. When the path points to a directory, return the names of all direct child files and subdirectories sorted in alphabetical (lexicographical) order.
2. **Directory Creation (`mkdir`):** When a caller provides a path, create the target directory along with every missing intermediate directory along the way, matching Unix `mkdir -p` behavior.
3. **File Creation & Append (`addContentToFile`):** If the target file does not yet exist, create it (and any missing parent directories) before appending the supplied text content to the end of the file.
4. **File Content Read (`readContentFromFile`):** Return the complete accumulated text content stored in the specified file path. If the path does not exist or points to a directory instead of a file, throw an explicit exception so callers never confuse missing data with empty file content.

### Non-Functional Requirements
1. **Concurrency (High Read Throughput):** Real-world file system workloads are overwhelmingly read-heavy, with more than 90% of requests consisting of `ls` and `readContentFromFile` calls. The design should allow many reader threads to execute in parallel without blocking each other, while serializing write operations (`mkdir` and `addContentToFile`) so structural updates stay atomic.
2. **Time Complexity Targets:**
   - **Path resolution:** Resolving a path should run in `O(L)` time, where `L` is the path depth (the number of non-empty slash-separated segments).
   - **Directory listing:** Listing a directory should run in `O(K)` time when children are maintained in a sorted tree map (where `K` is the number of direct children), avoiding the `O(K log K)` sort penalty on every `ls` call.
   - **File append:** Appending text should run in `O(L + S)` time, where `L` is the depth needed to locate or create the file and `S` is the length of the appended string.
3. **Structural Invariants (Collision Safety):** Within any single parent directory, a name cannot simultaneously belong to both a directory and a file. Enforcing this invariant prevents ambiguous path lookups and ensures that attempting to create `/a/b` as a directory when `/a/b` is already a file fails loudly instead of silently overwriting data.

---

## 🏛️ Phase 2: Core Domain Contracts

```csharp
public interface INode
{
    string Name { get; }
    string FullPath { get; }
    DateTime LastModifiedUtc { get; }
    bool IsDirectory { get; }
}

public interface IFileSystem
{
    IReadOnlyList<string> Ls(string path);
    void Mkdir(string path);
    void AddContentToFile(string filePath, string content);
    string ReadContentFromFile(string filePath);
}
```

---

Once the domain interfaces are locked in, the next step is visualizing how nodes connect in memory. Because directories can contain both files and nested subdirectories, a tree structure lets every node share a single `INode` contract while keeping leaf content storage separate from child-lookup logic. That separation also makes collision checks straightforward: each `DirectoryNode` owns a single map of child names to `INode` references, so a lookup immediately tells you whether a name already belongs to a file or a directory.

## 🏛️ Phase 3: Class & Tree Modeling

### Trie / Composite Structure
```mermaid
flowchart TD
    Root["/ (Root Directory)"]
    Etc["etc (Directory)"]
    Var["var (Directory)"]
    Home["home (Directory)"]
    Log["log (Directory)"]
    AppLog["app.log (File)"]
    Config["hosts (File)"]

    Root --> Etc
    Root --> Var
    Root --> Home
    Etc --> Config
    Var --> Log
    Log --> AppLog
```

### Domain Class Diagram
```mermaid
classDiagram
    direction TB

    class INode {
        <<interface>>
        +string Name
        +string FullPath
        +DateTime LastModifiedUtc
        +bool IsDirectory
    }

    class FileNode {
        -StringBuilder _content
        +Append(string text)
        +Read() string
    }

    class DirectoryNode {
        -SortedDictionary~string, INode~ _children
        +GetChild(string name) INode
        +GetOrCreateDirectory(string name) DirectoryNode
        +GetOrCreateFile(string name) FileNode
        +ListChildren() List~string~
    }

    class InMemoryFileSystem {
        -DirectoryNode _root
        -ReaderWriterLockSlim _rwLock
        +Ls(string path) List~string~
        +Mkdir(string path)
        +AddContentToFile(string path, string content)
        +ReadContentFromFile(string path) string
    }

    INode <|.. FileNode
    INode <|.. DirectoryNode
    DirectoryNode o-- INode : contains
    InMemoryFileSystem *-- DirectoryNode : root
```

---

With the class hierarchy modeled, we need to make two engineering choices that determine how the system behaves under real load: how to traverse paths cleanly and how to coordinate concurrent threads. In a read-heavy system where more than 90% of calls are `ls` or `readContentFromFile`, a coarse mutex forces every reader to wait in a single-file line even though nobody is modifying the tree. Using `ReaderWriterLockSlim` lets concurrent readers share access simultaneously while still giving writers an exclusive lock to prevent half-created directories or corrupted child maps.

## 🏛️ Phase 4: Patterns & Concurrency Architecture

1. **Composite Pattern (`INode`):** The Composite pattern lets the file system treat individual files (`FileNode`) and nested containers (`DirectoryNode`) through one shared interface. Because both node types implement `INode`, traversal code can walk down any path uniformly without scattering special-case type checks across every lookup step.
2. **Trie Path Resolution:** Splitting an absolute path string on `/` turns it into an ordered sequence of edge labels from `_root` to the target node. Each step looks up only the next segment inside the current directory, which avoids duplicating full path prefixes and naturally supports prefix sharing across sibling files and subdirectories.
3. **ReaderWriterLockSlim (Multi-Reader, Single-Writer):** Read operations (`Ls` and `ReadContentFromFile`) acquire a shared read lock via `EnterReadLock()`, allowing many threads to read concurrently with minimal contention. Write operations (`Mkdir` and `AddContentToFile`) acquire an exclusive write lock via `EnterWriteLock()`, guaranteeing atomic updates and preventing race conditions such as two threads simultaneously creating colliding file and directory nodes with the same name.

> [!NOTE]
> **Interview Talk Track — Evolving Beyond a Global Lock:** A single global `ReaderWriterLockSlim` is ideal for read-heavy workloads (>90% reads), because readers never block each other. However, if an interviewer pushes on heavy concurrent writes (for example, thousands of threads simultaneously appending to unrelated log files under `/var/log` and `/home/app`), explain that a global write lock becomes a bottleneck. The natural evolution is **per-directory or path-level locking** (often called lock striping or hand-over-hand lock coupling): acquire a shared read lock on `_root` and each intermediate directory only while resolving the next child, release parent locks as you descend, and acquire an exclusive write lock only on the target parent directory or leaf `FileNode`. Always note the deadlock rule: when an operation must lock multiple nodes (such as moving or renaming a file), acquire locks in a strict canonical order (for example, sorted by full path or ascending node ID) to eliminate lock-order inversions.

---

Now that the patterns, collision guards, and locking boundaries are clear, let us translate the design into production-ready code. The C# implementation uses `ReaderWriterLockSlim` and `SortedDictionary<string, INode>` to maximize read throughput and keep directory listings pre-sorted, while the Python counterpart demonstrates the same Composite and Trie architecture with idiomatic typing and context-managed locking. Pay special attention to path parsing and node creation guards, as those are the exact places where subtle bugs—like duplicate slashes, trailing slashes, or file-vs-directory collisions—tend to appear in live interviews.

## 🏛️ Phase 5: Production-Ready Idiomatic Implementations

### C# (.NET 8 / 9) Primary Implementation

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;

namespace InMemoryFileSystemEngine;

public interface INode
{
    string Name { get; }
    string FullPath { get; }
    DateTime LastModifiedUtc { get; }
    bool IsDirectory { get; }
}

public class FileNode : INode
{
    public string Name { get; }
    public string FullPath { get; }
    public DateTime LastModifiedUtc { get; private set; }
    public bool IsDirectory => false;

    private readonly StringBuilder _content = new();

    public FileNode(string name, string fullPath)
    {
        Name = name ?? throw new ArgumentNullException(nameof(name));
        FullPath = fullPath ?? throw new ArgumentNullException(nameof(fullPath));
        LastModifiedUtc = DateTime.UtcNow;
    }

    public void AppendContent(string content)
    {
        _content.Append(content);
        LastModifiedUtc = DateTime.UtcNow;
    }

    public string ReadContent() => _content.ToString();
}

public class DirectoryNode : INode
{
    public string Name { get; }
    public string FullPath { get; }
    public DateTime LastModifiedUtc { get; private set; }
    public bool IsDirectory => true;

    // SortedDictionary keeps keys in lexicographical order so ListChildren() returns in O(K) without sorting,
    // at the cost of O(log K) insert/lookup compared to O(1) average for Dictionary.
    private readonly SortedDictionary<string, INode> _children = new(StringComparer.Ordinal);

    public DirectoryNode(string name, string fullPath)
    {
        Name = name ?? throw new ArgumentNullException(nameof(name));
        FullPath = fullPath ?? throw new ArgumentNullException(nameof(fullPath));
        LastModifiedUtc = DateTime.UtcNow;
    }

    public INode? GetChild(string name) => _children.GetValueOrDefault(name);

    public DirectoryNode GetOrCreateDirectory(string name)
    {
        if (_children.TryGetValue(name, out var existing))
        {
            if (existing is DirectoryNode dir) return dir;
            throw new InvalidOperationException($"Cannot create directory '{name}'. A file with this name already exists.");
        }

        var childPath = FullPath == "/" ? $"/{name}" : $"{FullPath}/{name}";
        var newDir = new DirectoryNode(name, childPath);
        _children[name] = newDir;
        LastModifiedUtc = DateTime.UtcNow;
        return newDir;
    }

    public FileNode GetOrCreateFile(string name)
    {
        if (_children.TryGetValue(name, out var existing))
        {
            if (existing is FileNode file) return file;
            throw new InvalidOperationException($"Cannot create file '{name}'. A directory with this name already exists.");
        }

        var childPath = FullPath == "/" ? $"/{name}" : $"{FullPath}/{name}";
        var newFile = new FileNode(name, childPath);
        _children[name] = newFile;
        LastModifiedUtc = DateTime.UtcNow;
        return newFile;
    }

    public IReadOnlyList<string> ListChildren() => _children.Keys.ToList();
}

public class InMemoryFileSystem : IDisposable
{
    private readonly DirectoryNode _root = new("/", "/");
    private readonly ReaderWriterLockSlim _rwLock = new(LockRecursionPolicy.NoRecursion);

    public IReadOnlyList<string> Ls(string path)
    {
        _rwLock.EnterReadLock();
        try
        {
            var node = ResolveNode(path);
            if (node == null)
                throw new DirectoryNotFoundException($"Path '{path}' does not exist.");

            if (!node.IsDirectory)
            {
                // LeetCode 588 specification: If file, return just the file name
                return new List<string> { node.Name };
            }

            var dir = (DirectoryNode)node;
            return dir.ListChildren();
        }
        finally
        {
            _rwLock.ExitReadLock();
        }
    }

    public void Mkdir(string path)
    {
        _rwLock.EnterWriteLock();
        try
        {
            var segments = ParsePath(path);
            var current = _root;

            foreach (var segment in segments)
            {
                current = current.GetOrCreateDirectory(segment);
            }
        }
        finally
        {
            _rwLock.ExitWriteLock();
        }
    }

    public void AddContentToFile(string filePath, string content)
    {
        _rwLock.EnterWriteLock();
        try
        {
            var segments = ParsePath(filePath);
            if (segments.Count == 0)
                throw new ArgumentException("Invalid file path.", nameof(filePath));

            var fileName = segments[^1];
            var current = _root;

            // Traverse or create parent directories
            for (var i = 0; i < segments.Count - 1; i++)
            {
                current = current.GetOrCreateDirectory(segments[i]);
            }

            var fileNode = current.GetOrCreateFile(fileName);
            fileNode.AppendContent(content);
        }
        finally
        {
            _rwLock.ExitWriteLock();
        }
    }

    public string ReadContentFromFile(string filePath)
    {
        _rwLock.EnterReadLock();
        try
        {
            var node = ResolveNode(filePath);
            if (node == null)
                throw new FileNotFoundException($"File '{filePath}' not found.");

            if (node is not FileNode file)
                throw new InvalidOperationException($"Path '{filePath}' is a directory, not a file.");

            return file.ReadContent();
        }
        finally
        {
            _rwLock.ExitReadLock();
        }
    }

    private INode? ResolveNode(string path)
    {
        var segments = ParsePath(path);
        if (segments.Count == 0) return _root;

        INode current = _root;
        foreach (var segment in segments)
        {
            if (current is not DirectoryNode dir)
                return null;

            var child = dir.GetChild(segment);
            if (child == null)
                return null;

            current = child;
        }

        return current;
    }

    private static List<string> ParsePath(string path)
    {
        if (string.IsNullOrWhiteSpace(path)) return new List<string>();
        // RemoveEmptyEntries normalizes leading/trailing slashes ("/a/b/") and consecutive slashes ("/a//b").
        // Note: "." and ".." relative traversal segments are not resolved here; if required, run a stack-based
        // canonicalization pass (skip "." and pop on "..") before descending the tree.
        return path.Split('/', StringSplitOptions.RemoveEmptyEntries).ToList();
    }

    public void Dispose()
    {
        _rwLock.Dispose();
    }
}
```

---

### Python (3.11+) Secondary Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime, timezone
import threading
from typing import Dict, List, Optional

class INode(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def full_path(self) -> str:
        pass

    @property
    @abstractmethod
    def is_directory(self) -> bool:
        pass

class FileNode(INode):
    def __init__(self, name: str, full_path: str):
        self._name = name
        self._full_path = full_path
        self._content: List[str] = []
        self.last_modified = datetime.now(timezone.utc)

    @property
    def name(self) -> str:
        return self._name

    @property
    def full_path(self) -> str:
        return self._full_path

    @property
    def is_directory(self) -> bool:
        return False

    def append_content(self, content: str) -> None:
        self._content.append(content)
        self.last_modified = datetime.now(timezone.utc)

    def read_content(self) -> str:
        return "".join(self._content)

class DirectoryNode(INode):
    def __init__(self, name: str, full_path: str):
        self._name = name
        self._full_path = full_path
        self._children: Dict[str, INode] = {}
        self.last_modified = datetime.now(timezone.utc)

    @property
    def name(self) -> str:
        return self._name

    @property
    def full_path(self) -> str:
        return self._full_path

    @property
    def is_directory(self) -> bool:
        return True

    def get_child(self, name: str) -> Optional[INode]:
        return self._children.get(name)

    def get_or_create_directory(self, name: str) -> DirectoryNode:
        existing = self._children.get(name)
        if existing:
            if isinstance(existing, DirectoryNode):
                return existing
            raise ValueError(f"Path component '{name}' is an existing file, not a directory.")

        child_path = f"/{name}" if self._full_path == "/" else f"{self._full_path}/{name}"
        new_dir = DirectoryNode(name, child_path)
        self._children[name] = new_dir
        self.last_modified = datetime.now(timezone.utc)
        return new_dir

    def get_or_create_file(self, name: str) -> FileNode:
        existing = self._children.get(name)
        if existing:
            if isinstance(existing, FileNode):
                return existing
            raise ValueError(f"Path component '{name}' is an existing directory, not a file.")

        child_path = f"/{name}" if self._full_path == "/" else f"{self._full_path}/{name}"
        new_file = FileNode(name, child_path)
        self._children[name] = new_file
        self.last_modified = datetime.now(timezone.utc)
        return new_file

    def list_children(self) -> List[str]:
        return sorted(self._children.keys())

class InMemoryFileSystem:
    def __init__(self):
        self._root = DirectoryNode("/", "/")
        # Python's stdlib does not ship a built-in reader-writer lock, so RLock provides a safe baseline.
        # Under heavy concurrent reads (>90%), swap in a custom RW lock or per-directory locks.
        self._lock = threading.RLock()

    def ls(self, path: str) -> List[str]:
        with self._lock:
            node = self._resolve_node(path)
            if not node:
                raise FileNotFoundError(f"Path '{path}' not found.")

            if not node.is_directory:
                return [node.name]

            assert isinstance(node, DirectoryNode)
            return node.list_children()

    def mkdir(self, path: str) -> None:
        with self._lock:
            segments = self._parse_path(path)
            curr = self._root
            for segment in segments:
                curr = curr.get_or_create_directory(segment)

    def add_content_to_file(self, file_path: str, content: str) -> None:
        with self._lock:
            segments = self._parse_path(file_path)
            if not segments:
                raise ValueError("Invalid file path.")

            file_name = segments[-1]
            curr = self._root

            for segment in segments[:-1]:
                curr = curr.get_or_create_directory(segment)

            file_node = curr.get_or_create_file(file_name)
            file_node.append_content(content)

    def read_content_from_file(self, file_path: str) -> str:
        with self._lock:
            node = self._resolve_node(file_path)
            if not node:
                raise FileNotFoundError(f"File '{file_path}' not found.")
            if node.is_directory or not isinstance(node, FileNode):
                raise ValueError(f"Path '{file_path}' is a directory, not a file.")
            return node.read_content()

    def _resolve_node(self, path: str) -> Optional[INode]:
        segments = self._parse_path(path)
        if not segments:
            return self._root

        curr: INode = self._root
        for segment in segments:
            if not curr.is_directory or not isinstance(curr, DirectoryNode):
                return None
            child = curr.get_child(segment)
            if not child:
                return None
            curr = child
        return curr

    @staticmethod
    def _parse_path(path: str) -> List[str]:
        if not path:
            return []
        # Filtering empty segments normalizes trailing slashes ("/a/b/") and duplicate slashes ("/a//b").
        # For "." and ".." traversal support, canonicalize with a stack before tree resolution.
        return [seg for seg in path.split("/") if seg]
```

---

## 🏛️ Phase 6: Extensibility Drill & Edge Cases

| Edge Case | Failure Mode / Trap | Production Solution |
| :--- | :--- | :--- |
| **Root Directory Query (`ls("/")`)** | Returns empty string or crashes with index-out-of-bounds. | `ParsePath("/")` returns empty list; resolves directly to `_root` and returns its direct sorted children. |
| **Name Collision (File vs Dir)** | Attempting to `mkdir("/a/b")` when `/a/b` already exists as a text file. | Guard assertion throws `InvalidOperationException` explicitly stating type collision. |
| **Deep Directory Traversal in `addContentToFile`** | File path `/a/b/c/d.txt` specified where parent directories `/a/b/c` do not yet exist. | Pre-traversal loop automatically invokes `GetOrCreateDirectory()` for all parent segments `[0 ... N - 2]`. |
| **Relative Paths & Canonicalization** | Path containing `..`, `.`, trailing slashes (`/a/b/`), or duplicate slashes (`/a//b`). | `StringSplitOptions.RemoveEmptyEntries` (and filtering empty strings in Python) automatically collapses trailing and duplicate slashes. For `.` and `..`, prepend a stack-based normalization step: ignore `.` and pop the previous segment on `..` (stopping safely at root `/`) before tree lookup. |
| **Gigabyte File Streams** | Buffering gigabyte strings in memory causes Out-Of-Memory (OOM) errors. | Replace `StringBuilder` with chunked 64KB byte pages or `Stream` interface. |
