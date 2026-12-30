# Instructions for a coding agent: update a project to Blood 0.0.28

Read the [guide](https://github.com/conorbronsdon/awesome-blood/blob/main/update-kit/README.md) first. It lists common errors with a fix for each.

1. **Look first.** Read the project's contributing and agent files. Find its current Blood version in `package.blood`, CI and the README. Stop if there are uncommitted changes that aren't yours.
2. **Record the starting point.** On the current version, run `blood check` and `blood test`, and note what already fails.
3. **Update.** Install 0.0.28 and set `BLOOD_TOOLCHAIN=local`. Add `source` to each root `Grant`, then run `blood pkg update` and preview `blood rewrite --to 0.0.28 --from CURRENT`. Read the preview and its notes, then add `--apply --allow-dirty`. Run `blood pkg update` again.
4. **Fix the rest.** Run `blood check --all-errors`, fix what it reports and repeat, because fixing missing names can reveal more errors. Make the smallest change that works. Don't delete or weaken tests, and don't change public functions without asking. Choosing a TLS provider is a security decision: keep what the project used before and tell the person which one it is. Explain any permission you add.
5. **Decide about the version.** Test your source changes on the old version as well. If they work on both, the project can keep its version. If not, change the version in `package.blood`, `package.lock`, CI and docs together. `blood rewrite` may already have changed the `toolchain` line.
6. **Check the result.** Run `blood check`, `blood test`, `blood lint` and the build commands from CI. Compare failures with step 2.
7. **Report.** Say what changed and why, which versions and systems you tested, what already failed before you started and what you didn't run. Ask before you push or open a pull request.

If the project belongs to someone else, search its open issues and pull requests for the same fix first. Follow its rules on AI-assisted contributions, and say that you used an agent.
