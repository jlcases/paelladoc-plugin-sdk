# Java Review

Use this skill for Java services, libraries, controllers, persistence layers,
and build changes.

Require evidence for:

- `./gradlew check` or `mvn verify`
- formatter/static-analysis gates when configured, such as Spotless or Checkstyle
- unit and integration tests around persistence and concurrency
- transaction boundaries and migration compatibility
- clear API contracts for controllers, DTOs, and public interfaces

Prefer wrapper commands (`./gradlew`, `./mvnw`) when present so CI and local
runs use the same toolchain.
