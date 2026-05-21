# .NET Review

Use this skill for .NET APIs, services, libraries, background jobs, and Entity
Framework changes.

Require evidence for:

- `dotnet restore`
- `dotnet format --verify-no-changes`
- `dotnet test --no-restore`
- analyzer warnings when the repository enables them
- migration safety and rollback notes for Entity Framework changes
- clear async/cancellation behavior for IO and background work

Prefer solution-level commands unless the repository explicitly scopes builds
by project.
