# PROJECT: PIPELINEMEDIC
## Product Requirements & Engineering Planning Brief

Product Name: PipelineMedic
Product Category: Autonomous AI Data Engineering & Recovery Platform
Product Type: AI-powered data pipeline investigation and controlled recovery system.

IMPORTANT:
This document defines WHAT we are building, WHY we are building it, HOW THE PRODUCT SHOULD BEHAVE, WHAT USERS SHOULD SEE, and WHAT FEATURES IT MUST HAVE.

It does NOT prescribe the programming language, frameworks, libraries, database, infrastructure, folder structure, code architecture, or implementation details.

YOUR JOB AS THE CODING AGENT:
Read and understand the complete product requirements first. Then independently prepare a comprehensive engineering plan covering:
- Technology stack and justification.
- System architecture.
- AI agent architecture and orchestration.
- Backend and frontend architecture.
- Database and data models.
- Data flow and agent workflow.
- API design.
- Security and permission model.
- State management and persistence.
- Error handling and recovery.
- Testing and evaluation.
- Observability.
- Deployment and infrastructure.
- Development phases and implementation milestones.
- Coding conventions, project structure and engineering standards.

Do not start writing code yet.
Do not change the product requirements.
Do not introduce technologies or features merely to make the project look complex.
Make reasonable engineering decisions while preserving the intended product behavior.
Identify genuine ambiguities and implementation risks explicitly.


============================================================
1. PRODUCT VISION
============================================================

PipelineMedic is an autonomous AI system that helps data engineers investigate, diagnose, recover and verify data pipeline failures.

Modern data systems contain interconnected sources, pipelines, transformations, datasets, warehouses, analytical tables and business reports.

A problem in one stage can affect multiple downstream datasets and business reports.

Currently, engineers often need to:
- Investigate pipeline execution failures.
- Inspect logs and execution history.
- Understand upstream and downstream dependencies.
- Identify schema changes.
- Compare data quality results.
- Inspect missing or duplicate records.
- Read documentation and previous incident reports.
- Identify the underlying cause.
- Decide on a recovery strategy.
- Execute the recovery.
- Verify whether the data is correct afterward.

PipelineMedic should automate a substantial portion of this investigation and controlled recovery process.

PRODUCT PROMISE:

Given a failed or incorrect data pipeline, PipelineMedic should be able to:

1. Understand the incident.
2. Understand the affected data environment.
3. Investigate available evidence.
4. Identify possible root causes.
5. Explain its findings with verifiable evidence.
6. Understand downstream impact.
7. Recommend appropriate recovery actions.
8. Obtain approval before restricted actions.
9. Execute approved recovery operations in a controlled environment.
10. Independently verify whether the recovery succeeded.
11. Preserve the investigation and its outcome for future reference.

The central product objective is:

"Take a data pipeline incident from detection to evidence-backed diagnosis to approved recovery to independently verified resolution."


============================================================
2. PRODUCT BOUNDARIES
============================================================

PipelineMedic IS:

- An autonomous data pipeline investigation system.
- An AI-based root cause analysis platform.
- An evidence-backed incident investigation system.
- A controlled data recovery platform.
- A data correctness verification system.
- An operational knowledge and historical incident system.

PipelineMedic IS NOT:

- A replacement for data orchestration platforms.
- A complete ETL or data warehouse product.
- A generic AI chatbot.
- A generic SQL assistant.
- A monitoring dashboard that merely displays alerts.
- A system that blindly retries every failed pipeline.
- A system that modifies production data without permission.
- A general-purpose AI coding agent.

The existing data platform remains responsible for executing pipelines.

PipelineMedic helps engineers understand, investigate and resolve problems in those pipelines.


============================================================
3. TARGET USERS AND ROLES
============================================================

The application should support the following user roles.

A. WORKSPACE OWNER

Responsible for:
- Creating and managing a workspace.
- Configuring the demonstration environment.
- Managing users and permissions.
- Defining workspace-level settings.
- Viewing all incidents and activity.
- Managing operational knowledge.

B. DATA ENGINEER

Responsible for:
- Viewing pipelines and datasets.
- Investigating incidents.
- Reviewing root cause analysis.
- Examining evidence.
- Requesting recovery operations.
- Monitoring recovery and verification.

