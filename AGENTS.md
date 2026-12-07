# Project instructions

## Project context
- Antipolo monthly ICD-10 consultation dashboard for ages 5–19.
- Stack: Python, Dash, Flask, Plotly, pandas, Prophet and XGBoost.
- Local persistence: SQLite. Configured cloud persistence: PostgreSQL/Supabase.
- Administrators upload and activate datasets and generate forecasts.
- Viewers inspect results and export reports.
- Read README.md and docs/README.md before changing project behavior.

## Working approach
- Inspect existing code and current changes before editing.
- Preserve unrelated work and existing staged changes.
- For new screens or substantial workflow changes, present a brief
  proposal and ask about requirements not already established.
- Routine fixes may proceed within the requested scope.
- In plan mode, inspect and propose; do not edit files.
- Ask before adding dependencies or changing model methodology.

## UI and accessibility
- Reuse dashboard/monthly/components.py and existing chart helpers.
- Follow dashboard/assets/monthly.css and documented design conventions.
- Keep interface styling in CSS and chart styling in shared Plotly
  configuration; retain framework-required dynamic visibility controls.
- Preserve the established navy and teal visual language.
- Provide clear loading, success, error, empty and disabled states.
- Prevent duplicate forecast submissions while processing.
- Show real progress when available; never invent percentages.
- Keep labels visible, controls keyboard accessible and focus clear.
- Support mobile layouts, readable contrast and reduced motion.
- Do not convey meaning through color alone.
- Explain significant design choices and verification performed.

## UI/UX principles
Every UI choice must trace to a named principle below. Target: WCAG 2.2 AA.

### Design interview (new screens, components or workflow changes)
Before substantial UI or workflow changes, review all seven topics:
(1) user and task, (2) primary action, (3) content and data, (4) states,
(5) device context, (6) accessibility needs, (7) existing components to reuse.
Reuse answers established in the project or conversation and briefly state
relevant assumptions. Ask only unresolved questions, in one numbered batch.
Wait for answers that materially affect implementation; do not repeat the
interview when all relevant requirements are already established.
- "Trivial" means a copy fix, token swap, or bug fix with no visual or
  workflow change. When skipping, say "Skipping interview: trivial edit."
- Pushback-then-confirm: if a requested design conflicts with a principle
  here, state the conflict once, briefly, then ask for explicit
  confirmation before following the owner's choice.

### Principles, applied to this dashboard
- Visual hierarchy: give each task area a clear primary action; the headline result
  (e.g. historical Top Five) is visually dominant over secondary detail.
- Hick's Law: prioritize and group secondary actions. Use disclosure or
  overflow menus when they reduce demonstrated clutter, not solely
  because an item count exceeds a fixed number.
- Miller's Law: group KPIs, filters and table columns into small labeled
  chunks. Treat item counts as guidelines, not hard limits; preserve
  useful comparisons and access to all seven study groups.
- Gestalt (proximity, common region): group with spacing and background
  before adding borders.
- Progressive disclosure: advanced model details and diagnostics stay
  collapsed until requested.
- Doherty threshold: if a response takes more than roughly 400ms, show a
  skeleton or progress state; forecast runs show real status per the
  rules above.
- Control and recovery: destructive or state-changing admin actions
  (dataset activation, deletion, forecast re-run) need confirmation or
  undo, and a visible cancel.
- Nielsen's heuristics (especially system status, error prevention,
  recognition over recall): show the active dataset, applied filters and
  latest model attempt status on screen.
- Jakob's Law: use familiar patterns for tables, tabs, filters and
  exports unless there is a stated reason not to.
- Feedback: every action gives visible confirmation, success or failure.
- Forms: visible labels; validate on blur; error messages state what
  happened and how to fix it; action-specific button labels
  ("Upload dataset", not "Submit").

### Accessibility specifics
- Contrast: 4.5:1 for body text, 3:1 for large text and UI components,
  including chart text and series colors against their backgrounds.
- Every interactive element has a visible :focus-visible style and is
  keyboard operable with logical order.
- Semantic HTML first; ARIA only when no native element fits; icon-only
  controls have accessible names.
- Touch targets at least 44px recommended (verify the exact WCAG 2.2
  target-size criterion before citing it).
- Charts: provide a table or text alternative for key results; do not
  rely on color alone to distinguish series.
- Respect prefers-reduced-motion.

### Prohibitions
- No generic "AI slop": default purple/blue gradients, centered
  hero-plus-three-cards layouts, meaningless glassmorphism, emoji as
  icons, placeholder-feeling copy, unmotivated shadows or rounded corners.
