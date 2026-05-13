# Feature Specification: Eliminate SQL Injection

**Feature Branch**: `001-eliminate-sql-injection`

**Created**: 2026-05-12

**Status**: Draft

**Input**: User description: "Crie uma specification detalhada para eliminar SQL Injection deste sistema legado FastAPI. Contexto: O sistema usa SQLAlchemy; Existem queries usando f-string; Desejo migrar para queries parametrizadas; A compatibilidade deve ser mantida."

## Context

The legacy order system exposes user, login, order, and report operations through an HTTP API. The current order flow builds database statements from request data using string interpolation, which allows untrusted input to become executable query text.

The system already uses SQLAlchemy and must preserve the existing public behavior while replacing unsafe query construction with safe parameter binding. Existing clients should continue using the same routes, request fields, and successful response shapes during this remediation.

## Problem

Order creation and order lookup currently accept user-controlled values that are embedded directly into database queries. A malicious or malformed value can alter the intended query, read unauthorized data, corrupt stored data, or cause application errors.

This risk is especially high because the vulnerable operations affect order data and are reachable through public API routes. The fix must remove the injection path without changing the external contract expected by current consumers.

## Objectives

- Eliminate SQL Injection risk from order creation and order retrieval.
- Preserve compatibility for existing clients, including current routes, accepted fields, and successful response payloads.
- Keep existing business behavior unchanged except where unsafe input was previously accepted because of the vulnerability.
- Add regression coverage that proves malicious query fragments are treated as data, not executable query logic.
- Make the remediation incremental so it can be shipped and rolled back safely.

## Non-Objectives

- Redesigning the full application architecture.
- Replacing the database engine.
- Introducing a new authentication or authorization model.
- Changing public endpoint names, HTTP methods, or success response formats.
- Reworking reporting, discounts, user registration, or password handling beyond what is directly needed to verify order query safety.
- Migrating all data access code to a repository pattern in this feature.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create Orders Safely (Priority: P1)

As an API consumer, I want order creation to store the product name and price I submit without allowing special characters in the product name to alter database behavior.

**Why this priority**: Order creation is the highest-risk write path because it receives user-controlled values and persists them.

**Independent Test**: Can be fully tested by creating an order whose product contains characters commonly used in injection attempts and confirming the order is stored as literal data.

**Acceptance Scenarios**:

1. **Given** the API is available and a valid order payload is submitted, **When** the product contains quotes, semicolons, comments, or SQL keywords, **Then** the order is created successfully or rejected by validation without executing unintended database operations.
2. **Given** existing clients submit ordinary order payloads, **When** they create orders after the change, **Then** they receive the same successful response shape as before.
3. **Given** a malicious product value attempts to append a second statement, **When** the order is created, **Then** no additional statement is executed and unrelated records remain unchanged.

---

### User Story 2 - Retrieve Orders Safely (Priority: P1)

As an API consumer, I want order retrieval to return only the orders for the requested user identifier and never broaden results because of crafted input.

**Why this priority**: Order retrieval is a high-risk read path because injection can expose data belonging to other users.

**Independent Test**: Can be fully tested by creating orders for multiple users and attempting crafted user identifiers or path values that would previously broaden the result set.

**Acceptance Scenarios**:

1. **Given** orders exist for multiple users, **When** a client requests orders for one user, **Then** only that user's orders are returned.
2. **Given** a crafted identifier attempts to change the query condition, **When** the request is made, **Then** the request is rejected as invalid or returns only the data allowed for the literal identifier.
3. **Given** existing clients request orders with valid numeric identifiers, **When** they call the endpoint after the change, **Then** the response remains a list of order objects with the existing fields.

---

### User Story 3 - Preserve Legacy Compatibility (Priority: P2)

As a maintainer, I want the SQL Injection fix to be transparent to current clients so security can improve without forcing coordinated client releases.

**Why this priority**: Compatibility reduces deployment risk and makes the security remediation easier to adopt quickly.

**Independent Test**: Can be tested by running existing happy-path API checks before and after the change and comparing route behavior and response shapes.

**Acceptance Scenarios**:

1. **Given** an existing client creates an order using the current payload fields, **When** the remediation is deployed, **Then** the request continues to succeed with the same response shape.
2. **Given** an existing client lists orders by user identifier, **When** the remediation is deployed, **Then** the request continues to return the same field names for each order.
3. **Given** reports depend on order retrieval, **When** a report is generated for a user, **Then** the report still contains that user's order lines and total.

---

### User Story 4 - Detect Regressions (Priority: P2)

As a maintainer, I want automated tests that fail if unsafe query construction returns, so the vulnerability does not reappear during future legacy refactors.

**Why this priority**: The system currently has no meaningful protection against regression, making security fixes fragile.

**Independent Test**: Can be tested by running the automated suite and verifying it includes injection payload cases for both write and read paths.

**Acceptance Scenarios**:

1. **Given** the test suite runs, **When** injection payload tests execute, **Then** they pass only if crafted input is handled as data or rejected safely.
2. **Given** a future change reintroduces unsafe query construction, **When** the regression tests run, **Then** at least one SQL Injection test fails.

### Edge Cases

