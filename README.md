# RetryPost

**Reliable Webhook Delivery & Retry Platform**

RetryPost is a backend service designed to deliver webhooks reliably to external endpoints, even when receiving services experience temporary failures.

## Problem

Applications depend on webhooks to notify external services when events occur. Temporary network failures, unavailable endpoints, or worker crashes can cause delivery failures or duplicate requests.

RetryPost aims to provide a reliable asynchronous webhook delivery system with persistent event tracking, retry mechanisms, and delivery history.

## Planned Features

- Webhook endpoint registration
- Event submission through REST APIs
- Asynchronous webhook delivery
- HMAC-SHA256 payload signing
- Delivery status and attempt tracking
- Retry scheduling with exponential backoff
- Dead-letter queue for permanently failed deliveries
- Transactional outbox pattern to prevent lost events
- SSRF protection for destination URLs
- Docker-based development environment
- Automated tests

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- Redis
- RQ
- Pytest
- Docker

## Project Status

🚧 Under active development.

## Design Goals

RetryPost is being designed around at-least-once delivery semantics, persistent event storage, failure recovery, and secure webhook execution.