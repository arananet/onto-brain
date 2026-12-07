# Swimlane

Routing: 5 reviewers (reduced panel, 1 routed out)

**Cost**: No measured steps (10 executed steps)

| Station | Status | Duration ms | Artifacts | Cost |
|---|---|---|---|---|
| intake | executed | 7655.661 | runs/wo-gh-2/intake.output.md | null |
| spec-writer | executed | 110180.357 | runs/wo-gh-2/spec-writer.output.md | null |
| test-writer | executed | 70386.111 | runs/wo-gh-2/test-writer.output.md | null |
| builder | executed | 82936.14 | runs/wo-gh-2/builder.output.md | null |
| checks-gate | passed | 20020.245 | runs/wo-gh-2/checks-gate.pre-review.output.md | null |
| reviewer-spec | executed | 40450.375 | runs/wo-gh-2/reviewer-spec.output.md | null |
| reviewer-security | executed | 15115.928 | runs/wo-gh-2/reviewer-security.output.md | null |
| reviewer-tests | executed | 40388.155 | runs/wo-gh-2/reviewer-tests.output.md | null |
| reviewer-architecture | executed | 19276.801 | runs/wo-gh-2/reviewer-architecture.output.md | null |
| reviewer-design | executed | 10681.459 | runs/wo-gh-2/reviewer-design.output.md | null |
| reviewer-ux | routed_out | 0.803 | runs/wo-gh-2/reviewer-ux.packet.md | null |
| approver | completed | 0.035 | runs/wo-gh-2/report.json | null |
| approver | loopback | 0.0 | - | null |
| triage-human | completed | 0.007 | - | null |
| deployer | packet_ready | 0.545 | runs/wo-gh-2/deployer.packet.md | null |
| observer | executed | 17504.95 | runs/wo-gh-2/observer.output.md | null |

## Decision

- Approver: Reviewer reviewer-architecture requested changes. (Expected 5 reviews after routing.)
- Human gate: Verdict is changes_requested, not approved, so a human is required.
