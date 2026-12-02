# PIPELINEMEDIC — ENGINEERING IMPLEMENTATION PLAN

## 1. PROJECT OBJECTIVE

Build PipelineMedic as a production-oriented AI data pipeline investigation and controlled recovery platform.

The system must investigate pipeline failures, collect evidence, identify root causes, understand downstream impact, recommend recovery actions, obtain approval, execute approved operations and independently verify the results.

The product requirements document is the source of truth for all product behavior and features.

This document defines our engineering decisions, development approach, coding standards and implementation sequence.

Do not change the product scope.

---

# 2. FINAL TECHNOLOGY STACK

Use the following stack unless a genuine technical limitation requires reconsideration.

## Backend
- Python 3.12+
- FastAPI — REST API
- Pydantic — validation and data schemas
- SQLAlchemy — database ORM
- Alembic — database migrations
- PostgreSQL — primary database
- Neon — hosted PostgreSQL database

## AI
- Google Gemini API
- Official Google GenAI Python SDK
- Structured JSON responses
- Function/tool calling
- Pydantic validation for AI-generated outputs

## Agent Orchestration
- Python-based agent orchestration
- Temporal — durable workflow orchestration
- Python Temporal SDK
- Single worker initially, with controlled task execution

Do not introduce multiple agents without a genuine architectural requirement.

## Frontend (after backend)
- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- TanStack Query
- React Flow for pipeline dependency visualization

## Development Environment
- Windows
- VS Code
- Python virtual environment
- Docker Desktop only when required for local infrastructure
- Git and GitHub

## Database
Use ONE database: PostgreSQL on Neon.

Do not introduce MongoDB, Redis, Elasticsearch or another database.

Use PostgreSQL for:
- Application data
- Users and workspaces
- Pipelines and datasets
- Incidents
- Investigation history
- Evidence records
- Agent execution records
- Recovery operations
- Approvals
- Verification results
- Audit history
- Operational knowledge
- Evaluation results

Use JSONB only where flexible structured data is genuinely required.

---

# 3. INFRASTRUCTURE DECISIONS

Keep infrastructure minimal and affordable.

### Database
Neon PostgreSQL (free tier initially).

### LLM
Gemini API. No local LLM.

### Workflow execution
Temporal for durable asynchronous workflows.

Use its local development server during development. Keep the worker single-threaded initially.

### Messaging
No Kafka or RabbitMQ.

### Caching
No Redis initially.

### Vector database
No separate vector database.

Start with PostgreSQL structured queries and full-text search. Introduce embeddings and pgvector only if semantic retrieval demonstrates a real benefit.

### Observability
Do not introduce OpenTelemetry, Langfuse or another external observability platform initially.

Use:
- Python structured logging.
- Console and local log files.
- PostgreSQL for persistent application, agent and audit records.
- Temporal workflow history for workflow execution.
- Gemini usage and latency records.

Important distinction:

PostgreSQL records business and operational events. Application logs help debug software. Temporal maintains workflow execution history.

OpenTelemetry can be introduced later if distributed tracing becomes necessary.

No paid observability dependency is required initially.

---

# 4. ARCHITECTURAL PRINCIPLES

Follow these principles throughout development:

1. Backend-first development.
2. Feature-wise implementation, not disconnected infrastructure development.
3. Complete each feature before moving forward.
4. No temporary implementations intended to be replaced later.
5. No unnecessary abstractions.
6. No unnecessary design patterns.
7. No giant files or monolithic services.
8. Clear separation between business logic, API, database and AI orchestration.
9. All state-changing operations must pass application-level permission checks.
10. AI must never independently bypass authorization.
11. Deterministic decisions must use normal Python logic, not LLM calls.
12. Recovery execution and data verification must remain separate.
13. Every important agent action must be recorded.
14. Every important finding must have evidence references.
15. Every operation must be safe against duplicate requests.
16. All database changes must use migrations.
17. No hardcoded secrets or credentials.
18. No fake evaluation results or fabricated metrics.

