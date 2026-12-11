# Engineering standards: <product>

Adapted to this project's stack by `system-designer` in Sprint 1 (or the Onboard sprint).
Every developer and reviewer follows this file. Changing a rule here is a decision gate.

## 1. Architecture style
- **Default: modular monolith.** One deployable app, split inside into modules by business capability (booking, billing, accounts…), with boundaries strict enough that a module could become a service later.
- Microservices, separate deployables or a message bus only with an ADR showing the need: independent scaling, separate teams, or isolation requirements. Never because "it might scale".
- Existing projects: this structure applies to new code. Existing code moves when a story touches it (incrementally, never a big-bang restructure) unless the developer approves a refactor sprint.

## 2. Folder layout (feature first, layers inside)
Adapt names to the stack's conventions; keep the roles.

```
src/
  app/                    composition root: start-up, wiring (which implementation each port gets), route/module registration
  platform/               cross-cutting, handled ONCE (see §4): config, logging, errors, auth middleware,
                          security (headers, CORS, CSRF, rate-limit defaults), db connection & transactions,
                          http client defaults, i18n, telemetry, feature flags
  modules/
    <capability>/         e.g. booking/
      domain/             entities, value objects, business rules. Pure: no I/O, no framework imports
      application/        use cases: orchestrate domain + ports; transactions start here
      ports/              interfaces this module needs from the outside (repositories, gateways, clock)
      infrastructure/     this module's implementations of its own ports (its tables/queries)
      api/                routes/controllers, request/response schemas and validation; thin
      ui/                 (server-rendered or frontend) views/components for this capability
      index.ts            the module's public API: the only thing other modules may import
  integrations/           every external service, one folder per capability and vendor
    <capability>/<vendor>/   e.g. payments/stripe, email/resend, sms/twilio
      adapter.ts          implements the module's port, e.g. PaymentGateway
      fake.ts             in-memory fake for tests and one-command local runs
  shared/                 truly generic code with no business meaning: result/error types, small utils, UI primitives built on the design tokens
tests/                    mirrors src/: unit next to domain/application, integration per module, e2e per journey
```

Separate frontend app: `src/features/<capability>/{components,hooks,api,state}`, shared design-system components in `src/shared/ui/` built only from the design tokens, API calls only through each feature's `api/`.

## 3. Dependency rules
- `domain` depends on nothing. `application` depends on `domain` and `ports`. `infrastructure` and `integrations` implement `ports`. `api`/`ui` call `application`. Only `app/` knows which implementation is used.
- A module never imports another module's internals or queries its tables. It uses the other module's `index` (public API) or a domain event.
- Vendor SDKs are imported only inside `integrations/`. Framework imports stay out of `domain/`.
- Enforce with a boundary lint rule (e.g. dependency-cruiser or eslint-plugin-boundaries for TypeScript, import-linter for Python, ArchUnit for Java). Adding the tool is a decision gate in Sprint 1; recommended.

## 4. Global vs individual: where a concern lives
**Decide with this rule:** if it is not a business rule and two or more modules need the same behaviour, it is global and lives in `platform/`, applied once (middleware, composition root, base config). If it encodes a business rule or depends on one resource, it is individual and lives in the module. Modules may **tighten** a global default (a stricter rate limit on login) but never **loosen** it without an ADR. Do not build a global abstraction for a single use; wait for the second.

| Concern | Global (platform, once) | Individual (module, per case) |
|---|---|---|
| Config & secrets | Load, validate at start-up and fail closed on missing or unsafe values | The module's own config section and its defaults |
| Errors | One error hierarchy; one global handler mapping errors to status codes and user-safe messages; no stack traces to clients | Module-specific error codes and messages |
| Logging & tracing | Structured logger, request ID, redaction of secrets and personal data | What to log at important business events |
| Authentication | Session/token middleware, login, logout, session rules | Which routes are public (explicit allow-list; deny by default) |
| Authorization | The policy mechanism (e.g. `can(user, action, resource)`), role definitions | The rules for each resource, including object-level ownership checks |
| Validation | The mechanism (schema library, middleware that rejects bad input) | The schema for each endpoint and form |
| Security | Headers, CORS, CSRF, default rate limit, body-size limit for every route | Stricter limits on sensitive endpoints (login, booking, password reset) |
| Data access | Connection pool, migrations runner, transaction helper | Repositories, queries, indexes for the module's tables |
| External calls | HTTP client defaults: timeouts, retries with backoff, idempotency keys | The integration adapter and its error mapping |
| UI | Design tokens, layout shell, global error and empty-state patterns | Screens and components of the feature |
| i18n, telemetry, feature flags | The mechanism | The strings, events and flags of the feature |

## 5. SOLID, applied without over-engineering
- **S, single responsibility:** one reason to change per module, class and function. Route handlers are thin: parse, call one use case, map the result.
- **O, open/closed:** add behaviour by adding an adapter, strategy or handler, not by growing `switch`/`if` chains spread across the codebase.
- **L, Liskov substitution:** every implementation of a port is interchangeable; the fake and the real adapter pass the same contract tests.
- **I, interface segregation:** small ports shaped for their consumer (`BookingRepository.findForDay`, not a 20-method `GenericRepository<T>`).
- **D, dependency inversion:** use cases depend on ports; `app/` wires the implementations. Constructor or function parameters are enough; a DI framework only with an ADR.
- **And KISS/YAGNI:** ports for I/O and external services always; no interfaces, factories or layers for pure code that has one implementation and no test need.

## 6. External service integrations
- One folder per capability and vendor under `integrations/`; the port is named for the capability (`PaymentGateway`, `Notifier`), never the vendor.
- Every call has a timeout, bounded retries with backoff for safe operations, and an idempotency key for writes that can be retried.
- Vendor errors are mapped to our error types at the adapter; vendor types never leak past it.
- Credentials come only from `platform/config`. Inbound webhooks verify signatures and are idempotent.
- Every integration has a fake, used by tests and by the default local run, so the app still starts with one command and no accounts.
- Every new integration goes through the budget controller (cost, license) and a decision gate.

## 7. Conventions (filled in for this stack)
- Naming: files, types, functions, database tables and columns, routes:
- Formatting and lint: tools and config files:
- Tests: framework, naming, where fixtures live, contract tests for ports:
- Commits: `squadwright: <sprint> — <summary>`; small, one story per commit where possible.
