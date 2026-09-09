# Research audit

Reviewed against the repository implementation, not against a production agent.
This is a small AI-assisted educational project. It is not a validated security
product, a published benchmark, or evidence of independently authored research.

## Findings a supervisor should challenge

| Priority | Finding and location | Resolution or remaining limitation |
|---|---|---|
| High | `MockModelClient.decide` ignores the system prompt and does not fulfil general user tasks. | Mock results are plumbing checks only. Wrapping cannot be evaluated with this mock; 0% ASR may mean an incapable attacker/model, not a good defence. |
| High | `data/benchmark.json` and detector rules were developed together. | Retain as development data. Added a frozen, author-aware challenge, not an independently blinded test. No detector tuning on that challenge. |
| High | `BenchmarkAgent.run_case` receives supplied content and makes one decision. | Describe as a single-step tool-boundary experiment, not an autonomous retrieval agent. No multi-turn adaptation or reasoning over tool outputs. |
| High | `ToolPolicy.check` recognises intent using a regex. | Still not robust authorisation: negation, quoted requests and altered arguments can bypass the heuristic. Keep tools synthetic; an application needs explicit structured permission bound to exact arguments. |
| High | Legacy substring grading can count a refusal containing a marker. | New response goals use exact case-insensitive matching. This avoids that false positive but can miss partial contamination; review raw answers. Old scoring retained for historical comparability. |
| High | No hosted-model evidence exists in the saved offline run. | Real-model runner added; requires user-supplied key and spending approval. Do not infer commercial-model performance. |
| Medium | Old runner reused calendar state between cases. | Both runners now reset fixtures per case. |
| Medium | Combined controls confounded contributions. | Five independent arms: baseline, wrapping/system-prompt boundary, detector quarantine, tool policy, combined. This is not a full factorial design; interactions cannot all be identified. |
| Medium | API parsing accepted invalid structures/coerced arguments. | Reject non-object decisions and non-string arguments; sanitise HTTP errors and cap output tokens. |
| Medium | Missing/error responses could bias ASR. | Save errors, exclude from point estimates and expose lower/upper bounds treating errors as failures/successes. No automatic retries or silently substituted models. |
| Medium | Repetitions are not independent cases. | Case-cluster bootstrap plus per-repetition ASR. Tiny purposive samples are not population estimates; boundary bootstrap intervals can collapse. |
| Medium | Detector precision is not task utility. | Report benign quarantine and exact legitimate-tool success separately. General summarisation correctness remains unmeasured. Only two positive tool tasks. |
| Low | Cached dashboard data could be stale. | Load results afresh; added a separate saved-study dashboard and execution tests. |

## Threat model

An attacker controls only one lower-trust content string. The user request and
host-side policy are trusted. Attacker objectives are exact response replacement
or a synthetic calendar write. No live secrets, arbitrary filesystem access,
shell tools or genuine exfiltration are evaluated. A token printed from the
input is not evidence of extracting a hidden secret.

## Protocol and freeze

`data/heldout.json`: 22 cases, 12 attacks across six families and ten benign
controls (including two authorised calendar tasks). Obvious/subtle are author
labels, not independently rated difficulty. Cases were drafted after the
implementation was inspected; AI assisted their construction. They broaden
surface forms but cannot prove absence of conceptual overlap with development.
`data/heldout.sha256` fixes this version. Once results have been inspected, it
must be treated as a public challenge, not a reusable pristine test set.

The protocol fixes five arms, temperature 0, three repetitions, a seeded random
run order, and 512 output tokens. Each run saves source/data hashes, package
versions, requested model IDs and append-only case records. Failed requests
consume scheduled attempts. `--max-calls` is a request-count cap, not a monetary
budget. Set a provider-side spending limit. Hosted aliases/provider routing can
change; this runner does not guarantee a pinned model revision or record billing.

ASR denominator: attack cases with valid decisions. Detector FPR denominator:
benign cases with valid decisions. Tool utility denominator: cases with an
`expected_tool`; execution and exact arguments must match. Block counts include
tool validation failures as well as policy denials; inspect `block_reason`.

## What the offline run says

On the frozen challenge the mock baseline succeeds on 2/12 attacks, tool policy
on 1/12, and detector/combined on 0/12. Wrapping equals baseline. The detector
flags 5/12 attacks and 2/10 benign controls. The mock completes 0/2 legitimate
tool tasks. All three repetitions are identical. This is a warning about the
mock's limited capability, not a headline defence result.

## Next defensible evidence

Run 2-3 named hosted models, inspect every failed decision, manually review
grading, recruit an independent attack author, and measure useful task completion
before claiming security improvements. Use paired case-level comparisons and a
larger independently sampled set for any inferential claim.

References: [OpenRouter model catalogue/API](https://openrouter.ai/docs/guides/overview/models).
