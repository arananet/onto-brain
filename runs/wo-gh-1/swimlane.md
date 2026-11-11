# Swimlane

Routing: 5 reviewers (reduced panel, 1 routed out)

**Cost**: No measured steps (10 executed steps)

| Station | Status | Duration ms | Artifacts | Cost |
|---|---|---|---|---|
| intake | executed | 5297.715 | runs/wo-gh-1/intake.output.md | null |
| spec-writer | executed | 64246.665 | runs/wo-gh-1/spec-writer.output.md | null |
| test-writer | executed | 210114.465 | runs/wo-gh-1/test-writer.output.md | null |
| builder | executed | 182027.86 | runs/wo-gh-1/builder.output.md | null |
| checks-gate | passed | 19389.608 | runs/wo-gh-1/checks-gate.pre-review.output.md | null |
| reviewer-spec | executed | 34722.747 | runs/wo-gh-1/reviewer-spec.output.md | null |
| reviewer-security | executed | 16410.369 | runs/wo-gh-1/reviewer-security.output.md | null |
| reviewer-tests | executed | 37677.351 | runs/wo-gh-1/reviewer-tests.output.md | null |
| reviewer-architecture | executed | 12881.123 | runs/wo-gh-1/reviewer-architecture.output.md | null |
| reviewer-design | executed | 10977.044 | runs/wo-gh-1/reviewer-design.output.md | null |
| reviewer-ux | routed_out | 1.24 | runs/wo-gh-1/reviewer-ux.packet.md | null |
| approver | completed | 0.041 | runs/wo-gh-1/report.json | null |
| triage-human | completed | 0.014 | - | null |
| deployer | packet_ready | 0.577 | runs/wo-gh-1/deployer.packet.md | null |
| observer | executed | 12065.837 | runs/wo-gh-1/observer.output.md | null |

## Decision

- Approver: All counted reviews passed. (Expected 5 reviews after routing.)
- Human gate: Verdict approved, but the work order carries the risk hint 'secrets', so a human is required.
