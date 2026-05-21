# Rails Review

Review model callbacks, migrations, jobs, authorization, mailers, and system
test coverage.

Require evidence for `bundle check`, Rails tests, RuboCop, Brakeman, and
migration status when persistence changes.

Be cautious with callbacks and background jobs that change user-visible state
without explicit validation evidence.