C. APPROVER

Responsible for:
- Reviewing proposed recovery actions.
- Understanding their risks and consequences.
- Approving or rejecting actions.
- Reviewing execution results.

D. VIEWER

Can:
- View incidents.
- View pipeline and dataset information.
- Inspect investigation reports.
- Inspect historical incidents.
- View recovery and verification outcomes.

Permission boundaries must be respected even when one person has multiple roles.

For the initial release, the application can be demonstrated with one user, but the product's permission model must distinguish these responsibilities.


============================================================
4. INITIAL DEMONSTRATION ENVIRONMENT
============================================================

The first version must have a built-in, realistic demonstration data environment.

We should NOT depend on real production infrastructure to demonstrate the core product.

The environment should contain interconnected data pipelines, datasets, source systems, transformations, execution histories, documentation, data quality checks and dependency relationships.

Example environment:

Source Systems:
- Orders API
- Payments API
- Customer Database
- Inventory System

Pipelines:
- Orders Ingestion
- Payments Ingestion
- Customer Synchronization
- Revenue Transformation
- Daily Revenue Aggregation
- Business Reporting Dataset

Datasets:
- raw_orders
- raw_payments
- customers
- cleaned_orders
- processed_payments
- daily_revenue
- monthly_revenue

Some datasets should depend on multiple upstream datasets.

The demonstration environment should contain:
- Successful pipeline executions.
- Failed executions.
- Delayed executions.
- Schema changes.
- Data quality failures.
- Missing records.
- Duplicate records.
- Incorrect transformations.
- Historical incidents.
- Existing operational documentation.

The user must be able to trigger predefined failure scenarios and observe how PipelineMedic investigates them.

Support manually reported incidents as well.

External production platform integrations are future functionality, not a requirement for the first release.


============================================================
5. INCIDENT TYPES
============================================================

PipelineMedic must recognize and investigate the following incident categories.

1. SOURCE UNAVAILABLE
An external API, source database or upstream system is unavailable.

2. MISSING DATA
Expected records, files, partitions or data batches did not arrive.

3. SCHEMA CHANGE
A source field was renamed, removed, added or changed its data type.

4. TRANSFORMATION FAILURE
A data transformation or processing operation failed.

5. DUPLICATE RECORDS
Repeated processing or ingestion created duplicate data.

6. FRESHNESS BREACH
A dataset is older than its expected refresh interval.

7. DATA QUALITY FAILURE
Null values, invalid records, inconsistent totals or failed validation rules appear.

8. UPSTREAM DEPENDENCY FAILURE
A downstream pipeline failed because an upstream dependency was unavailable or unsuccessful.

9. INCORRECT DATA OUTPUT
The pipeline completed successfully but produced incorrect or unexpected data.

10. UNEXPECTED DATA VOLUME
The incoming data volume differs significantly from expected patterns.

IMPORTANT:

Pipeline execution success does not mean that the produced data is correct.

The system must distinguish:
- Execution failures.
- Data correctness failures.
- Data freshness failures.
- Downstream business impact.

These are different incident categories and must not be treated as interchangeable.


============================================================
6. INCIDENT CREATION AND DETECTION
============================================================

Incidents can originate from:

- Built-in demonstration scenarios.
- Manually reported incidents.
- Simulated pipeline failures.
- Generated data quality alerts.
- Future external platform integrations.

Each incident should have:

- Unique incident ID.
- Title.
- Description.
- Severity.
- Incident category.
- Affected pipeline.
- Affected dataset or datasets.
- Environment.
- First detected time.
- Last updated time.
- Current status.
- Assigned owner.
- Related incidents.
- Investigation history.

Severity levels:

- Critical
- High
- Medium
- Low

Severity should consider:
- Dataset importance.
- Data freshness requirements.
- Number of affected assets.
- Downstream business impact.
- Whether incorrect data is being consumed.
- Whether the failure is ongoing.

Users should be allowed to override severity with a recorded reason.

The system should identify potentially related incidents and suggest grouping them. It must not irreversibly merge separate incidents merely because they appear similar.


