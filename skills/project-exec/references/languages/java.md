# Java

Follow the [engineering guidance](../engineering.md). Check the current JDK, framework versions, package structure, and similar implementations. Reuse project conventions for request binding, object mapping, JSON libraries, and exception handling. Avoid dedicated `ObjectMapper` instances for routine business logic. Avoid repeating conversions and validation across `Controller`, `Biz`, and `Service` layers. Follow project and JVM time conventions.

Check whether a new type is necessary and reuse a suitable existing type first. Define DTOs, VOs, BOs, algorithm contexts, intermediate results, enums, and business logic classes with independent domain meaning as separate top-level types in the current package structure.

Avoid inner and static nested classes in business code by default. Use them only for demonstrable encapsulation value, lifecycle dependence on the enclosing class, framework requirements, or another engineering necessity. Explain the basis. Convenience, fewer files, access to outer members, or temporary grouping of data alone do not suffice. Avoid creating files without independent responsibilities, adding abstractions, or refactoring unrelated code just to eliminate nesting.

Check and complete Javadoc for every affected method, including private methods. Explain relevant parameters, return values, and side effects according to the method's role. Place comments on key branches, reads and writes, transactions, asynchronous execution, and failure boundaries before the corresponding steps.