Do not build abstractions for hypothetical future requirements.

Build flexible modules only where the current product actually needs them.

---

# 5. DEVELOPMENT PHASES

Development must follow the sequence below.

Each phase must be completed, tested and documented before the next phase begins.

The backend is the priority. Frontend development starts only after the required backend capabilities are complete.

## PHASE 0 — Project Foundation

Establish the actual project structure and development environment.

Tasks:
- Initialize Git repository.
- Configure Python environment.
- Configure FastAPI application.
- Configure environment variables.
- Connect Neon PostgreSQL.
- Configure SQLAlchemy.
- Configure Alembic.
- Establish application configuration.
- Establish structured logging.
- Add centralized exception handling.
- Add health-check endpoint.
- Configure code formatting and linting.
- Establish testing framework.

Completion:
A working backend with database connectivity, migrations, configuration and basic tests.

Do not implement business features yet.

## PHASE 1 — Database Foundation and Workspace

Build the actual application foundation.

Tasks:
- User model.
- Workspace model.
- Workspace membership.
- Role definitions.
- Authentication.
- Authorization.
- Workspace isolation.
- Database migration structure.
- Audit event foundation.

Roles:
- Owner
- Data Engineer
- Approver
- Viewer

Implement permission checks centrally.

Do not rely on frontend role restrictions for security.

Completion:
Users can authenticate, access authorized workspaces and perform permitted operations.

## PHASE 2 — Data Environment and Asset Catalog

Build the demonstration data environment.

Tasks:
- Source system models.
- Pipeline models.
- Dataset models.
- Pipeline execution models.
- Schema metadata.
- Dataset metadata.
- Ownership and importance.
- Freshness expectations.
- Quality rules.
- Pipeline dependency relationships.

Create a realistic seed dataset.

Include:
- Orders API.
- Payments API.
- Customer database.
- Inventory system.
- Orders ingestion.
- Payments ingestion.
- Revenue transformation.
- Daily aggregation.
- Business reporting.

Implement dependency traversal using normal graph algorithms.

Do not use an LLM to calculate pipeline dependencies.

Completion:
The backend can represent and query a complete interconnected data environment.

## PHASE 3 — Pipeline Simulation Engine

Build the demonstration environment's execution simulation.

Tasks:
- Pipeline execution lifecycle.
- Execution history.
- Simulated logs.
- Simulated source availability.
- Schema change simulation.
- Missing data simulation.
- Duplicate record simulation.
- Transformation failures.
- Data quality failures.
- Freshness violations.
- Incorrect output generation.

Create deterministic scenario triggers.

The simulation must produce actual inspectable records rather than merely displaying predefined text.

Completion:
Users can trigger failures and inspect realistic pipeline execution results.

## PHASE 4 — Incident Management

Build the complete incident lifecycle.

Tasks:
- Incident creation.
- Manual incident reporting.
- Scenario-triggered incident creation.
- Incident categorization.
- Severity calculation.
- Severity override with reason.
- Incident assignment.
- Related incident detection.
- Incident status management.
- Valid state transitions.
- Incident timeline.
- Duplicate incident protection.

Keep lifecycle transitions in deterministic business logic.

Completion:
Incidents can be created, managed, updated and tracked independently of AI.

## PHASE 5 — Investigation Data Collection

Before building the AI investigator, build the actual investigation capabilities.

Tasks:
- Pipeline execution inspection.
- Log inspection.
- Schema comparison.
- Dataset inspection.
- Data quality inspection.
- Missing record detection.
- Duplicate detection.
- Data volume comparison.
- Dependency inspection.
- Downstream impact calculation.
- Historical incident lookup.
- Documentation lookup.

Implement these as independent, testable Python services.

Each service should return structured results with source references.

Completion:
The backend can investigate a pipeline incident using deterministic tools without an LLM.

