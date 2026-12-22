# Mission 001: Order & Inventory Design

**Status:** Exercise published; local execution unverified. **Time:** 60–75 minutes. **Difficulty:** progressive (easy, medium, hard).

## Business request

A small marketplace has customers, products, and orders. A customer may purchase multiple products in one order. Product names and prices can change after purchase. The system must preserve the exact purchased quantities and charged prices.

### Easy (15 minutes) — Data model and normalization

**Question DM-001:** Design tables for customers, products, orders, and order items. Sketch PK/FK cardinalities. Explain the mistakes in:

```text
orders(order_id, customer_name, customer_email,
       product_1_name, product_1_price, product_2_name, product_2_price,
       total)
```

Explain (a) repeating groups/1NF, (b) functional dependency `customer_id -> email`, and (c) why the price charged must be stored as an order-line snapshot rather than joining the current catalog price. Identify a rule for unique line numbers inside each order.

**Checkpoint:** How many rows should represent an order containing three products?

### Medium (20 minutes) — Constraints and Python LLD

**Question LLD-001:** Implement `place_order(customer_id, lines, idempotency_key)` with a pure validation layer, an order repository and an inventory gateway. Define `Order`/`OrderLine` value objects and interfaces with clear responsibility boundaries.

Add PostgreSQL DDL with `CHECK(quantity > 0)`, `CHECK(unit_price_cents >= 0)`, FKs, status validation and uniqueness on `(order_id, line_no)`. Define one query to list an order's items and immutable price snapshots. Use integer cents (or precise DECIMAL) — **never binary floats for money**.

**Checkpoint:** Should the service trust a client-provided product price?

### Hard (25 minutes) — Real production correctness

Two API requests attempt to buy the last unit of the same SKU simultaneously.

Design an atomic inventory decrement with a database predicate such as:

```sql
UPDATE inventory SET available = available - :qty
WHERE product_id = :pid AND available >= :qty
RETURNING product_id;
```

Discuss what happens when no row is returned, why inventory decrement and order creation should share a **single database transaction** in a single-database architecture, and what changes if inventory is owned by an independent service. Explain a retry after the server commits but before the caller gets the response. Propose a unique idempotency key scoped to a customer or caller and test same-key/different-payload conflicts.

**Checkpoint:** Is `SELECT available` followed by an unconditional `UPDATE` safe under concurrency? Why?

### Design-review questions

1. When do we deliberately denormalize `orders.total_cents`? How do we prove it stays synchronized with line amounts and discounts?
2. How do we preserve product title/price at purchase time without copying every product field?
3. What is the aggregate transaction boundary?
4. How will you measure p95/p99 for checkout, oversell attempts and idempotency conflicts?
5. If the catalog is in another database, which data remains a snapshot and which should be validated by the owning service?

## Submission template

```text
EASY: entities, PK/FK, cardinalities; 1NF/2NF/3NF analysis.
MEDIUM: DDL, repository contracts, Python class sketch.
HARD: transaction steps, 2 failure cases, denormalization choice.
STAFF DEFENSE: one invariant, one tradeoff, one rejected alternative.
```

**Scoring:** correctness/invariants 30%, schema and normalization 20%, LLD boundaries 20%, concurrency/failures 20%, tradeoffs/communication 10%. Read the [reference solution](../solutions/day-01-orders-reference.md) only after attempting.
