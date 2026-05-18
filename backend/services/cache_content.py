"""缓存测试用大文本内容 (~8000+ tokens)"""

# 使用一段足够长的公共领域文本来填充缓存
# 这段文本约 8000-9000 tokens，用于测试 prompt caching
CACHE_TEST_CONTENT = """
The following is a comprehensive technical reference document used for cache behavior testing.

Chapter 1: Foundations of Distributed Systems

A distributed system is a collection of independent computers that appears to its users as a single coherent system. The key characteristics include: concurrency of components, lack of a global clock, and independent failure of components.

The CAP theorem, proposed by Eric Brewer in 2000, states that it is impossible for a distributed data store to simultaneously provide more than two out of the following three guarantees: Consistency (every read receives the most recent write or an error), Availability (every request receives a non-error response, without the guarantee that it contains the most recent write), and Partition tolerance (the system continues to operate despite an arbitrary number of messages being dropped or delayed by the network between nodes).

Consensus algorithms form the backbone of distributed systems. Paxos, proposed by Leslie Lamport in 1989, was one of the first consensus algorithms proven to be correct. However, its complexity led to the development of Raft by Diego Ongaro and John Ousterhout in 2014, which was designed to be more understandable while providing the same guarantees.

Chapter 2: Network Protocols and Communication

The OSI model defines seven layers of networking: Physical, Data Link, Network, Transport, Session, Presentation, and Application. Each layer serves a specific function and communicates with the layers directly above and below it.

TCP (Transmission Control Protocol) provides reliable, ordered, and error-checked delivery of a stream of bytes between applications running on hosts communicating via an IP network. It is one of the main protocols of the Internet protocol suite. TCP is connection-oriented, meaning a connection between client and server is established before data can be sent.

UDP (User Datagram Protocol) is a simpler, connectionless Internet protocol. Unlike TCP, UDP does not guarantee delivery, ordering, or data integrity. This makes it suitable for applications where speed is more important than reliability, such as video streaming, online gaming, and DNS lookups.

HTTP/2 introduced several improvements over HTTP/1.1, including multiplexing (multiple requests over a single connection), header compression, server push, and stream prioritization. HTTP/3 further improves upon this by using QUIC instead of TCP as the transport protocol, reducing connection establishment latency.

Chapter 3: Database Systems and Storage

Relational databases organize data into tables with rows and columns, enforcing relationships through foreign keys. SQL (Structured Query Language) is the standard language for interacting with relational databases. ACID properties (Atomicity, Consistency, Isolation, Durability) ensure reliable transaction processing.

NoSQL databases emerged to address limitations of relational databases in handling large volumes of unstructured data. Categories include: Document stores (MongoDB, CouchDB), Key-value stores (Redis, DynamoDB), Column-family stores (Cassandra, HBase), and Graph databases (Neo4j, Amazon Neptune).

The concept of eventual consistency is fundamental to many distributed databases. It guarantees that, given enough time without new updates, all replicas will converge to the same value. This is a weaker guarantee than strong consistency but allows for higher availability and partition tolerance.

B-trees and LSM-trees are the two primary data structures used in database storage engines. B-trees are optimized for read-heavy workloads and are used in most relational databases. LSM-trees (Log-Structured Merge-trees) are optimized for write-heavy workloads and are used in databases like Cassandra and RocksDB.

Chapter 4: Operating Systems and Process Management

Modern operating systems manage hardware resources and provide services for application software. Key responsibilities include process management, memory management, file system management, device management, and security.

Virtual memory allows the operating system to use disk storage as an extension of RAM, enabling programs to use more memory than physically available. Page tables map virtual addresses to physical addresses, and the Translation Lookaside Buffer (TLB) caches recent translations for performance.

Process scheduling algorithms determine which process runs on the CPU at any given time. Common algorithms include First-Come-First-Served (FCFS), Shortest Job First (SJF), Round Robin (RR), and Completely Fair Scheduler (CFS) used in Linux.

Inter-process communication (IPC) mechanisms include pipes, message queues, shared memory, semaphores, and sockets. Each has different trade-offs in terms of performance, complexity, and use cases.

Chapter 5: Cryptography and Security

Symmetric encryption uses the same key for both encryption and decryption. AES (Advanced Encryption Standard) is the most widely used symmetric encryption algorithm, supporting key sizes of 128, 192, and 256 bits.

Asymmetric encryption uses a pair of keys: a public key for encryption and a private key for decryption. RSA and Elliptic Curve Cryptography (ECC) are the most common asymmetric algorithms. ECC provides equivalent security to RSA with smaller key sizes.

Hash functions produce a fixed-size output from variable-size input. Cryptographic hash functions must be: pre-image resistant, second pre-image resistant, and collision resistant. SHA-256 and SHA-3 are widely used cryptographic hash functions.

TLS (Transport Layer Security) provides encrypted communication over networks. The TLS handshake establishes a secure connection through: client hello, server hello, certificate exchange, key exchange, and finished messages.

Chapter 6: Machine Learning and Artificial Intelligence

Supervised learning algorithms learn from labeled training data to make predictions. Common algorithms include linear regression, logistic regression, decision trees, random forests, support vector machines, and neural networks.

Deep learning uses artificial neural networks with multiple layers to learn hierarchical representations of data. Convolutional Neural Networks (CNNs) excel at image processing, while Recurrent Neural Networks (RNNs) and Transformers are designed for sequential data.

The Transformer architecture, introduced in the paper "Attention Is All You Need" (2017), revolutionized natural language processing. Key components include self-attention mechanisms, positional encoding, and feed-forward networks. This architecture forms the basis of models like BERT, GPT, and Claude.

Reinforcement learning trains agents to make decisions by interacting with an environment. The agent receives rewards or penalties based on its actions and learns to maximize cumulative reward. Key concepts include: states, actions, rewards, policies, and value functions.

Chapter 7: Software Engineering Practices

Version control systems track changes to source code over time. Git, created by Linus Torvalds in 2005, is the most widely used distributed version control system. Key concepts include commits, branches, merges, and rebases.

Continuous Integration (CI) is the practice of frequently merging code changes into a shared repository, with automated builds and tests running on each merge. Continuous Deployment (CD) extends this by automatically deploying code that passes all tests to production.

Design patterns are reusable solutions to common software design problems. The Gang of Four (GoF) patterns are categorized into: Creational (Factory, Singleton, Builder), Structural (Adapter, Decorator, Proxy), and Behavioral (Observer, Strategy, Command).

Microservices architecture decomposes applications into small, independently deployable services. Each service runs in its own process, communicates via lightweight protocols (usually HTTP/REST or gRPC), and can be developed, deployed, and scaled independently.

Chapter 8: Cloud Computing and Infrastructure

Infrastructure as a Service (IaaS) provides virtualized computing resources over the internet. Platform as a Service (PaaS) provides a platform for developing and deploying applications. Software as a Service (SaaS) delivers software applications over the internet.

Container orchestration platforms like Kubernetes manage the deployment, scaling, and operation of containerized applications. Key concepts include pods, services, deployments, and namespaces.

Serverless computing allows developers to build and run applications without managing servers. Functions are executed in response to events and automatically scale based on demand. AWS Lambda, Google Cloud Functions, and Azure Functions are popular serverless platforms.

Chapter 9: Data Structures and Algorithms

Fundamental data structures include arrays, linked lists, stacks, queues, hash tables, trees, and graphs. Each has different time and space complexity characteristics for common operations like insertion, deletion, and search.

Sorting algorithms arrange elements in a specific order. Comparison-based sorts (quicksort, mergesort, heapsort) have a lower bound of O(n log n). Non-comparison sorts (counting sort, radix sort, bucket sort) can achieve O(n) time complexity under certain conditions.

Graph algorithms solve problems on graph structures. Breadth-First Search (BFS) and Depth-First Search (DFS) are fundamental traversal algorithms. Dijkstra's algorithm finds shortest paths, while Kruskal's and Prim's algorithms find minimum spanning trees.

Dynamic programming solves complex problems by breaking them into overlapping subproblems. Key characteristics include optimal substructure and overlapping subproblems. Common examples include the knapsack problem, longest common subsequence, and matrix chain multiplication.

Chapter 10: Compiler Design and Programming Languages

Compilers translate source code into machine code through several phases: lexical analysis, syntax analysis, semantic analysis, intermediate code generation, optimization, and code generation.

Type systems classify values and expressions into types to prevent certain programming errors. Static type systems check types at compile time (Java, C++, Rust), while dynamic type systems check at runtime (Python, JavaScript, Ruby).

Garbage collection automatically manages memory by identifying and reclaiming objects that are no longer in use. Common algorithms include mark-and-sweep, reference counting, and generational collection.

Functional programming emphasizes immutability, pure functions, and higher-order functions. Key concepts include closures, currying, monads, and lazy evaluation. Languages like Haskell, Erlang, and Clojure are primarily functional.

Chapter 11: Computer Architecture

The von Neumann architecture consists of a processing unit, control unit, memory, and input/output mechanisms. Modern processors extend this with caches, pipelines, and multiple cores.

Cache hierarchies (L1, L2, L3) reduce memory access latency by storing frequently accessed data closer to the processor. Cache coherence protocols ensure consistency across multiple caches in multiprocessor systems.

Instruction-level parallelism (ILP) techniques include pipelining, superscalar execution, out-of-order execution, and branch prediction. These allow processors to execute multiple instructions simultaneously.

SIMD (Single Instruction, Multiple Data) extensions like SSE and AVX allow processors to perform the same operation on multiple data points simultaneously, accelerating tasks like image processing and scientific computing.

Chapter 12: Quantum Computing

Quantum bits (qubits) can exist in superposition, representing both 0 and 1 simultaneously. This property, combined with entanglement and interference, enables quantum computers to solve certain problems exponentially faster than classical computers.

Quantum algorithms like Shor's algorithm (for factoring large numbers) and Grover's algorithm (for searching unsorted databases) demonstrate quantum speedup. Shor's algorithm threatens current public-key cryptography systems.

Quantum error correction is essential for practical quantum computing. Quantum decoherence and noise cause errors in quantum computations. Surface codes and other error-correcting codes protect quantum information from these errors.

Current quantum computing platforms include superconducting qubits (IBM, Google), trapped ions (IonQ, Honeywell), and photonic systems (Xanadu, PsiQuantum). Each approach has different trade-offs in terms of coherence time, gate fidelity, and scalability.

This document serves as a comprehensive reference for testing prompt caching behavior in AI language model APIs. The content is designed to be sufficiently long to trigger cache creation while remaining coherent and technically accurate.
""".strip()
