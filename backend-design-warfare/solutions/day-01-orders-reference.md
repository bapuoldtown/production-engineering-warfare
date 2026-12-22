# Day 01 — Reference Design (read after attempting)

**Important:** This is an instructional solution, **not tested local evidence**. Run it in an isolated test database; refine before production use.

## Relational model

```text
customers 1 ─── N orders 1 ─── N order_items N ─── 1 products
                                             inventory 1 ─── 1 products
```

Customers and products have their own identities and lifecycles. Order lines retain purchased quantity, title snapshot and price snapshot. One order with three distinct lines = one order header + three order-item rows, not three order headers.

```sql
CREATE TABLE customers (
  customer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email text NOT NULL UNIQUE
);
CREATE TABLE products (
  product_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  title text NOT NULL,
  current_price_cents bigint NOT NULL CHECK (current_price_cents >= 0)
);
CREATE TABLE inventory (
  product_id bigint PRIMARY KEY REFERENCES products(product_id),
  available bigint NOT NULL CHECK (available >= 0)
);
CREATE TABLE orders (
  order_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer_id bigint NOT NULL REFERENCES customers(customer_id),
  idempotency_key text NOT NULL,
  request_fingerprint text NOT NULL,
  status text NOT NULL DEFAULT 'PENDING'
    CHECK (status IN ('PENDING','CONFIRMED','CANCELLED')),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (customer_id, idempotency_key)
);
CREATE TABLE order_items (
  order_id bigint NOT NULL REFERENCES orders(order_id),
  line_no integer NOT NULL CHECK (line_no > 0),
  product_id bigint NOT NULL REFERENCES products(product_id),
  product_title_snapshot text NOT NULL,
  quantity bigint NOT NULL CHECK (quantity > 0),
  unit_price_cents bigint NOT NULL CHECK (unit_price_cents >= 0),
  PRIMARY KEY (order_id, line_no)
);
CREATE INDEX idx_orders_customer_created ON orders(customer_id,created_at DESC);
```

This is normalized around entities and functional dependencies, with intentional immutable snapshots in order_items. Strict normalization concerns and historical-domain requirements must be evaluated together: title/price snapshots describe a **purchase event**, not the product's current state. Do not treat copying a snapshot as automatically an anti-pattern.

Query:

```sql
SELECT o.order_id, o.status, i.line_no, i.product_title_snapshot,
       i.quantity, i.unit_price_cents,
       i.quantity * i.unit_price_cents AS line_total_cents
FROM orders o
JOIN order_items i USING (order_id)
WHERE o.order_id = $1 AND o.customer_id = $2
ORDER BY i.line_no;
```

## Core transaction algorithm

1. Validate lines; canonicalize and hash request payload for the idempotency fingerprint.
2. Begin transaction. Attempt to insert the order row with `(customer_id,idempotency_key)`. Handle uniqueness conflicts by fetching the prior row; compare fingerprint, return stored result if identical, otherwise reject.
3. Resolve product prices from **trusted catalog data**, not the client; preserve snapshots for purchased lines. If catalog and stock are externally owned, use their authoritative APIs and explicit reservation protocol.
4. Lock/decrement each inventory row using conditional `UPDATE ... WHERE available >= qty RETURNING`. Acquire resources in deterministic product-ID order to reduce deadlocks.
5. Insert each order line with snapshots, mark order `CONFIRMED`; commit. If any allocation fails, rollback all modifications and report out-of-stock.
6. On database commit with lost HTTP response, same-key retry returns prior committed order; must avoid executing inventory decrement again.

```sql
-- Within the SAME transaction as order and order_items inserts:
UPDATE inventory
SET available = available - 1
WHERE product_id = 42 AND available >= 1
RETURNING available;
-- 0 returned rows means not enough stock or missing SKU.
```

**Concurrency note:** This conditional PostgreSQL update takes a row lock and rechecks its predicate on concurrent updated versions at READ COMMITTED. A standalone read followed by an unguarded write risks oversell/lost-update errors.

## Python LLD sketch

```python
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class RequestedLine:
    product_id: int
    quantity: int

@dataclass(frozen=True)
class CheckoutCommand:
    customer_id: int
    idempotency_key: str
    lines: tuple[RequestedLine, ...]

class OrderRepository(Protocol):
    def find_by_request(self, customer_id: int, key: str): ...
    def create_with_lines(self, command: CheckoutCommand, priced_lines): ...

class CatalogGateway(Protocol):
    def price_and_title(self, product_id: int) -> tuple[int, str]: ...

class InventoryRepository(Protocol):
    def allocate(self, product_id: int, quantity: int) -> bool: ...

class UnitOfWork(Protocol):
    def __enter__(self): ...
    def __exit__(self, exc_type, exc, tb): ...
    def commit(self) -> None: ...

class CheckoutService:
    def __init__(self, orders: OrderRepository, catalog: CatalogGateway,
                 inventory: InventoryRepository, uow: UnitOfWork):
        self.orders, self.catalog = orders, catalog
        self.inventory, self.uow = inventory, uow

    # Exercise: implement place_order atomically with fingerprint comparison,
    # deterministic allocation order, rollback and safe idempotent retries.
```

The above is a **skeleton**, not working checkout code. Critical design point: concrete repository implementations must share the **same transaction/connection** through the unit of work. Injecting unrelated connections breaks atomicity. Locking on the unique idempotency row must be designed to prevent two identical concurrent requests from allocating twice.

## Denormalization decision

Potentially store `orders.total_cents` as a read optimization. Source of truth is the exact charged financial components. Maintain derived totals transactionally in the same DB, with validation/reconciliation; do not assume async cache refresh makes payment totals trustworthy. Historical purchase snapshots are required business facts rather than merely a cache.

## Two architecture branches

- **Single PostgreSQL boundary:** local transaction enforces all-or-nothing order/stock updates. Prefer the simplest correct solution.
- **Separate inventory service:** local ACID transactions cannot atomically cover both databases; use inventory reservations with TTL, idempotent commands, durable state transitions, recovery/compensation, and transactional outbox/inbox. Do not claim exactly-once network delivery.

## Tests you should actually run

- quantity 0 or negative rejected
- multiple lines, correct immutable price snapshots
- concurrent allocation when only one unit remains (exactly one succeeds)
- same key + same payload returns same order with no extra decrement
- same key + different payload returns conflict
- crash/retry after successful commit
- missing SKU and inventory insufficient: order transaction rollback
- deterministic resource ordering avoids common deadlock pattern
- `EXPLAIN (ANALYZE, BUFFERS)` on customer order list query

## Staff interview rubric

| Dimension | Great answer |
|---|---|
| Data | Defines ownership, cardinality, candidate keys, historical snapshots |
| Integrity | Database-enforced checks, unique keys, business invariants |
| OO design | Service orchestration, repository abstraction, testable boundaries |
| Concurrency | Atomic conditional update, retry safety, transaction ownership |
| Evolution | Justified denormalization, multi-service reservation tradeoff |
| Operations | Failed allocations, deadlocks, idempotency conflicts, reconciliation |

**Further scenario:** One product's price changes concurrently with checkout. Define when the price is bound and whether you need a version or quoted-price token, particularly if catalog and orders live in separate services.

## Evidence ledger

- PostgreSQL DDL execution: **PENDING**
- Python implementation: **SKELETON ONLY**
- Concurrent allocation tests: **PENDING**
- EXPLAIN plan: **PENDING**

Never label example code or expected results as observed production evidence.
