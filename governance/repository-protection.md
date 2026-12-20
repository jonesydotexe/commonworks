# Repository protection — DEV decision proposal

GitHub branch rulesets are the intended server-side enforcement layer.
Project authority remains in the adopted rulebook. This file does not
authorise adoption, settings changes, subscription purchases or public disclosure.

18 December 2026 audit: MAIN and DEV reported unprotected in both repositories.
AnthroSoftware is public, eligible for rulesets; CommonWorks is private and its
ruleset endpoint returned HTTP 403 requiring GitHub Pro or public visibility.
Public disclosure is not an acceptable workaround. The GitHub connection has
broad action permissions; no independently verified owner-only credential
separation has been established.

AnthroSoftware's proposed import templates and activation checklist:
https://github.com/jonesydotexe/anthrosoftware/tree/dev/context/protection

The files are deliberately disabled, not live rulesets. Use the same policy for
CommonWorks on an eligible plan; review names and account identity before import.
Never give the agent the owner bypass. If an owner-specific bypass is unsupported,
pause before activation. Do not require independent review from a sole maintainer.
Retain a separate owner recovery route. Do not change the connection permission
mode without the owner's explicit choice (a global permission mode is not a
branch-specific credential boundary).

Automated registry validation checks do not activate protection. The
`registry-integrity` CI job must first be observed passing on the relevant
commit, and later be required through server-side settings if available.
A separate credential/service identity, restricted to authorised writes, should
be verified before promoting MAIN. No merges, force-push tests or branch
deletion tests against actual shared refs.
