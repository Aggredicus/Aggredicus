# Runtime and dependency maintenance policy

Scope: owner-wide engineering guidance for Aggredicus repositories. Local repository rules, explicit compatibility constraints, licensing, permissions, security policy, and owner approval remain authoritative. This policy grants no new write or merge permissions.

## Default: stay current, but verify

- For new browser-only tools and JavaScript CI checks, resolve the latest stable Node.js on each run. With the verified setup-node release supporting stable aliases, use node-version: 'current', check-latest: true, and allow-alpha: false. Log the resolved version; reject prereleases. Do not hard-code a major solely to suppress a deprecation warning.
- For production server runtimes, default to the latest supported LTS (lts/*); test the current stable release in a separate CI lane where practical. If a project intentionally pins a runtime for reproducibility, compatibility, scientific validation, or offline delivery, document the reason and an update plan. Never upgrade a deployed runtime blindly.
- Treat Actions' internal runtimes as a separate layer: setup-node does not change runs.using in another action. Inspect action.yml/action.yaml and composite dependencies, runner requirements, upstream release notes and actual logs.
- Prefer the latest stable compatible official or vetted action release. Pin executable actions to the full verified release commit SHA with a version comment, not main, master, or an unreviewed moving tag. Verify the release belongs to the upstream repository. Use Dependabot weekly for github-actions in each eligible repo, and add package ecosystems actually present. Group or review updates as appropriate; never automatically accept an incompatible or privileged update.
- Maintain supported versions of Python, system toolchains and libraries using the same risk-aware principles; preserve lockfiles and reproducible builds where applicable. Avoid nightly/alpha/beta/RC releases unless an explicitly authorized experimental lane requires them.

## Before proposing a change

1. Inspect current versions, upstream stable releases, transitive dependencies, runner compatibility and deprecation notices.
2. Update on an authorized review branch with minimum permissions. Do not change secrets, billing, branch protection or deployment permissions. Never run untrusted fork code with privileged tokens.
3. Run relevant software, security and deployment checks; record resolved runtime versions, action SHAs and actual results. Do not suppress warnings or weaken tests/gates to pass CI.
4. Review changes and maintain a rollback path. Merge only with applicable owner approval and repository-local rules. A failed required check is a blocker, not an invitation to bypass it.
5. If an update cannot be verified, explain the blocker and preserve the supported working version until reviewed.

## Example for static browser projects

Use a reviewed SHA for actions/setup-node (replace placeholder with the verified released commit; it is not executable as shown):

```yaml
- uses: actions/setup-node@<verified-release-commit-sha> # reviewed stable version
  with:
    node-version: 'current'
    check-latest: true
    allow-alpha: false
    package-manager-cache: false
- run: |
    node --version
    node -e "if (process.version.includes('-')) process.exit(1)"
    node --check assets/atlas.js
```

Adapt this example to the actual project. In a repo containing a package manifest and lockfile, configure appropriate reproducible dependency installation and tests instead of assuming a single syntax check is sufficient.

## Automatic maintenance

Add .github/dependabot.yml to each eligible repository, preserving existing ecosystem entries:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

A profile policy is discoverable guidance, not inherited configuration. Dependabot operates on the repository containing the file. Agents should adopt this policy in the projects they are authorized to maintain, not make blanket edits across repositories without approval.

References: [setup-node](https://github.com/actions/setup-node), [Node.js releases](https://nodejs.org/en/about/previous-releases), [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use), [Dependabot for Actions](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions).