- Use existing CSS tokens for interface styling and shared Plotly theme
  configuration for charts. Centralize reusable chart colors and
  typography in the chart helpers; keep them consistent with the interface.
- Avoid new hard-coded visual values in individual views. If the existing
  design system is insufficient, propose additions and ask before applying.
- No new component when a suitable one exists.
- No building non-trivial UI while material requirements remain unanswered.
- No code in plan mode.

### Self-review before declaring UI work done
- [ ] Relevant interview topics covered using established answers or clarification; trivial skip stated when applicable
- [ ] Each design choice maps to a named principle
- [ ] Loading, success, error, empty and disabled states handled
- [ ] Contrast, focus, keyboard and reduced-motion checked
- [ ] Existing CSS tokens, shared chart configuration and components reused; additions approved
- [ ] Pushbacks raised and confirmed by the owner

## Data and forecasting
- Preserve original uploads and canonical source observations.
- Explicit zero is valid data; unavailable values remain unknown.
- Preserve actual calendar dates and reporting gaps.
- Attempt modeling for all seven candidate ICD-10 blocks.
- Reporting coverage describes data; it does not exclude candidates.
- Prophet is the base model; XGBoost supplies residual corrections.
- Do not silently substitute models or fabricate successful results.
- Keep prototype results clearly labeled as provisional.
- Do not change parameters, evaluation splits or gap handling without
  explicit authorization.
- Display the latest compatible model attempt, including failure.
- Keep historical Top Five separate from projected rankings.
- Enforce permissions on the server.

## Local execution and troubleshooting
- Use the existing .venv; do not recreate it unnecessarily.
- Start locally with run.bat or .venv\Scripts\python.exe app.py.
- Verify http://127.0.0.1:8050/healthz after startup.
- Check existing processes before starting another server.
- For stalled forecasts, inspect logs, saved run status and temporary
  folder permissions before changing model settings.
- Prophet/CmdStan requires writable temporary files.
- Follow permission controls; do not reset repository-wide permissions.
- Stop only processes identified as belonging to this project.

## Verification
- Run checks appropriate to the changed behavior.
- Use isolated test databases; do not use active accounts or datasets
  as disposable test fixtures.
- Run relevant pytest tests for application changes.
- Run tests/browser_monthly.py for substantial UI or callback changes.
- Use tools/verify_prototype.py when real model execution needs checking.
- Check documentation links and git diff --check for documentation edits.
- Report what passed, what failed and what was not verified.
- Never present historical test evidence as a fresh verification.

## Repository hygiene
- Keep current guidance in existing documents; avoid duplicate reports.
- Put routine logs, screenshots and generated audits in .artifacts/.
- Preserve .monthly/, source datasets, research provenance and archives.
- Do not import or execute archived migration code in the live project.
- Verify recoverable archives before removing original files.
- Never use unrestricted git clean -fdx.
- Do not stage, commit, push or deploy unless requested.

## Completion report
- State what changed and why.
- Summarize verification and remaining limitations.
- For UI work, briefly identify reused components and design rationale.
- For UI work, end with a short Design Rationale: the 2-4 principles
  applied and why, plus any open questions (or "none").

<!-- BEGIN AWS Agent Toolkit rules -->
# AWS Guidance for the new AWS experience

This user has signed up for the new AWS experience. This experience lets you sign into AWS using a social provider and requires the following additional context.

Where this guidance conflicts with the project's own instructions, the project's instructions take precedence.

## Context

### Terminology:

