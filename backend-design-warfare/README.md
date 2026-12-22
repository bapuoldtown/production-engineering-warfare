# Backend Design Warfare — Staff Backend Engineering

> Dedicated to Lord Khatu Shyam. Learn deeply, design correctly, share generously.

A practical, public, interview-revision curriculum covering **data modelling + low-level design (LLD)** in Python/PostgreSQL. All example code is instructional, not claimed as locally executed evidence.

## Daily contract (60–75 minutes)

| Block | Time | Deliverable |
|---|---:|---|
| Easy | 15 min | Entities, keys, relationships, functional dependencies, 1NF–3NF |
| Medium | 20 min | SQL DDL/constraints/indexes + Python LLD with testable interfaces |
| Hard | 25 min | Concurrency, correctness, scaling, tradeoffs |
| Review | 10–15 min | Explain 2 decisions, 1 alternative, 1 failure mode |

One integrated **data-model question + LLD question**, explored at three difficulty levels. Try questions before reading reference answers. Answer in terms of **invariants, access patterns, relationships, consistency, changeability, operability**.

## 21-day map

| Day | Domain | Data modelling focus | LLD focus |
|---|---|---|---|
| 01 | E-commerce order | 1NF/2NF/3NF, order lines, price snapshot | Order service and repositories |
| 02 | Library lending | cardinality, uniqueness, borrowing history | State and policy objects |
| 03 | User profiles | optional attributes and constraints | Validation, encapsulation |
| 04 | Payment gateway | immutable money events | Strategy and idempotency |
| 05 | Appointment booking | intervals and uniqueness | Booking service |
| 06 | Ride dispatch | geospatial relationships | Interfaces and selection strategy |
| 07 | Catalog | read-model denormalization | Cache and repository boundaries |
| 08 | Social following | many-to-many edges | Event-driven notifications |
| 09 | Shopping cart | mutable and immutable models | Aggregate boundary |
| 10 | Inventory | atomic decrement, locking | Concurrent inventory allocator |
| 11 | Wallet | ledger, balance projection | Transfer orchestrator |
| 12 | Subscription billing | temporal validity | State machines |
| 13 | Order outbox | transactional messaging | Publisher and dispatcher |
| 14 | Audit history | append-only event schema | Command and audit decorators |
| 15 | Shipment tracking | event ordering | Event consumer |
| 16 | Multi-tenant SaaS | tenant isolation | Tenant-aware repository |
| 17 | Partitioned events | retention and partition keys | Batch ingestion |
| 18 | Distributed rate limit | counters and hot keys | Token bucket |
| 19 | Ticketing | oversell invariants | Reservation state machine |
| 20 | Banking transfer | cross-shard integrity | Saga coordinator |
| 21 | Staff mock interview | requirements-driven schema design | End-to-end defendable design |

## Core revision checklist

- **1NF**: columns contain atomic values for the chosen relational model; no repeating groups.
- **2NF**: in 1NF; every non-key attribute depends on the entire candidate key (not part of a composite key).
- **3NF**: in 2NF; no transitive dependency of a non-prime attribute on a key via another non-key attribute. Practical interview heuristic: non-key facts belong to the entity they describe.
- **BCNF**: for every non-trivial functional dependency X → Y, X is a superkey.
- **Denormalize deliberately** for validated read needs; document ownership, update mechanism, inconsistency window, repair and observability.
- **Indexes** follow real predicates, join patterns and sorting; costs include write amplification and storage.
- **LLD**: responsibilities, invariants, boundaries, interfaces, dependency inversion, state transitions, errors, tests.
- **Staff answers**: state SLOs and load, quantify hotspots, explain transactions and failure recovery; never wave away consistency with 'use Kafka'.

## Mission links

- [Day 01 — Orders: exercise](missions/day-01-orders.md)
- [Day 01 — reference solution](solutions/day-01-orders-reference.md)

## Lab baseline

PostgreSQL 17 (Docker) + Python 3.10+ + pytest. Examples are **unexecuted** until verified on your machine. Keep actual terminal output, EXPLAIN plans, test results, and corrections under an evidence directory when tested. Do not present predicted outputs as observations.

## Contribution standard

1. Problem statement and requirements
2. Entities / relationships / cardinalities / functional dependencies
3. Normalized DDL, constraints, indexes, representative queries
4. Python LLD API, composition, failure handling
5. Tests (including adversarial concurrency)
6. Denormalization decision record
7. Expected vs observed evidence
8. Staff/Principal follow-up questions and decision rubric
