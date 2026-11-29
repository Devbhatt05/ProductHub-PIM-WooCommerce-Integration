# Suggested 3–5 minute project demo

1. **Introduction:** “ProductHub is a small Product Information Management system. It gives us one place to maintain product names, SKUs, descriptions, categories, prices, stock, and attributes, and then send that information to WooCommerce.”
2. **Dashboard:** Show the total-product, active-product, low-stock, and synced counters.
3. **Create:** Add a product with a unique SKU and save it. Explain that it is stored in the local SQLite database.
4. **Connection:** Click **Test WooCommerce** and show the successful connection message. Do this only after valid API credentials have been configured.
5. **Sync:** Click **Sync** for a product. Explain that ProductHub finds or creates the WooCommerce category, creates the product, and saves the WooCommerce product ID for future updates.
6. **Update:** Change the stock or description in ProductHub and sync it again. Explain that the stored WooCommerce ID lets ProductHub update the existing product instead of creating another one.
7. **Close:** “This approach separates product data management from the online store and provides a simple integration point for publishing consistent product information.”

If the LocalWP API connection is unavailable during the presentation, demonstrate create/edit/search in ProductHub and clearly state that live synchronization requires a reachable WooCommerce store and valid API credentials. Do not describe a demo-mode save as a live sync.
