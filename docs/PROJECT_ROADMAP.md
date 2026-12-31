
# RetryPost — Project Roadmap

## Overview

RetryPost is a reliable webhook delivery platform built using FastAPI,
PostgreSQL, Redis, and Python.

It allows applications to register webhook endpoints, submit events,
and deliver those events asynchronously to external services.

The long-term goal is to provide reliable delivery with automatic retries,
delivery tracking, failure recovery, and secure webhook verification.

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Redis
- HTTPX
- Pydantic
- Pytest
- Docker

## Current Architecture

```mermaid
flowchart TD
    Client --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> Queue[Redis Queue]
    Queue --> Worker[Delivery Worker]
    Worker --> DB
    Worker --> Receiver[Webhook Destination]
```

PostgreSQL stores webhook endpoints and events.
Redis stores event IDs waiting to be processed.
The worker fetches event details from PostgreSQL and attempts HTTP delivery.

## Implemented Features

- FastAPI application setup
- Health and root endpoints
- PostgreSQL database integration
- SQLAlchemy models for endpoints and events
- Webhook endpoint registration
- Event submission API
- Event persistence
- Redis queue integration
- Basic idempotency key support
- Asynchronous delivery worker
- HMAC-SHA256 signature generation
- HTTP delivery attempts
- Event status and attempt count tracking
- Basic URL validation and SSRF protection

## Work In Progress

- Successful end-to-end delivery verification
- Receiver testing
- Improved queue reliability
- Automatic retry mechanism

## Planned Features

### Reliability
- Exponential backoff
- Configurable retry limits
- Reliable queue acknowledgment
- Recovery from worker crashes
- Dead-letter queue
- Database-backed recovery of pending events

### Security
- HMAC signature verification
- Stronger SSRF protection at delivery time
- Endpoint secret management
- Request timeout and payload validation

### Monitoring
- Delivery history API
- Event status tracking
- Attempt history
- Failure reason logging

### Testing and Deployment
- Expanded automated test coverage
- Docker Compose setup
- GitHub Actions CI pipeline
- Deployment configuration
- API documentation
- Architecture documentation

## Delivery Guarantee

The intended delivery model is at-least-once delivery.

A destination may receive the same event more than once.
Consumers should use the event ID to implement deduplication.

Exactly-once delivery cannot be guaranteed across independent systems
without cooperation from the receiving application.

## Development Status

RetryPost is currently in the core implementation phase.

The API, database, Redis integration, and basic worker are implemented.
Reliable retries, crash recovery, and end-to-end delivery verification
remain major development milestones.