- Product names containing single quotes, double quotes, semicolons, comment markers, parentheses, and SQL keywords.
- Product names that are empty, very long, or contain leading/trailing whitespace.
- Numeric fields submitted as strings, decimals, negative values, zero, or malformed text.
- User identifiers that are missing, non-numeric, negative, zero, extremely large, or contain encoded special characters.
- Requests that fail validation must not expose database internals in the response.
- Failed order creation must not leave partial or inconsistent data behind.
- Report generation must remain stable when stored product names contain special characters.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST prevent user-controlled order creation fields from changing the structure or meaning of database queries.
- **FR-002**: The system MUST prevent user-controlled order lookup identifiers from changing the structure or meaning of database queries.
- **FR-003**: The system MUST treat special characters and SQL-like text in product names as literal product data unless the value fails existing or newly documented validation rules.
- **FR-004**: The system MUST preserve the existing successful response shape for order creation.
- **FR-005**: The system MUST preserve the existing successful response shape for order retrieval.
- **FR-006**: The system MUST preserve the existing successful report behavior that depends on retrieving orders.
- **FR-007**: The system MUST return controlled client errors for invalid order input instead of unhandled exceptions or database error details.
- **FR-008**: The system MUST include automated regression tests for injection attempts in order creation.
- **FR-009**: The system MUST include automated regression tests for injection attempts in order retrieval.
- **FR-010**: The system MUST include compatibility tests for valid legacy request payloads and responses.
- **FR-011**: The system MUST ensure failed malicious or invalid requests do not modify unrelated user, order, or report data.
- **FR-012**: The system SHOULD make the safer query approach clear enough that future order queries follow the same pattern.

### Key Entities *(include if feature involves data)*

- **Order**: A purchase record associated with a user; includes identifier, user identifier, product name, and price.
- **User**: An existing account record that owns orders; this feature does not change user creation or login behavior.
- **Report**: A generated textual summary of a user's orders; depends on order retrieval and must remain compatible.
- **Request Payload**: Client-submitted order data; must be handled safely even when it contains special characters.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of identified order query paths reject or safely handle SQL Injection payloads in automated tests.
- **SC-002**: Existing happy-path order creation, order retrieval, and report generation checks continue to pass after remediation.
- **SC-003**: Injection attempts against order creation do not create, alter, or delete unrelated records in any tested scenario.
- **SC-004**: Injection attempts against order retrieval never return orders for users outside the requested valid identifier in any tested scenario.
- **SC-005**: Invalid input produces controlled client-facing errors in 100% of covered malformed payload scenarios.
- **SC-006**: The change can be deployed without requiring existing valid clients to change their request format.

## Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| A compatibility change breaks clients relying on current payloads | High | Medium | Preserve routes and response shapes; add compatibility tests before changing query behavior |
| Malicious input becomes rejected where it was previously stored | Medium | Medium | Document validation boundaries and prefer literal storage for product names where safe |
| Tests miss an injection variant | High | Medium | Cover write, read, encoded, quoted, comment, stacked-statement, and tautology-style payloads |
| Report behavior changes because it depends on order retrieval | Medium | Medium | Include report regression tests using orders with special characters |
| Partial writes occur on failed requests | Medium | Low | Verify failed requests leave data unchanged |
| The fix addresses only known query paths | High | Medium | Search the codebase for all raw query construction patterns before implementation |

## Incremental Plan

1. Establish baseline tests for current valid order creation, order retrieval, and report behavior.
2. Add failing security regression tests that demonstrate injection attempts against order creation and retrieval.
3. Replace unsafe dynamic query construction in the order write path with safe parameter binding while keeping the response unchanged.
4. Replace unsafe dynamic query construction in the order read path with safe parameter binding while keeping the response unchanged.
5. Add malformed input handling so invalid values return controlled client errors instead of leaking internal failures.
6. Run compatibility and security tests together.
7. Search for remaining raw query construction patterns and document any follow-up remediation outside this feature.
8. Deploy behind normal release controls and monitor order creation, order retrieval, and report error rates.

## Required Tests

- Happy-path API test for creating an order with the existing payload fields.
- Happy-path API test for listing orders by valid user identifier.
- Report regression test confirming generated output remains compatible after order retrieval changes.
- Injection test for product names containing quotes, semicolons, SQL comments, and SQL keywords.
- Injection test for payloads attempting stacked statements during order creation.
- Injection test for order lookup attempts that try to broaden the result set.
- Test confirming orders for one user are never returned for another user during crafted lookup attempts.
- Test confirming malicious order creation attempts do not delete, update, or insert unrelated data.
- Validation test for malformed or missing order fields.
- Regression test proving product names with legitimate apostrophes are still accepted or handled according to documented validation.

## Rollback

- The remediation should be released as a small, isolated change limited to order query safety and directly related validation.
- If production errors increase after deployment, roll back the application release to the previous version while preserving the existing database.
- Because the feature is intended to keep the data model and response contracts unchanged, rollback should not require data migration reversal.
- Before rollback, capture failed request examples, error rates, and affected endpoints to distinguish compatibility issues from attack traffic.
- After rollback, keep the new security regression tests and adjust the implementation before attempting redeployment.

## Assumptions

- Compatibility means existing route paths, HTTP methods, required request fields, and successful response shapes remain unchanged.
- Existing clients use numeric user identifiers for order lookup.
- Product names may legitimately contain punctuation such as apostrophes and should not be rejected solely for containing special characters.
- This feature focuses on SQL Injection in order-related query paths; broader authentication, password storage, and authorization issues are separate backlog items.
- The current database schema remains unchanged for this remediation.