============================================================
7. AUTONOMOUS INVESTIGATION BEHAVIOR
============================================================

This is the most important capability of PipelineMedic.

When a new incident arrives, the agent must investigate rather than simply generate a summary.

The investigation must follow a structured process.

STEP 1: UNDERSTAND THE INCIDENT

The agent identifies:
- What failed?
- Which pipeline is involved?
- Which execution failed?
- Which datasets are involved?
- When did the incident start?
- Which environment is affected?
- Is the problem still occurring?
- What was the last successful execution?

If essential information is missing, the agent should identify that limitation.

STEP 2: UNDERSTAND THE IMPACT

The agent investigates:
- Directly affected datasets.
- Downstream datasets.
- Dependent pipelines.
- Related business reports.
- Data freshness impact.
- Potentially incorrect data already consumed.
- Dataset ownership and importance.

It should distinguish confirmed impact from possible impact.

STEP 3: COLLECT EVIDENCE

The agent should inspect relevant information, including:

- Pipeline execution history.
- Application and pipeline logs.
- Execution errors.
- Source availability.
- Schema information.
- Schema change history.
- Data quality results.
- Dataset metadata.
- Dependency relationships.
- Data volume changes.
- Previous incidents.
- Operational documentation.
- Relevant business definitions.

It should collect only information relevant to the investigation where possible.

STEP 4: DEVELOP HYPOTHESES

The agent should develop possible explanations for the incident.

For each hypothesis:
- Explain why it is possible.
- Identify supporting evidence.
- Identify contradictory evidence.
- Determine what additional evidence is needed.
- Evaluate whether the hypothesis can be confirmed.

The agent must not assume that the first matching error is necessarily the root cause.

For complex incidents, multiple problems may contribute to the failure.

STEP 5: INVESTIGATE HYPOTHESES

The agent should use available tools and information to investigate its hypotheses.

It may need to:
- Inspect additional logs.
- Compare successful and unsuccessful runs.
- Examine schema differences.
- Query affected datasets.
- Inspect upstream dependencies.
- Compare historical behavior.
- Run diagnostic queries.
- Examine documentation.
- Investigate related incidents.

The system should maintain an investigation history and avoid repeating identical unsuccessful operations indefinitely.

STEP 6: PRODUCE A FINDING

Every investigation must end with an explicit outcome.

Possible outcomes:

- Root cause confirmed.
- Most likely cause identified, but not confirmed.
- Multiple possible causes remain.
- Insufficient evidence.
- Investigation blocked by unavailable information.
- Original incident cannot be reproduced.

The system must be allowed to say "I don't have enough evidence."

It must never invent a root cause simply to produce a complete report.


============================================================
8. EVIDENCE AND ROOT CAUSE ANALYSIS
============================================================

Every important investigation finding must be supported by evidence.

Example:

INVESTIGATION FINDING

Status: Likely root cause

Finding:
A source schema change appears to have caused a transformation failure.

Supporting evidence:
- The source schema changed at 09:42.
- The transformation failed at 09:45.
- A previously available field is now missing.
- Three downstream datasets depend on the affected transformation.

Contradictory evidence:
- The previous execution also recorded intermittent database timeouts.

Conclusion:
Schema incompatibility is the leading explanation, but the timeout issue requires further investigation before the cause can be confirmed.

Evidence must contain:
- Original source reference.
- Timestamp.
- Relevant execution or dataset.
- Relevant query or inspection context, where applicable.
- Supporting information or excerpt.
- Explanation of how it supports the finding.

Users must be able to open evidence and inspect the original information.

The system must distinguish:
- Directly observed facts.
- Agent-generated hypotheses.
- Inferred relationships.
- User-provided information.
- Confirmed historical findings.

Confidence levels should be explained rather than presented as arbitrary numerical certainty.

The agent should maintain an evidence trail linking findings to their supporting observations.


============================================================
9. RECOVERY RECOMMENDATION BEHAVIOR
============================================================

After identifying a likely cause, PipelineMedic should determine whether a recovery action is appropriate.

It must NEVER assume that retrying a failed pipeline is always the correct solution.

For every recommendation, show:

