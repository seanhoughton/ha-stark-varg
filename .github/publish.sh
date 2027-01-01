#!/usr/bin/env bash
set -euo pipefail
manifest=custom_components/stark_varg/manifest.json
test "$(python .github/version.py "$BASE")" = "tag=$TAG"
python .github/notes.py "$BASE" "$RUNNER_TEMP/notes.md"

# One atomic push keeps main and the tag together. Never force either ref.
if git show-ref --verify --quiet "refs/tags/$TAG"; then
  echo "Reusing verified tag $TAG"
elif git diff --quiet -- "$manifest"; then
  git push origin "${GITHUB_SHA}:refs/tags/$TAG"
else
  git -c user.name='github-actions[bot]' \
      -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
      commit -m "chore(release): $TAG" -- "$manifest"
  git push --atomic origin HEAD:refs/heads/main "HEAD:refs/tags/$TAG"
fi

if ! gh release view "$TAG" >/dev/null 2>&1; then
  gh release create "$TAG" --verify-tag --title "$TAG" --notes-file "$RUNNER_TEMP/notes.md"
fi
test "$(gh release view "$TAG" --json tagName --jq .tagName)" = "$TAG"
