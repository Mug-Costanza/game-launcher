# Rules for Claude in this project

## Sync with GitHub before working

Before reading code to change it, or changing anything:

1. `git fetch --tags --prune origin`, then `git status -sb`.
2. If `main` is behind, `git pull --ff-only origin main`.
3. If there are changes here that aren't committed, or `main` has gone two ways, say so and sort that out first. Never throw away work or force-push to get in sync.

## Push every change to main

Every change you make is committed and pushed to `main` in the same turn, without asking again.

1. Run the tests that work on this system first: `python3 tests/test_platforms.py`. On a Mac, the ones that imitate Linux and Windows can't run. If a change broke something, fix it before pushing; if it can't be fixed, don't push, and say so.
2. Fetch again right before pushing. If `main` has moved, `git pull --rebase origin main`, test again, then push.
3. This repository is public. Commit as `Mug <77304096+Mug-Costanza@users.noreply.github.com>`, the address its commits already have, not a personal one, and leave out names, folders and keys from the computer you're on.
4. If `git push` finds no login, use the one that `gh` has: `git -c credential.helper= -c credential.helper='!gh auth git-credential' push origin main`.
5. Check that it arrived: after `git fetch`, `git rev-list --left-right --count origin/main...HEAD` says `0 0`.