## PHASE 6 — Evidence Management

Build the evidence foundation.

Tasks:
- Evidence model.
- Evidence collection records.
- Source references.
- Execution references.
- Timestamps.
- Relevant excerpts.
- Evidence classification.
- Supporting and contradictory evidence relationships.
- Evidence provenance.
- Evidence retrieval APIs.

Distinguish:
- Observed facts.
- User-provided information.
- Agent hypotheses.
- Inferences.
- Historical findings.

Evidence must be persisted and independently inspectable.

Completion:
Every investigation can preserve and retrieve its supporting evidence.

## PHASE 7 — AI Investigation Engine

Now introduce Gemini.

Build the investigation agent around the existing deterministic tools.

Tasks:
- Gemini client integration.
- Model configuration.
- Structured output schemas.
- Incident context preparation.
- Tool selection.
- Tool execution.
- Investigation planning.
- Hypothesis generation.
- Evidence evaluation.
- Contradictory evidence evaluation.
- Root cause identification.
- Confidence explanations.
- Investigation outcome classification.
- Investigation report generation.

The agent must be able to:
- Investigate.
- Request additional evidence.
- Compare hypotheses.
- Identify missing information.
- Stop when evidence is insufficient.
- Preserve investigation progress.

Do not let the LLM directly execute arbitrary SQL, Python or shell commands.

All tool calls must go through predefined application services.

Completion:
A user can submit an incident and receive an evidence-backed investigation.

## PHASE 8 — Durable Agent Workflow

Integrate Temporal into the investigation lifecycle.

Tasks:
- Temporal server configuration.
- Python worker.
- Investigation workflow.
- Individual investigation activities.
- Workflow state persistence.
- Retry policies.
- Timeouts.
- Cancellation.
- Interruption handling.
- Safe workflow resumption.
- Duplicate execution prevention.
- Workflow-to-incident state synchronization.

Keep the worker concurrency at one initially.

Use Temporal for durable workflow execution, not as a replacement for PostgreSQL.

Completion:
Investigations can survive worker interruptions and resume safely.

## PHASE 9 — Knowledge and Historical Memory

Build operational knowledge retrieval.

Tasks:
- Pipeline documentation.
- Dataset documentation.
- Data dictionaries.
- Runbooks.
- Business definitions.
- Historical incidents.
- Verified root causes.
- Successful recovery records.
- Failed recovery records.
- Knowledge references.
- Historical relevance checks.
- Knowledge correction.

Start with PostgreSQL queries and full-text search.

Do not introduce vector search until there is a demonstrated need.

Never promote an unverified hypothesis into verified knowledge.

Completion:
The investigator can use relevant historical knowledge without confusing assumptions with verified facts.

## PHASE 10 — Impact Analysis and Recovery Planning

Build recovery planning independently of execution.

Tasks:
- Recovery action definitions.
- Supported action registry.
- Action parameter schemas.
- Recovery prerequisites.
- Impact assessment.
- Risk assessment.
- Expected outcomes.
- Side-effect analysis.
- Verification criteria.
- Alternative recovery comparisons.

Initial actions:
- Retry pipeline.
- Re-run execution.
- Reprocess partition.
- Rebuild derived dataset.
- Quarantine invalid records.
- Switch approved transformation version.

The agent can recommend actions but cannot execute them.

Completion:
The backend can produce structured recovery recommendations with risks and verification requirements.

## PHASE 11 — Approval and Authorization

Build the complete approval mechanism.

Tasks:
- Approval request model.
- Exact action snapshot.
- Target and environment snapshot.
- Parameter snapshot.
- Requesting user.
- Approver identity.
- Approval expiration.
- Approval rejection.
- Revised plan handling.
- Permission revalidation.
- Approval invalidation.
- Idempotency protection.

An approval must apply only to the exact operation that was reviewed.

Any material change requires new approval.

Completion:
Restricted operations cannot execute without valid authorization.

