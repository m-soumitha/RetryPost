# RetryPost Architecture

RetryPost is a reliable webhook delivery platform.

## Planned Flow

1. Client submits an event through FastAPI.
2. Event and pending delivery record are stored in PostgreSQL.
3. A dispatcher publishes pending deliveries to Redis/RQ.
4. Workers deliver signed webhook requests to registered endpoints.
5. Delivery attempts and responses are persisted.
6. Failed deliveries are retried with exponential backoff.
7. Permanently failing deliveries are moved to a dead-letter queue.

## Reliability

- Transactional outbox pattern
- At-least-once delivery
- Client idempotency keys
- Receiver-side deduplication using event IDs
- Worker failure recovery

## Security

- HMAC-SHA256 webhook signatures
- SSRF protection for destination URLs
- Request timeouts
- Payload validation