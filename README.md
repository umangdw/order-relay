# Order Relay

A small sandbox that simulates a restaurant ordering app sending orders to a POS system. It exists to show how real integrations fail, and how to test for those failures.

## What it will cover
- Orders sent from an ordering app to a POS API
- Duplicate protection with idempotency keys
- Webhooks, and retries when the POS is slow or down
- Automated tests for every failure
- A plain-English explainer for failed tests

## Status
Work in progress, built in public as a learning project. Uses fake data only.
