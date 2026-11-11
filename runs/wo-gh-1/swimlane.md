# Swimlane

Routing: 5 reviewers (reduced panel, 1 routed out)

**Cost**: No measured steps (8 executed steps)

| Station | Status | Duration ms | Artifacts | Cost |
|---|---|---|---|---|
| intake | executed | 6431.067 | runs/wo-gh-1/intake.output.md | null |
| spec-writer | executed | 78951.695 | runs/wo-gh-1/spec-writer.output.md | null |
| test-writer | executed | 288651.969 | runs/wo-gh-1/test-writer.output.md | null |
| builder | executed | 117245.87 | runs/wo-gh-1/builder.output.md | null |
| checks-gate | passed | 16544.326 | runs/wo-gh-1/checks-gate.pre-review.output.md | null |
| reviewer-spec | executed | 28170.384 | runs/wo-gh-1/reviewer-spec.output.md | null |
| reviewer-security | executed | 16253.72 | runs/wo-gh-1/reviewer-security.output.md | null |
| reviewer-tests | executed | 32321.979 | runs/wo-gh-1/reviewer-tests.output.md | null |
| reviewer-architecture | executed | 15272.055 | runs/wo-gh-1/reviewer-architecture.output.md | null |
| reviewer-design | budget_exceeded | 0 | runs/wo-gh-1/reviewer-design.packet.md | null |

## Decision

- Approver: The pipeline has no approver step, so no reviews were aggregated into a verdict.
- Human gate: No approver verdict was produced by this pipeline, and the work order carries the risk hint 'secrets', so a human is required.
