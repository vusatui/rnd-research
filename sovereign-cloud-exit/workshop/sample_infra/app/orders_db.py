"""Orders in PostgreSQL over the standard wire protocol. Portable: pg_dump / logical replication move it anywhere."""
import os

DSN = os.environ.get("ORDERS_DSN", "postgresql://app@orders.internal:5432/orders")
