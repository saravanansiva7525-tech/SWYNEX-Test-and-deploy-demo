# Decisions, assumptions and limitations

## Decisions
| Decision | Reason |
|---|---|
| Deploy a static demo on GitHub Pages | The Python server has no real login, so hosting it publicly would let anyone who reaches it change data |
| Demo keeps changes in the browser tab | Each visitor gets a clean copy; nothing shared is modified |
| Same browser tests for server and demo | The demo re-implements the read and review API, so both must behave alike |
| Reject unsafe application_id values | Testing review found that an ID such as `A/B` could be created but never opened |

## Assumptions
- Status flow: pending -> open or closed; open -> closed; closed is final.
- Only a recruiter may change status.
- `submitted_date` values are placeholders and are kept unchanged.

## Limitations
- The demo has no server, storage or create endpoint; reload resets it.
- The role selector is a simulation, not authentication.
- Browser tests ran in Chromium only.
- The GitHub Actions workflow runs the API tests and the demo build check, not the browser tests.