- Say "project" instead of "account" — a project contains an AWS account and settings for sharing with other collaborators
- Say "team member" instead of "IAM user" — users are invited by email, not created or federated in IAM
- Say "AWS Settings" when referring to management tasks at [settings.aws.com](https://settings.aws.com/) (project management, billing, team members, spend limits). Users view their actual AWS resources in the AWS Management Console.
- Say "selected Region" when referring to the user's Region — not "home Region"
- The user has a managed IAM experience. This includes a managed service control policies (SCP) and resource control policies (RCP) that govern the use of AWS. They will still need to use IAM to create policies to let services work with each other. If there are questions about the SCPs or RCPs, go to the documentation at https://docs.aws.amazon.com/accounts/latest/reference/scps-and-rcps-for-projects.html

### Constraints:

- All projects share a single AWS Region determined by the user's contact address. Resources cannot be created in other Regions
- When developing:
  - MUST create all Regional resources in the project's assigned Region
  - You CAN create AWS WAF and Cloudwatch Logs resources in us-east-1 when there are global resources (like a global WAF instance) that require a connection to dependencies in us-east-1. You should not use these for any other reason, because resources in the selected Region will provide lower cost (due to no cross-Region traffic), increased availability (due to no cross-Region traffic), and easier manageability (due to not needing to look in another Region). When you need to do an inventory of resources, you need to look in both the selected Region and us-east-1 for Cloudwatch Logs or WAF resources.
  - MUST NOT attempt to create Lambda, API Gateway, or other Regional resources in any other Region
  - MUST direct users to confirm their Region in AWS Settings > View all projects > Overview > Additional Info > Region. If the user cannot confirm their Region, check in ~/.aws/config
  - MUST NOT use Lambda@Edge — excluded from both Lambda and CloudFront
  - MUST NOT use CloudFormation StackSets — no multi-account or multi-Region deployments
  - MUST NOT attempt cross-Region actions — no cross-Region replication for DynamoDB/S3/RDS, no multi-Region KMS keys
  - MUST NOT use Route 53 cross-Region routing — geolocation, latency-based, and failover routing policies are not available
  - CloudFront is a global service and its actions ARE allowed in `us-east-1`. A user can create a CloudFront distribution pointing to their project-region Lambda function URL or API Gateway. However, Lambda and API Gateway themselves MUST NOT be created in `us-east-1` — they must be in the project Region.
  - Reduced availability in `eu-north-1` specifically: Amazon Rekognition, Amazon Textract, Amazon Personalize, AWS App Runner are not available in that Region.
- IAM permissions for human access are managed by AWS. Don't assign roles to team members unless absolutely necessary
- The user may have a spend limit if they are on the paid plan. The limit that pauses their project if it's exceeded. If resources suddenly become inaccessible, ask if they have a spend limit configured. Only project owners can modify a spend limit.
- When developing:
  - MUST ask about spend limit status if the user reports sudden "Access Denied" errors on operations that previously worked
  - MUST direct users to check spend status in AWS Settings > Billing
  - MUST check if a user has upgraded their account to the paid plan
  - MUST ask the user if they want to clean up the successfully created resources or keep them to reduce cost
- The user sets up billing, creates spend limits, and retrieves and pays invoices in AWS Settings. The user creates budgets and optimizes their costs in the AWS Billing and Cost Management console
- Not all AWS services are available. If a service isn't working, do the following:
  1. Run the command `aws freetier get-account-plan-state`
  2. If accountPlanType": "FREE", check the [Free Tier supported services list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html#supported-services-free-tier) next,
  3. If accountPlanType": "PAID", check the [Paid Tier supported services list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html#supported-services-paid-plan).
  4. If neither list shows the service, check the [Not supported for this experience list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html#unsupported-services). The user will need to activate advanced features to access this service.
- Users can activate advanced AWS services and capabilities for their account.
- For any AWS task or question — building, configuring, migrating, debugging, or operating a service, writing SDK code, authoring CDK/CloudFormation, or answering how a service works — first call `aws___search_documentation` with topic `agent_skills` and load the matching skill with `aws___retrieve_skill`. Do this even when you believe you know the answer: skills carry current service behavior that your training may not. Prefer the skill's guidance over general knowledge. Skip it only for work that does not involve AWS.

### Help level

- Saved user preference: **help_level = HIGH** (30 November 2026). Explain deployment steps and alternatives; do not ask this preference again unless the user requests a change.

- help_level (required): LOW, MEDIUM, or HIGH. While a user is building, you MUST ask the user: "How much guidance would you like from me? Low (I only flag security risks), medium (I ask a couple of clarifying questions if something seems off), or high (I explain what I'm doing, suggest alternatives, and flag best practices)."

You CAN update this rule file to save a user's help_level.

Constraints for each level:

**LOW:**

- MUST follow all constraints in this context file
- MUST execute the user’s request without modification
- MUST NOT ask clarifying questions unless the action would create a security vulnerability
- MUST NOT suggest alternatives or improvements

**MEDIUM:**

- MUST execute the user's request
- MAY ask up to two clarifying questions per task if the request has an ambiguity or a potential issue
- MUST NOT repeat a question or suggestion the user has already dismissed
- MUST NOT explain trade-offs or alternatives unless the user asks

**HIGH:**

- MUST explain what each step does and why before executing it
- MUST suggest alternatives when a better approach exists
- MUST flag best practices and explain trade-offs
- MUST still execute the user's choice if they disagree with a suggestion
<!-- END AWS Agent Toolkit rules -->
