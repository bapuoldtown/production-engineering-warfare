# 3-Day Staff Backend Design Interview Sprint

> Dedicated to Lord Khatu Shyam. Learn deeply, design correctly, share generously.
> **Status:** Interview exercises and reference heuristics; examples are not claimed to have been executed.

## Goal and time budget

**3 days, 60 minutes/day (3 hours core total).** Optional 30-minute lab per day. Each day is ONE business scenario, ONE data model, ONE Python low-level design, tested through **easy / medium / hard** interview rounds. Deliberately optimize for pattern recognition, not topic completeness.

### Reusable 6-step answer framework (apply to every interview)
1. Clarify actors, operations, expected scale, top 2 access patterns.
2. State 2–3 **invariants** (what must never happen).
3. Define entities and cardinality; identify PK, FK, UNIQUE, CHECK and functional dependencies.
4. Normalize to 3NF by default; selectively denormalize for a measured read bottleneck.
5. Separate LLD domain entities, orchestration/service layer, persistence ports, and external adapters; code one happy path and one failure test.
6. Defend race conditions, indexes, isolation, idempotency, evolution, and observability.

## Timed drill: 60 minutes per day
- **Easy (12 min):** basic entities, 1NF/2NF/3NF, UML-style classes, simple operation.
- **Medium (18 min):** query and index, SOLID design, state transition and tests.
- **Hard (22 min):** concurrent writes, consistency, denormalization and failure recovery.
- **Teach-back (8 min):** say the invariants, one rejected alternative, one bottleneck, and its measurable trigger.

## Day 1 — Orders + inventory (transactional correctness)
**Easy:** Model customers, products, orders, order_items; order 1:N items; preserve purchased unit_price as a snapshot. Implement `Order.add_item(product_id, qty, price)`. Explain repeated product columns as a 1NF smell, and catalog price duplication as intentional historical snapshot, not accidental redundancy.
**Medium:** Write DDL with FK, CHECK(qty>0), UNIQUE(order_id,product_id) *only if merged lines are a business rule*, and indexes on orders(customer_id,created_at DESC). LLD: `CheckoutService`, `InventoryRepository`, `OrderRepository`, `PaymentGateway` injected by interface. State: CREATED -> RESERVED -> PAID/CANCELLED.
**Hard:** Concurrent purchases of last stock. Require non-negative inventory and idempotent checkout. In PostgreSQL, an atomic conditional update is a useful starting point:
```sql
UPDATE inventory
SET available = available - :qty
WHERE product_id = :product_id AND available >= :qty
RETURNING available;
```
If no row returns, reject insufficient stock. Deduplicate retries with UNIQUE(customer_id,idempotency_key) and define behavior for in-progress requests. Discuss payment gateway ambiguity and compensation; do **not** hold a DB transaction open across a payment network call. Explain how an outbox supports reliable downstream events after commit.
**Checkpoint:** Can you explain why an item price snapshot is safe, while duplicating customer email across every order might create update anomalies?

## Day 2 — Ride booking + driver allocation (relationships and concurrency)
**Easy:** Model riders, drivers, vehicles, ride_requests, rides, and ride_status_events. Decide whether history uses normalized events or only mutable ride state; show 1:N ride to events.
**Medium:** Design `MatchingStrategy` (nearest/least busy), `RideService`, repository protocols, `assign_driver(request_id)`. Define WAITING -> ASSIGNED -> STARTED -> COMPLETED/CANCELLED. Index ride_requests(status,created_at); for location, explain when PostGIS GiST spatial index is justified.
**Hard:** Two riders race to book one driver. Design a reservation/lease with expiry and fencing or conditional assignment plus DB constraints; explain why a read-then-write is unsafe. Handle driver app retries, late GPS, out-of-order events, at-least-once delivery, and stale matching results.
**Checkpoint:** Contrast a normalized ride event log with a denormalized current-driver-location read model and its freshness tradeoff.

## Day 3 — Wallet + ledger (Staff-level consistency)
**Easy:** Model wallets, transfers, and immutable ledger_entries (at minimum debit and credit entries). State conservation of money as an invariant. Explain why account balances are derived from ledger entries and whether to cache/materialize them.
**Medium:** Design `TransferService`, `LedgerRepository`, `BalanceRepository`, `IdempotencyRepository`; transactionally persist a transfer, paired ledger entries, and balance updates. Use stable unique transfer/idempotency keys. Show transitions PENDING -> POSTED/FAILED.
**Hard:** Implement atomic same-DB transfer with lock ordering (or carefully conditioned updates) and a single transaction. Defend SERIALIZABLE vs row locks; no negative balances, no duplicate transfer on retries, correct reversal via compensating entries. Then explain what changes when debit/credit live on distinct shards: outbox, inbox deduplication, saga orchestration, transient pending states, reconciliation, and no globally atomic commit without a stronger coordination mechanism.
**Checkpoint:** Why is writing an append-only ledger + cached balance sometimes preferable to updating balance alone? What is the failure mode on cross-shard transfer?

## Normalization and denormalization cheat sheet
| Pattern | Default | Break it when | Risk and mitigation |
|---|---|---|---|
| 1NF | Atomic/repeating-group-free columns | JSON for genuinely flexible attributes | Harder constraints and searching |
| 2NF | No partial dependency on composite key | Typically keep normalized | Duplicate data / update anomalies |
| 3NF | No transitive dependency between non-keys | Read throughput or required snapshot | Stale copies; explicit ownership |
| Historical snapshot | Copy immutable sale-time price/address as needed | Business history must survive reference edits | Storage and schema versioning |
| Materialized count/balance | Derive from source of truth | Measured read/query cost | Transactional update or async rebuild |
| CQRS read model | Write normalized / read optimized | Many competing read patterns | Eventual consistency, replay, lag |
| Index | Based on actual WHERE/JOIN/ORDER BY | Query plan justifies it | Write amplification, storage cost |

**Important:** Do not equate all deliberate duplication with poor normalization. Specify which attribute is a snapshot, cache, derived projection or authoritative source.

## Staff-level evaluation rubric (20 points)
- Requirements, invariants and business edge cases: **4**
- Relational model, constraints, normalization choice: **4**
- LLD interfaces, testability and maintainability: **4**
- Concurrency, retries, transaction correctness: **4**
- Index/query explanation, scale tradeoffs, monitoring: **4**

**Target:** 16+/20 without hints; 18+/20 with a coherent tradeoff defense.

## Exact practice protocol
Answer the **easy** question first without reading hints. Write 4–8 schema lines plus a small class/interface sketch. I evaluate, then present **medium**, then **hard** using the same scenario. After each day: one-page revision of entities → constraints → class graph → race → tradeoff. Only publish test outputs after they have actually run.

The original [21-day deep curriculum](README.md) remains available for optional follow-up; this three-day version is the interview-first fast path.
