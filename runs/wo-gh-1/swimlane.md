# Swimlane

Routing: 5 reviewers (reduced panel, 1 routed out)

**Cost**: No measured steps (2 executed steps)

| Station | Status | Duration ms | Artifacts | Cost |
|---|---|---|---|---|
| intake | executed | 6602.036 | runs/wo-gh-1/intake.output.md | null |
| spec-writer | executed | 63646.852 | runs/wo-gh-1/spec-writer.output.md | null |
| test-writer | failed | 376420.313 | runs/wo-gh-1/test-writer.packet.md | null |
| builder | failed | 259374.996 | runs/wo-gh-1/builder.packet.md | null |
| checks-gate | failed | 8.911 | runs/wo-gh-1/checks-gate.pre-review.output.md | null |
| loopback | loopback | 0.0 | - | null |
| reviewer-spec | skipped | 0.46 | runs/wo-gh-1/reviewer-spec.packet.md | null |
| reviewer-security | skipped | 0.354 | runs/wo-gh-1/reviewer-security.packet.md | null |
| reviewer-tests | skipped | 0.373 | runs/wo-gh-1/reviewer-tests.packet.md | null |
| reviewer-architecture | skipped | 0.36 | runs/wo-gh-1/reviewer-architecture.packet.md | null |
| reviewer-design | skipped | 5.304 | runs/wo-gh-1/reviewer-design.packet.md | null |
| reviewer-ux | skipped | 0.995 | runs/wo-gh-1/reviewer-ux.packet.md | null |
| approver | completed | 0.026 | runs/wo-gh-1/report.json | null |
| triage-human | completed | 0.008 | - | null |
| deployer | budget_exceeded | 0 | - | null |

## Decision

- Approver: No reviews were produced in this run, so the verdict is no_reviews; standing project reviews are never counted. (Counted 0 reviews, expected 5.)
- Human gate: No approver verdict was produced by this pipeline, and the work order carries the risk hint 'secrets', so a human is required.
