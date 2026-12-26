# Governance

Phyx is a small, pre-1.0 language project. Governance is deliberately lightweight
and will grow with the community.

## Roles

- **Maintainers** review and merge changes, cut releases, and speak for the
  project in public. The current maintainer and project lead is MEGTech.
- **Contributors** send changes through pull requests. See
  [CONTRIBUTING.md](CONTRIBUTING.md).

Maintainers are added by an existing maintainer when a contributor has shown
sustained, good-faith work and judgement. Removal follows the same process.

## Decisions

- Day-to-day changes are decided in pull requests with lazy consensus: if no
  maintainer objects within a reasonable time, the change may merge.
- Language changes (syntax, semantics, the standard library's public surface,
  or the host interface) should start as an issue or a document in
  `lang/docs/rfcs/`. The RFC describes the problem, alternatives, compatibility,
  and tests. An RFC is accepted when the maintainers agree; while there is a
  single maintainer, that maintainer decides.
- Security reports are handled privately as described in
  [SECURITY.md](SECURITY.md), and are disclosed after a fix is available.
- Releases follow [Semantic Versioning](https://semver.org/). Before 1.0,
  minor releases may break the language; every break is listed in
  `CHANGELOG.md`.

## Changing this document

Changes to governance are made through a pull request and require the agreement
of all current maintainers.
