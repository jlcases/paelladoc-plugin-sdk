# Ruby Review

Use this skill for Ruby gems, CLIs, service objects, background jobs, and
library code.

Require evidence for:

- `bundle check`
- `bundle exec rubocop`
- the project test command, normally `bundle exec rspec` or `bundle exec rake test`
- public API compatibility when changing gems or libraries
- error handling around IO, subprocesses, network calls, and background work

Prefer project-owned Bundler commands over globally installed gems.
