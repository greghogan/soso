<!-- workbench:context:start -->
## soso

Applies to: Entire repository.

Decision map: [soso](workbench/decision-map.md).

### Charter

A comprehensive collection of study and test material for high school and middle
school students participating in the Science Olympiad.

The documents are crafted to be both engaging and informative, include study
guides, build guides, and exam references, and collect the knowledge otherwise
available to large, established teams with years of teacher experience and
accumulated design knowledge and materials.

All materials are licensed for unencumbered redistribution.

This material will be continually researched and improved throughout the
tournament season and year after year.

## Project-owned workbench decisions

Applies to: Entire repository.

Decision map: [workbench](workbench/collections/workbench/decision-map.md).

### Agent instructions

- [workbench:ADR-0](workbench/collections/workbench/decisions/ADR-00.md): Record actionable feedback for the responsible
  project. When asked to review feedback, assess the reported need and any proposed solution and record the disposition.

- [workbench:ADR-1](workbench/collections/workbench/decisions/ADR-01.md): Humans write charters and approve ADR
  additions, changes, and removals.

- [workbench:ADR-5](workbench/collections/workbench/decisions/ADR-05.md): Read the applicable decision maps linked in
  AGENTS.md, then open the ADRs relevant to your task.

- [workbench:ADR-7](workbench/collections/workbench/decisions/ADR-07.md): Use the default task-record outline. Obtain
  human approval of a concrete plan before implementing a major feature or materially expanding its approved scope. Use
  the local task queue to record when tracked work starts, pauses, and is verified. Record significant implementation
  decisions and their reasons. Update the owning task records in every retained commit delivering task work.

- [workbench:ADR-8](workbench/collections/workbench/decisions/ADR-08.md): Obtain human approval of the experiment
  protocol before running it. Obtain human review of completed experiments, environment records, and their supporting
  files before commit. Evaluate plausible improvements before recommending rejection.

- [workbench:ADR-A](workbench/collections/workbench/decisions/ADR-0A.md): Use the project's declared tool and dependency
  pins; enable broad applicable strict checks and do not weaken them to make changes pass.

- [workbench:ADR-B](workbench/collections/workbench/decisions/ADR-0B.md): Obtain human approval before increasing
  advisory timing thresholds, lowering coverage floors, expanding exclusions, or reducing required test or coverage
  scope.

- [workbench:ADR-C](workbench/collections/workbench/decisions/ADR-0C.md): Review the pending changeset before commit and
  the accumulated work before task completion, including affected user workflows; fix findings and repeat until no
  further in-scope changes are needed and record applicable review evidence. Keep implementation unpublished until human
  acceptance and publication authorization.

- [workbench:ADR-D](workbench/collections/workbench/decisions/ADR-0D.md): Only humans change `compatibility.required`
  and `compatibility.data`; when compatibility is disabled, update project-owned callers without shims. Follow the
  selected data policy or explicit user instructions.

- [workbench:ADR-F](workbench/collections/workbench/decisions/ADR-0F.md): Keep affected documentation and diagrams
  current with changes, using visuals where they clarify.

- [workbench:ADR-K](workbench/collections/workbench/decisions/ADR-0K.md): Verify acquired dependencies and executables
  before execution or activation; preserve required authentication and keep credentials out of tracked files and logs.

- [workbench:ADR-L](workbench/collections/workbench/decisions/ADR-0L.md): Obtain human approval before activating local
  policy changes; acknowledge project/local compatibility only after review, referring conflicts to the human.

- [workbench:ADR-P](workbench/collections/workbench/decisions/ADR-0P.md): Prefer configured Workbench runners for builds
  and checks. Direct tool commands are appropriate within an already prepared environment. Change Nix or Guix package
  versions or environment pins only at a human's explicit request.

- [workbench:ADR-U](workbench/collections/workbench/decisions/ADR-0U.md): Before reporting a change complete, run
  Workbench validation and the applicable configured checks.

- [workbench:ADR-V](workbench/collections/workbench/decisions/ADR-0V.md): Preserve user data and active work; obtain
  explicit human authorization before destructive resets.

## Local collections

Before acting, run `workbench collection context` from the project root to load local instructions, then `workbench
collection compatibility check`. Without Workbench, read the agent's configured local collection entry points and
`workbench/.local-collections/AGENTS.md` when present.
<!-- workbench:context:end -->
