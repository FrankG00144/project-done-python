# Frontend

Check API usage and field semantics against the active contract and [engineering guidance](../engineering.md). Reuse existing request wrappers, forms and validation, tables, pagination, dialogs, routing, permission directives, localization, styles, and state management. Prefer local state for ordinary pages and avoid new global stores.

- Prevent duplicate saves and deletes. Confirm before deletion. Backend business and authorization checks remain necessary even with frontend validation.
- Clear relevant state when switching pages or business entities. Isolate earlier requests so late success, failure, and completion callbacks cannot overwrite current data, errors, or loading state. Use the simplest approach supported by current components and request handling.
- Distinguish loading, successful empty results, and failure. Never present old data as fresh after a failed query. Check the display after pagination, filtering, and switching contexts.
- Preserve IDs that may exceed the safe integer range as strings from the API through forms, routes, and subsequent requests. Never convert them to `Number`. If precision is already lost on response parsing, trace API serialization. Render plain text as text. Never execute it as HTML.
- Keep state minimal and give each item a clear purpose. Look for direct handling before adding state for an edge case. Avoid defaulting to query snapshots, complex state machines, layers of conversion, or duplicate disable conditions.

Add concise comments for affected frontend methods, asynchronous methods, and important callbacks. Explain key data conversions, response isolation, and failure handling. Verify rapid switching, late responses, repeat actions, empty results, and recovery from failure according to risk.