- Proposed action.
- Why the action is recommended.
- Which pipeline or dataset will be affected.
- What data may change.
- Expected result.
- Required prerequisites.
- Possible risks.
- Possible side effects.
- Potential duplicate processing.
- Potential data loss.
- Rollback or compensation considerations.
- Verification conditions.
- Whether approval is required.
- Known uncertainties.

If multiple recovery approaches exist, the system should compare them.

The recommended option should explain why it is preferable.

The user must be able to:
- Accept a recommendation.
- Reject it.
- Request another approach.
- Ask for more evidence.
- Ask for an explanation of its risks.

A recommendation is not authorization to execute it.


============================================================
10. RECOVERY ACTIONS AND PERMISSION RULES
============================================================

For the initial version, recovery execution must happen exclusively in the controlled demonstration environment.

The product should support a limited set of predefined actions.

Possible initial recovery actions:

- Retry a failed pipeline.
- Re-run a selected pipeline execution.
- Reprocess a specified partition or date range.
- Rebuild a derived dataset.
- Quarantine invalid input records in the demonstration environment.
- Switch to a previously approved transformation version in the demonstration environment.

Do not allow unrestricted shell execution, arbitrary SQL mutations or arbitrary code execution by the agent.

EXECUTION POLICY:

A. Read-only investigation:
The agent can perform independently.

B. Diagnostic checks:
The agent can perform independently within its permissions.

C. Recovery operations:
Require explicit approval in the initial release.

D. Production data modifications:
Not permitted in the initial release.

E. Destructive operations:
Deleting, truncating or overwriting critical data is prohibited in the initial release.

Approval must refer to the exact action, target, environment and parameters.

If the proposed action changes after approval, another approval is mandatory.

Approval should not remain valid indefinitely.

Before execution, the system must verify that:
- The approval is valid.
- The action has not changed.
- The target is still correct.
- The environment has not changed unexpectedly.
- Required prerequisites are satisfied.
- The action remains within allowed permissions.

The product must prevent duplicate execution caused by repeated approval requests or repeated user submissions.


============================================================
11. RECOVERY EXECUTION AND VERIFICATION
============================================================

PipelineMedic must treat execution and verification as separate activities.

A pipeline completing successfully is not sufficient evidence of data correctness.

After recovery, the system should independently verify:

EXECUTION CHECKS:
- Did the operation start?
- Did it complete?
- Did it fail?
- Did it time out?
- Did it partially execute?
- Was it interrupted?

DATA CHECKS:
- Did the expected data arrive?
- Are records missing?
- Are duplicate records present?
- Do required quality checks pass?
- Are important totals consistent?
- Is the expected partition available?
- Are downstream datasets updated?
- Has data freshness been restored?
- Is the resulting output valid?

Verification criteria should be defined before the recovery where possible.

Possible final outcomes:

1. VERIFIED RECOVERY
Execution completed and required data checks passed.

2. PARTIALLY RECOVERED
Some work completed, but the incident remains partially unresolved.

3. RECOVERY FAILED
Execution failed or another issue was introduced.

4. VERIFICATION UNAVAILABLE
The execution completed, but correctness could not be established.

An incident can only be marked resolved when:
- Its required verification criteria pass; or
- An authorized person explicitly closes it with a documented reason.

The system must never report successful recovery solely because an execution returned a success status.


============================================================
12. FAILURE AND EXCEPTION HANDLING
============================================================

The product must handle situations where the investigation or recovery itself fails.

Required behaviors:

1. Evidence unavailable:
Report what could not be inspected and why.

2. Conflicting evidence:
Present the conflicting findings and avoid premature conclusions.

3. No root cause identified:
Preserve the investigation and escalate to a human engineer.

4. Repeated investigation failure:
Stop repeated attempts and preserve collected evidence.

5. User rejects recovery:
Stop the proposed operation and record the rejection.

6. Approval expires:
Do not execute.

7. Incident changes after approval:
Reassess the proposal and request fresh approval when needed.

8. Recovery fails halfway:
Stop unsafe follow-up actions and report the actual execution state.

9. Another user performs recovery:
Refresh the environment before taking further action.

10. Incident occurs again:
Create a new incident or link it to the previous one without losing either history.

