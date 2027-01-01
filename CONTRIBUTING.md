# Releasing a change

Keep each feature with its tests in a separate commit. Before merging a pull
request into main, update `custom_components/stark_varg/manifest.json` in a
release commit. Select one [SemVer](https://semver.org/) increment from main:

- Patch for a compatible fix, such as 0.2.0 → 0.2.1.
- Minor for a compatible feature, such as 0.2.1 → 0.3.0.
- Major for a breaking change, such as 0.3.0 → 1.0.0.

Every main update is a release, including documentation-only merges. Use a
patch increment for those. Recheck the version after another PR merges.
Only stable versions are supported.

GitHub Actions checks the version, lint, formatting and tests on PRs and
main. A passing main push creates a lightweight tag such as `v0.2.0` on the
tested commit. The workflow needs permission to create tags. It never pushes
commits to main or moves existing tags. Re-running the same push is safe.
For enforcement before merging, require the **check** job and an up-to-date
branch in your main branch rules.
