# ProductHub PIM — Architecture

## Overview

ProductHub uses a simple three-part architecture:

1. **Presentation:** a responsive HTML/CSS/JavaScript dashboard served by FastAPI.
2. **Application/API:** FastAPI routes validate requests with Pydantic, apply product operations, and coordinate synchronization.
3. **Persistence/integration:** SQLAlchemy stores the local catalogue in SQLite; HTTPX communicates with WooCommerce REST API `wc/v3`.

## Product data flow

```text
Browser dashboard
      |
      | HTTP + JSON
      v
FastAPI routes (/api/...)
      |
      +------> Pydantic validation
      |
      +------> SQLAlchemy ------> SQLite (producthub.db)
      |
      +------> WooCommerce connector (HTTPX + REST API credentials)
                              |
                              v
                    WooCommerce REST API
                              |
                              v
                    WooCommerce products
```

## Synchronization behaviour

- ProductHub keeps its own copy of product information in SQLite.
- A product with no `woo_product_id` is created in WooCommerce.
- After a successful create, ProductHub stores the returned WooCommerce product ID.
- A later sync updates that linked WooCommerce product instead of creating a duplicate.
- If a previously linked WooCommerce product was deleted from WooCommerce, ProductHub attempts to recreate it.
- Product categories are matched by name in WooCommerce; a missing category is created.
- Product attributes are sent as WooCommerce custom product attributes and retained as ProductHub metadata.
- Inactive ProductHub products are sent with WooCommerce `draft` status; active products are sent with `publish` status.

## Configuration

The project-level `.env` file contains the store URL, REST API credentials, API version, and SSL verification setting. The configuration module loads the file before the WooCommerce connector reads settings. Secret values are never returned by the configuration endpoint.

## Limitations

- This is a local hackathon reference implementation, not a hardened multi-user production service.
- The dashboard does not include user login/role management.
- Inventory synchronization is one-way from ProductHub to WooCommerce; it does not subscribe to WooCommerce webhooks or import store-side changes.
- Product categories are mapped by category name. A larger production system may require explicit category mapping and conflict resolution.