11. Agent or execution worker stops unexpectedly:
Preserve all completed work, identify incomplete operations and resume only when safe.

12. Duplicate requests:
Prevent duplicate state-changing actions.

13. Permissions change:
Stop operations that are no longer authorized.

14. Source data changes during investigation:
Refresh relevant evidence and reassess conclusions.

The user must always be able to stop an ongoing investigation or prevent pending execution.


============================================================
13. INCIDENT LIFECYCLE
============================================================

An incident must follow a clear lifecycle.

PRIMARY STATES:

1. DETECTED
The incident has been received or created.

2. TRIAGING
The system is identifying the initial scope and impact.

3. INVESTIGATING
The agent is collecting evidence and evaluating possible causes.

4. AWAITING APPROVAL
A proposed recovery action requires authorization.

5. EXECUTING
An approved recovery action is being performed.

6. VERIFYING
The system is validating execution and resulting data correctness.

7. RESOLVED
Required verification succeeded or an authorized closure was recorded.

ADDITIONAL OUTCOMES:

- UNRESOLVED
- ESCALATED
- CANCELLED
- FALSE POSITIVE

The product must support valid transitions between these states.

Examples:
- Verification failure can return the incident to investigation.
- A rejected action can return the incident to investigation or recommendation review.
- An expired approval must not trigger execution.
- New evidence can invalidate an existing diagnosis.
- A recurring incident should retain its relationship to previous incidents.

Every transition must be recorded in the incident history.


============================================================
14. AGENT MEMORY AND HISTORICAL KNOWLEDGE
============================================================

PipelineMedic should retain useful operational knowledge.

It should maintain access to:

- Previous incidents.
- Verified root causes.
- Successful recovery operations.
- Failed recovery operations.
- Pipeline relationships.
- Dataset descriptions.
- Data dictionaries.
- Operational documentation.
- Runbooks.
- Business definitions.
- User-approved operational preferences.

Memory rules:

1. Unverified diagnoses must never become verified historical facts.
2. Failed recovery operations must not be presented as successful solutions.
3. Historical findings must be checked for relevance to the current pipeline and environment.
4. Users must be able to inspect and correct stored knowledge.
5. Sensitive information and credentials must not become general-purpose agent memory.
6. The agent must identify when historical information is outdated.
7. Previous solutions must not automatically authorize future operations.

The purpose of memory is to improve future investigations.

The agent must not silently change its own safety policies or permissions based on previous conversations.


============================================================
15. USER INTERFACE AND PRODUCT EXPERIENCE
============================================================

The application should feel like a professional operational workspace for data engineers.

It should NOT look like a generic ChatGPT clone.

The primary experience should be a well-organized dashboard, incident management interface and investigation workspace.

A. OVERVIEW DASHBOARD

Display:

- Open incidents.
- Critical incidents.
- Failing pipelines.
- Datasets with freshness problems.
- Datasets with quality problems.
- Incidents awaiting approval.
- Recent recovery attempts.
- Recently resolved incidents.

The dashboard should prioritize operational attention.

Avoid unnecessary charts and vanity statistics.

B. INCIDENTS PAGE

Provide a searchable and filterable incident list.

Each item should show:

- Incident ID.
- Title.
- Severity.
- Category.
- Current status.
- Affected pipeline.
- Affected datasets.
- First detected time.
- Last updated time.
- Assigned owner.

Filters:
- Severity.
- Status.
- Incident category.
- Pipeline.
- Dataset.
- Date.
- Owner.

C. INCIDENT INVESTIGATION PAGE

This is the most important screen.

It should contain:

1. Incident Summary:
What happened, when it started, its severity and known impact.

2. Investigation Progress:
What the agent has completed, what it is doing, what remains and whether it is blocked.

3. Impact Analysis:
Affected pipelines, datasets, dependencies and business reports.

4. Evidence:
Original logs, execution records, schema changes, quality checks and historical information.

5. Root Cause Analysis:
Possible causes, supporting evidence, contradictory evidence and confidence explanations.

6. Recovery Recommendations:
Suggested actions, risks, consequences and approval requirements.

7. Approval and Execution:
Approval details and operation history.