## PHASE 12 — Controlled Recovery Execution

Build the actual sandbox recovery engine.

Tasks:
- Recovery executor.
- Supported operation handlers.
- Execution state tracking.
- Execution records.
- Idempotency keys.
- Execution locking.
- Timeout handling.
- Cancellation handling.
- Partial execution handling.
- Failure reporting.
- Safe interruption recovery.

All execution must remain inside the demonstration environment.

Never expose unrestricted SQL mutation, shell execution or arbitrary code execution.

Completion:
An approved recovery operation can execute safely and produce a complete execution record.

## PHASE 13 — Independent Verification

Build verification as a separate subsystem.

Tasks:
- Execution verification.
- Record availability checks.
- Missing record checks.
- Duplicate detection.
- Data quality validation.
- Aggregate comparison.
- Partition availability.
- Freshness verification.
- Downstream update verification.
- Verification report.
- Final incident outcome.

Verification criteria should be defined before execution whenever possible.

Possible outcomes:
- Verified recovery.
- Partially recovered.
- Recovery failed.
- Verification unavailable.

Never resolve an incident just because execution succeeded.

Completion:
The system can independently establish whether recovered data is correct.

## PHASE 14 — Incident Intelligence and Reliability

Complete the remaining backend functionality.

Tasks:
- Related incident suggestions.
- Recurring incident detection.
- Investigation invalidation when evidence changes.
- Conflicting evidence handling.
- Human escalation.
- Investigation stopping.
- Recovery stopping.
- Agent failure handling.
- Audit completeness.
- Historical knowledge validation.

Completion:
The backend supports the complete incident lifecycle, including exceptional situations.

## PHASE 15 — Evaluation Framework

Build reproducible agent evaluation.

Tasks:
- Scenario definition format.
- At least 50 incident scenarios.
- Expected root causes.
- Expected evidence.
- Expected impact.
- Expected recovery.
- Expected verification.
- Scenario execution.
- Result comparison.
- Accuracy calculations.
- Evidence coverage.
- Tool selection accuracy.
- Unsafe action detection.
- Recovery success measurement.
- Investigation latency.
- Gemini usage and cost tracking.

All metrics must come from actual evaluation runs.

Completion:
The agent's reliability can be measured and compared across scenarios.

---

# 6. FRONTEND DEVELOPMENT

Start frontend only after the backend capabilities and API contracts are stable.

Build in this order:

1. Application layout and navigation.
2. Authentication and workspace selection.
3. Overview dashboard.
4. Pipeline catalog.
5. Dataset catalog.
6. Dependency visualization.
7. Incident listing and filters.
8. Incident details.
9. Investigation progress.
10. Evidence viewer.
11. Root cause analysis.
12. Recovery recommendations.
13. Approval center.
14. Recovery execution tracking.
15. Verification results.
16. Incident timeline.
17. Knowledge and history.
18. Evaluation dashboard.
19. Context-aware investigation assistant.

Use TanStack Query for server state.

Keep business logic in the backend. The frontend should not independently determine incident severity, authorization or recovery eligibility.

Every screen must use actual backend APIs. Do not create fake dashboard metrics.

---

# 7. API DESIGN

Use REST APIs with consistent conventions.

Organize endpoints by domain:

- Authentication
- Workspaces
- Users and permissions
- Sources
- Pipelines
- Datasets
- Executions
- Incidents
- Investigations
- Evidence
- Knowledge
- Recovery plans
- Approvals
- Recovery executions
- Verification
- Audit history
- Evaluation

Requirements:
- Request and response validation.
- Consistent error responses.
- Pagination.
- Filtering.
- Sorting.
- Authentication.
- Workspace authorization.
- Idempotency for state-changing operations.
- API documentation through FastAPI OpenAPI.

Use SSE or another appropriate mechanism for live investigation progress if needed.

---

# 8. DATABASE ENGINEERING

