I wrote `runs/wo-gh-1/observer.output.md`. It reports that nothing was observed.

The observer's only input is the deployer's release record, and none exists. The deployer stopped at `packet_ready`. The work order says this run deploys nothing and the deployer has no deploy config, so there was no release to watch. The report lists what is missing (a release record and a live deployment) and says to re-run the observer once a human releases the change.

I made no other changes, and the report contains no em or en dashes.