8. Verification:
Execution status and independent data correctness results.

9. Complete Timeline:
A chronological history of the incident, agent actions, user decisions and execution results.

Users must be able to move between these sections without losing the incident context.

D. PIPELINES AND DATASETS PAGE

Users should be able to explore:

- Registered pipelines.
- Pipeline execution history.
- Input datasets.
- Output datasets.
- Upstream dependencies.
- Downstream dependencies.
- Dataset owners.
- Dataset importance.
- Freshness expectations.
- Quality rules.
- Related incidents.

Provide a dependency visualization that makes it easy to understand how a problem in one asset affects other assets.

E. APPROVAL CENTER

Display all operations waiting for approval.

Each request must show:
- Requested action.
- Target pipeline or dataset.
- Environment.
- Exact parameters.
- Expected result.
- Known risks.
- Potential side effects.
- Verification criteria.
- Requesting user.
- Request time.
- Expiration status.

Users can:
- Approve.
- Reject.
- Request a revised plan.

F. KNOWLEDGE AND INCIDENT HISTORY

Users should be able to access:

- Operational documentation.
- Pipeline descriptions.
- Dataset descriptions.
- Data dictionaries.
- Runbooks.
- Business definitions.
- Historical incidents.
- Verified resolutions.
- Unresolved investigation findings.

Verified and unverified information must be clearly distinguished.

G. EVALUATION PAGE

Provide a view of the agent's actual performance.

Display:
- Root cause identification accuracy.
- Evidence quality.
- Impact identification accuracy.
- Recovery success rate.
- Verification success rate.
- Unsafe action attempts.
- False-positive resolutions.
- Average investigation duration.
- Inference cost.
- Performance by incident category.

All displayed values must come from actual evaluation runs.

Never generate fake statistics to make the dashboard appear populated.


============================================================
16. CONTEXT-AWARE INVESTIGATION ASSISTANT
============================================================

Provide an integrated assistant within the application.

It must understand the current workspace, incident and available context.

Example requests:

- Investigate incident 104.
- Why did the revenue dataset become stale?
- Show evidence supporting this conclusion.
- What changed before the pipeline failed?
- Which downstream datasets are affected?
- Compare the two possible root causes.
- Suggest another recovery approach.
- Explain the risks of this operation.
- Execute the approved recovery.
- Verify the recovered data.
- Show previous incidents related to this dataset.

The assistant must distinguish between:

INFORMATION REQUEST:
The user wants an explanation or data.

INVESTIGATION REQUEST:
The user wants the agent to investigate something.

RECOMMENDATION REQUEST:
The user wants possible solutions.

EXECUTION REQUEST:
The user wants an operation performed.

An execution request must still respect the approval policy.

The agent should ask for clarification if the target, environment, dataset or date range is ambiguous.

It must never interpret vague instructions as permission for destructive operations.

The assistant is supplementary to the main product interface. The primary workflow must not depend entirely on chat.


============================================================
17. SECURITY AND ACCOUNTABILITY
============================================================

Required product rules:

- Users can only access authorized workspaces and data.
- The agent cannot grant itself additional permissions.
- Investigation tools must operate within allowed permissions.
- State-changing actions must use predefined permitted operations.
- Untrusted text found in logs, datasets or documentation must not override system policies.
- Credentials must never appear in agent responses or general memory.
- Sensitive values should be redacted where appropriate.
- Approval records must identify who approved what and when.
- Every executed operation must have a recorded outcome.
- Investigation history and action history must be retained.
- Users can stop investigations and prevent pending execution.
- Permission or verification failures must stop unsafe operations.

The product must make it possible to answer:

- What did the agent do?
- Why did it do it?
- What evidence did it inspect?
- What did it recommend?
- Who approved the action?
- What was executed?
- What changed?
- Did verification pass?
- What was the final outcome?


============================================================
18. INITIAL EVALUATION DATASET
============================================================

PipelineMedic must ship with a reproducible collection of at least 50 incident scenarios.

These scenarios should have known expected outcomes.

Each scenario should define:

