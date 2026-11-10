# Operator notes

## What this project is
OntoBrain v1, a greenfield ANVIL build: an ontology curated corporate memory as a relationship graph that agents contribute to and query. Spec: .openspec/specs/onto-brain/spec.md. Work order: work-orders/issue-1.json (wo-gh-1), filed from GitHub issue 1 of this repo.

## Run setup
- Factory ref: arananet/anvil-factory at 93ae03fc9b5876b01bfff3eae8cc6420812c3d4d (the 2026-11-10 version: curated skills, producer fixes, token telemetry). The scaffold was produced locally by that checkout's CLI (anvil new-project, blueprint python-service, greenfield), then anvil.json was set to pipeline sdlc-default because the spec is already written, so the greenfield blueprint station is not needed for this order (the auto-ontology-eval and foryou-lab precedent).
- Runtime: command runtime in anvil.yaml, python3 tools/dispatch_station.py, with tools/dispatch_station.py, tools/claude_station.py and tools/codex_station.py vendored from the factory ref above into this project's tools/, so station sessions execute from this project's root. The workflow checks the factory out at .anvil-factory, pinned to the same ref, as the runner spine only (PYTHONPATH=.anvil-factory, pipeline .anvil-factory/pipelines/sdlc-default.json).
- Secret: CF_AIG_TOKEN on this repo only, a dedicated Cloudflare AI Gateway Run token minted by the operator through the vault backed Cloudflare connector. The value is never printed, logged or committed. The same token serves the station calls through the gateway and the S5 extractor preflight in the product tests.
- Extractor model candidate: @cf/meta/llama-3.1-8b-instruct, a Cloudflare Workers AI free model, called through the arananet-ai-gateway workers-ai route. It is a candidate, not a verified pin: the S5 live check must prove it with a preflight call in the consumer form during the run, and report NOT RUN with the probe evidence if it does not answer for the account. No silent substitution.
- Firing step: the workflow .github/workflows/anvil-execute.yml lives only on branch anvil/run-onto-brain and triggers on push to that branch. Creating the branch ref is the firing step; do not push further commits to it while the run is in flight (the foryou-lab R2 lesson: an extra firing commit creates a duplicate run and stales the commit back base).
- The run stops at the human gate: nothing merges and nothing deploys. The deployer has no deploy config in anvil.yaml and stays a packet.
- Status at filing: scaffold and order filed; the run fires with this branch.