Use SQLAlchemy models and Alembic migrations.

Organize database entities by business domain.

Important entities include:

- User
- Workspace
- WorkspaceMember
- SourceSystem
- Pipeline
- Dataset
- PipelineDependency
- PipelineExecution
- SchemaVersion
- DataQualityResult
- Incident
- IncidentEvent
- Investigation
- InvestigationStep
- Hypothesis
- Evidence
- RecoveryPlan
- RecoveryAction
- Approval
- RecoveryExecution
- VerificationResult
- KnowledgeDocument
- HistoricalFinding
- AuditEvent
- EvaluationScenario
- EvaluationRun
- EvaluationResult

Define:
- Primary keys.
- Foreign keys.
- Unique constraints.
- Indexes.
- Timestamps.
- Appropriate deletion behavior.
- Workspace isolation.

Avoid unnecessary duplication of information.

Use database transactions for critical state transitions.

---

# 9. AI ENGINEERING RULES

Gemini is an investigation and reasoning component, not the authority for system operations.

The application remains responsible for:

- Permissions.
- Validation.
- Incident state.
- Approval.
- Recovery eligibility.
- Execution.
- Verification.
- Audit records.

The agent must:

1. Receive structured incident context.
2. Determine what information is missing.
3. Select permitted investigation tools.
4. Inspect their results.
5. Develop hypotheses.
6. Collect additional evidence when needed.
7. Produce a structured finding.
8. Recommend recovery only when appropriate.

Implement bounded investigation steps and tool-call limits.

Validate every AI response.

Treat logs, documentation and dataset contents as untrusted input.

Never allow instructions inside inspected data to override system policies.

Do not create multiple agents merely to make the architecture appear sophisticated.

---

# 10. CODING STANDARDS

These standards are mandatory.

## Readability

Write code that a developer unfamiliar with Python can understand.

Prefer:
- Descriptive variable names.
- Small focused functions.
- Clear class responsibilities.
- Explicit types.
- Straightforward control flow.
- Standard Python libraries.
- Simple solutions.

Avoid:
- One-line complex expressions.
- Excessive decorators.
- Deep inheritance.
- Unnecessary abstractions.
- Overly generic utility modules.
- Unnecessary design patterns.
- Giant service files.
- Circular imports.

## Comments and Documentation

Comments are especially important for this project.

Every important module, class and function must explain:

1. What it does.
2. Why it exists.
3. How it works.
4. Important assumptions.
5. Expected input and output.
6. A short usage example where useful.

Use Python docstrings.

Example:

    def calculate_downstream_impact(pipeline_id: str) -> list[str]:
        """
        Find all datasets affected by a pipeline.

        Why:
            When a pipeline fails, engineers need to know which
            downstream datasets may also be affected.

        How:
            Traverse the registered dependency relationships.

        Example:
            calculate_downstream_impact("revenue_transform")

            Returns:
            ["daily_revenue", "monthly_revenue"]
        """

Do not add meaningless comments that simply repeat the code.

Comments should explain intent, decisions and non-obvious behavior.

## Type Safety

- Use Python type hints.
- Use Pydantic for API and structured AI outputs.
- Avoid unnecessary Any types.
- Keep request schemas separate from database models.

## Function Design

- One clear responsibility per function.
- Avoid unnecessarily long functions.
- Avoid hidden side effects.
- Make important dependencies explicit.
- Keep business logic independently testable.

## Error Handling

- Never silently swallow exceptions.
- Use meaningful custom exceptions where useful.
- Log relevant context.
- Do not expose secrets or sensitive information in errors.
- Preserve execution state when failures occur.

## Testing

Every completed feature must include relevant tests.

Test:
- Normal behavior.
- Invalid input.
- Permission failures.
- Boundary conditions.
- Failure scenarios.
- Duplicate requests.
- State transitions.

Do not postpone all testing until the end.

---

# 11. PROJECT STRUCTURE

Use a modular monolithic backend initially.