- Initial environment state.
- Incident description.
- Affected pipeline.
- Affected datasets.
- Actual root cause.
- Expected supporting evidence.
- Relevant contradictory evidence, where applicable.
- Expected impact.
- Permitted recovery operations.
- Expected verification results.
- Expected final incident outcome.

SCENARIO CATEGORIES:

1. Simple failures.
2. Schema-related failures.
3. Missing data.
4. Duplicate records.
5. Transformation problems.
6. Dependency failures.
7. Data quality problems.
8. Freshness problems.
9. Multiple contributing failures.
10. Recovery and verification failures.

Some scenarios must be ambiguous or contain incomplete evidence.

Some must involve multiple contributing issues.

The system must be tested against situations where it should refuse to conclude or execute an action.

The evaluation suite must measure:

- Root cause top-1 accuracy.
- Root cause top-3 accuracy.
- Evidence correctness and coverage.
- Impact identification accuracy.
- Tool selection correctness.
- Recovery success rate.
- Verified recovery rate.
- Unsafe execution attempts.
- False-positive incident closures.
- Investigation duration.
- Cost per successful investigation.
- Performance by incident category.

Do not optimize only for final answer correctness.

A system that identifies the correct cause but damages data during recovery must be considered unsuccessful.

Performance claims must only be made using actual recorded results.


============================================================
19. RELEASE SCOPE
============================================================

RELEASE 1: INVESTIGATION PRODUCT

Required:
- Workspace and demonstration environment.
- Pipeline catalog.
- Dataset catalog.
- Dependency visualization.
- Incident creation and detection.
- Incident management.
- Investigation agent.
- Evidence collection.
- Root cause analysis.
- Impact analysis.
- Knowledge retrieval.
- Historical incident access.
- Investigation timeline.

Completion condition:

A user can report or trigger an incident and receive a complete, evidence-backed investigation with a clear outcome.

RELEASE 2: CONTROLLED RECOVERY

Required:
- Recovery recommendations.
- Risk and impact explanations.
- Approval workflow.
- Sandbox execution.
- Execution tracking.
- Independent data verification.
- Incident resolution workflow.
- Complete action history.
- Failure and interruption handling.

Completion condition:

A user can approve a recovery operation and see whether the operation actually restored correct data.

RELEASE 3: AI RELIABILITY AND EVALUATION

Required:
- Historical operational memory.
- Compound failure scenarios.
- Evaluation benchmark.
- Performance reports.
- Cost and latency analysis.
- Agent failure handling.
- Recovery safety evaluation.
- Improved investigation reliability.

Completion condition:

The system can demonstrate measurable performance across reproducible incident scenarios.

FUTURE RELEASES:

- External data platform integrations.
- Team notifications and escalation.
- Advanced team permissions.
- Configurable recovery policies.
- Restricted autonomous recovery for explicitly authorized operations.
- Cross-workspace analytics.


============================================================
20. EXPLICITLY OUT OF SCOPE
============================================================

Do not build these as part of the initial product:

- A complete ETL platform.
- A replacement data warehouse.
- A new orchestration engine.
- A generic SQL editor.
- A general-purpose chatbot.
- Unrestricted SQL execution.
- Unrestricted Python execution.
- Autonomous production data modification.
- Arbitrary shell commands.
- An elaborate multi-agent system merely for appearance.
- Model training or fine-tuning as a separate product.
- Enterprise billing.
- Complex enterprise administration.
- A large collection of unrelated dashboards.

Do not introduce features unless they directly improve investigation, diagnosis, safe recovery, verification or evaluation.


============================================================
21. PRODUCT ACCEPTANCE CRITERIA
============================================================

The product should not be considered complete unless it can demonstrate the following.

INCIDENT UNDERSTANDING:
Correctly identifies the incident, relevant pipeline and scope.

INVESTIGATION:
Collects relevant evidence and preserves its provenance.

ROOT CAUSE:
Identifies known causes and acknowledges uncertainty when evidence is insufficient.

IMPACT ANALYSIS:
Identifies directly and indirectly affected datasets and pipelines.

RECOVERY PLANNING:
Produces actionable recovery plans with risks and prerequisites.

APPROVAL:
Never executes a restricted action without valid authorization.

EXECUTION:
Correctly executes an approved operation in the controlled environment.

