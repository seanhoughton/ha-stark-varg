# Releases

Keep independent features in separate commits. GitHub Actions checks pull
requests and publishes a release after tests pass on a push to main.

When the integration manifest is unchanged, the highest-impact commit since
the previous main revision determines the next stable version.

| Commit message | Increment from 0.2.0 |
| --- | --- |
| `fix: handle timeouts` or other maintenance | 0.2.1 |
| `feat: add phone battery` | 0.3.0 |
| `feat!:` or a `BREAKING CHANGE:` footer | 1.0.0 |

Use a merge commit to preserve separate commit subjects in release notes.
For squash merges, use a conventional squash title. Only commits that reach
main contribute to the notes. Merge commits and version-only chores are omitted.

The workflow tests the prepared manifest and atomically pushes its version-only
commit and tag using the repository token. If rules prohibit Actions from
pushing to main, include a one-step version bump in the PR instead. An explicit
bump takes priority and the workflow tags the tested merge commit directly.
Both paths require permission to create tags and GitHub Releases. Rerun a
failed release job to finish publication without moving an existing tag.

The integration version lives in `custom_components/stark_varg/manifest.json`.
Version `0.2.0` corresponds to tag and GitHub Release `v0.2.0`. HACS uses
published releases. The `homeassistant` field in `hacs.json` is the minimum
supported Home Assistant version and stays independent of the release number.
