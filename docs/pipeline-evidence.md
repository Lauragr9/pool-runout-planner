# Pipeline evidence (§8b)

## A successful CD run on `main`

https://github.com/Lauragr9/pool-runout-planner/actions/runs/46148051311 (success)

## A failed run that was fixed

https://github.com/Lauragr9/pool-runout-planner/actions/runs/45975635467 (failure)

**Cause:** several pull requests (7 Dependabot version-bump PRs) were merged within minutes
of each other on 2026-11-27, triggering overlapping `cd.yml` runs that raced to call
`az containerapp update` against the same Container App. Azure allows only one provisioning
operation per app at a time, and the later call was rejected:

```
ERROR: (ContainerAppOperationInProgress) Cannot modify a container app
'lgonzalez-ieu2024-layouts' because there is an active provisioning operation in progress.
```

**Fix:** a concurrency group on the `deploy` job (`group: cd-deploy, cancel-in-progress: true`
in `cd.yml`), so only one deploy runs at a time and a superseded one is cancelled instead of
finishing pointlessly. Full reasoning in ADR-9's 2026-11-27 addendum.

**Confirmed fixed** by the next successful deploy:
https://github.com/Lauragr9/pool-runout-planner/actions/runs/45978412005 (success)