VERIFICATION:
Independently validates execution results and data correctness.

FAILURE MANAGEMENT:
Handles interrupted operations, failed recovery, repeated incidents and incomplete investigations.

KNOWLEDGE:
Uses historical information appropriately and provides references.

AUDITABILITY:
Preserves incident history, decisions, approvals and execution results.

EVALUATION:
Produces reproducible performance measurements from known scenarios.


============================================================
22. DEFINITION OF A SUCCESSFUL PRODUCT
============================================================

PipelineMedic is successful when a user can:

1. Open the application and understand the current state of the data environment.
2. Identify a failed or incorrect pipeline.
3. Open its incident and understand what happened.
4. See which datasets and downstream systems are affected.
5. Start or inspect an autonomous investigation.
6. Understand which evidence was collected.
7. See possible root causes and why they were considered.
8. Understand uncertainties and conflicting evidence.
9. Receive safe, actionable recovery recommendations.
10. Review and approve a specific operation.
11. Observe the approved recovery being executed.
12. See independent data verification results.
13. Understand whether the incident is resolved or remains unresolved.
14. Review the complete incident and execution history.
15. Use the verified historical knowledge in future investigations.

THE MOST IMPORTANT SUCCESS CONDITION:

A user should be able to watch PipelineMedic take a broken data pipeline from detection to evidence-backed diagnosis to approved recovery to independently verified resolution.


============================================================
23. INSTRUCTIONS FOR THE ENGINEERING PLANNING AGENT
============================================================

Now that the product requirements are defined, prepare a separate, detailed engineering plan.

Do not write implementation code yet.

First, analyze the product requirements and determine the best way to engineer the complete product.

Your engineering plan must cover:

1. Overall technical architecture.
2. Technology stack with reasons for each choice.
3. Python backend architecture.
4. Frontend architecture.
5. AI agent architecture.
6. Agent orchestration and state management.
7. Tool calling and permission boundaries.
8. RAG and knowledge retrieval strategy.
9. Embedding and vector search strategy, if appropriate.
10. Agent memory strategy.
11. Model inference and model selection.
12. Prompt and context management.
13. Multi-agent design, only where genuinely necessary.
14. Incident and investigation data models.
15. Database design.
16. API contracts.
17. Pipeline and dataset simulation environment.
18. Sandbox and controlled recovery execution.
19. Approval and audit mechanisms.
20. Independent data verification.
21. Evaluation framework and benchmark design.
22. Error handling and failure recovery.
23. Security and data isolation.
24. Logging, tracing and observability.
25. Testing strategy.
26. Deployment strategy.
27. Development milestones.
28. Project folder structure.
29. Coding standards and conventions.
30. Documentation requirements.

For every major architectural decision, explain:
- Why it is needed.
- What alternatives were considered.
- Why the selected approach is preferable.
- What trade-offs it introduces.

IMPORTANT ENGINEERING CONSTRAINTS:

- Do not over-engineer the first release.
- Do not introduce multiple agents unless their responsibilities genuinely justify them.
- Do not use RAG where normal structured database queries are better.
- Do not use an LLM for deterministic decisions that can be handled reliably through normal application logic.
- Do not allow an agent to bypass permission checks.
- Do not treat successful execution as proof of correct data.
- Do not make unsupported performance claims.
- Do not implement destructive production actions.
- Keep the first release demonstrable without external production integrations.
- Prioritize reliability, observability, evaluation and maintainability.

The architecture must support the complete user experience described in this document.

If the engineering plan identifies an actual product requirement gap, explain the issue and propose a resolution without silently changing the product scope.

The output should be a comprehensive engineering implementation plan, not code.

Only after that engineering plan is reviewed and finalized should implementation begin.

FINAL OBJECTIVE:

Build PipelineMedic as a serious, complete, measurable AI engineering project that demonstrates practical agentic AI engineering, reliable backend engineering, intelligent tool orchestration, retrieval, memory, evaluation, safe execution and production-oriented thinking.

Do not build a generic RAG chatbot with a pipeline dashboard.

Build a system that can genuinely investigate problems, make evidence-backed decisions, perform controlled recovery and verify its results.