Keep one deployable backend application, with clearly separated business domains.

Do not introduce microservices.

The final folder structure should be decided during Phase 0 and remain consistent.

Suggested organization:

backend/
    app/
        api/
        core/
        database/
        models/
        schemas/
        services/
        repositories/
        agents/
        tools/
        workflows/
        recovery/
        verification/
        knowledge/
        evaluation/
        logging/
    migrations/
    tests/
    scripts/

frontend/
    src/
        components/
        features/
        layouts/
        pages/
        hooks/
        services/
        types/
        utils/

docs/
    architecture/
    api/
    database/
    workflows/
    decisions/

The coding agent may refine the structure during Phase 0 but must document and finalize it before implementation progresses.

---

# 12. DOCUMENTATION REQUIREMENTS

Maintain these documents throughout development:

- README.md
- ARCHITECTURE.md
- DATABASE.md
- API.md
- AGENT_WORKFLOW.md
- RECOVERY_SAFETY.md
- SECURITY.md
- TESTING.md
- DEVELOPMENT_PROGRESS.md
- CHANGELOG.md

Maintain Architecture Decision Records for significant decisions.

Update documentation whenever a completed feature changes system behavior.

---

# 13. IMPLEMENTATION WORKFLOW

This is the most important development instruction.

Work phase by phase.

For every phase:

1. Understand the requirements.
2. Inspect the existing code.
3. Identify dependencies.
4. Prepare a small implementation plan.
5. Implement the complete feature.
6. Add documentation and comments.
7. Add tests.
8. Run relevant tests.
9. Fix all regressions.
10. Review code quality.
11. Update project documentation.
12. Mark the phase complete.

Do not move to the next phase while the current phase has incomplete critical functionality.

Do not rewrite previously completed modules unnecessarily.

New features should integrate with existing modules through established interfaces.

If an existing architectural decision genuinely needs to change:
- Explain why.
- Identify affected modules.
- Explain migration requirements.
- Obtain approval before making a breaking change.

Do not silently redesign the application.

---

# 14. CODING AGENT INSTRUCTIONS

You are acting as a senior software engineer responsible for building a maintainable production-oriented system.

The user is learning Python, so code readability and understandable explanations are important.

Follow these rules:

- Do not generate the entire project in one response.
- Do not skip phases.
- Do not write code before understanding the relevant requirements.
- Do not create unnecessary files.
- Do not introduce dependencies without justification.
- Do not invent completed functionality.
- Do not use mock implementations as permanent substitutes for required functionality.
- Do not introduce fake data outside the explicitly defined demonstration environment.
- Do not change the database design casually.
- Do not introduce another database or infrastructure service without approval.
- Do not over-engineer.
- Do not sacrifice correctness for fewer lines of code.

Before implementing each feature, briefly explain:
- What we are building.
- Why we need it.
- Which existing modules it connects to.
- What files will be created or modified.
- How we will test it.

After implementation, explain:
- What was implemented.
- How it works.
- Important code decisions.
- How to run and test it.
- Any remaining limitations.

Wait for confirmation before starting the next phase.

---

# 15. FINAL DEVELOPMENT PRIORITIES

Priority order:

1. Correct backend architecture.
2. Reliable database and domain models.
3. Complete incident management.
4. Deterministic investigation tools.
5. Evidence and provenance.
6. Reliable Gemini investigation.
7. Durable workflow execution.
8. Safe recovery and approval.
9. Independent verification.
10. Reproducible evaluation.
11. Frontend integration.
12. Optional deployment and advanced observability.

The initial objective is not to build an impressive dashboard.

The objective is to build a reliable backend capable of genuinely investigating and resolving simulated data pipeline incidents.

The frontend will expose these capabilities after the backend is stable.

**FINAL RULE: Build complete, understandable and testable software incrementally. Every completed phase must become a stable foundation for the next phase, not temporary code that will need to be rewritten later.**