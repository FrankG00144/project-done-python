# Databases, transactions, and call costs

## Trace the actual data source

When adding or changing a query or using RPC to retrieve important business data, verify business definitions, the server implementation, and the actual source. Follow the path to the final SQL as risk warrants. Check filters, record ownership, ordering, pagination, relevant DDL, indexes, and constraints. Before relying on database-specific calculations, JSON queries, or similar features, explain why they are needed and verify the actual server version and compatibility. Driver versions alone cannot establish server capabilities.

Estimate access per operation and at peak load. Expand loops across batches, tenants, dates, orders, and other relevant dimensions. Count queries, rows read and written, remote calls, and retries. Check for duplicate reads, unrelated joins, calls in loops, and waits on external services within transactions. A single call can hide aggregate cost. For high-risk queries, verify claims against authorized evidence from actual DDL, data volumes, execution plans, or monitoring as appropriate. Source alone supports static risk findings. Actual performance claims require runtime evidence.

## Read and write data

- Keep parameterized reads and writes, data scope, pagination, ordering, and suitable database calculations in the mapper. Bind values. Never interpolate user-supplied conditions or sort fields. Use existing controlled mappings for dynamic ordering.
- Preserve tenant and business entity boundaries. Include necessary record ownership predicates for updates and deletes. Apply the same filters to list and count queries. Filter in the database before paginating. Never filter only the retrieved page in the application.
- Prefer application code for field validation, business decisions, and JSON processing. In Java projects, use Java. Keep complex data quality checks out of ordinary CRUD. Place filtering, joins, aggregation, and ordering according to volume and cost. Avoid loading large amounts of irrelevant data just for application-side processing.
- Never rewrite historical data automatically on read or fall back to an insert that revives a deleted record after a failed update.

## Verify transactions and authorize changes

Use a transaction when multiple writes must succeed or fail together. Let exceptions propagate so rollback can occur. Check the effective transaction boundary, data after failure, and external effects. A transaction annotation alone cannot prove rollback. Verify failures, retries, concurrency, and recovery according to risk. Avoid defaulting to `REQUIRES_NEW`, special isolation levels, or extra concurrency frameworks.

Check the environment, operator, authorization, and impact separately for database access, SQL execution, data writes, and schema changes. Preparing SQL grants no permission to run it. Read access excludes writes. Require explicit authorization to create tables, add or change indexes, drop fields, create or run migrations, or change storage engines. In restricted environments, prepare minimal evidence-gathering steps for the designated operator.
