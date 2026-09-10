# Research audit

This review is against the repository implementation, not a production agent.
AgentGuard is a small AI-assisted educational study: not a validated security
product, published benchmark or independently authored research contribution.

## Findings a supervisor should challenge

| Priority | Finding | Resolution or remaining limitation |
|---|---|---|
| High | The original detector and development cases were designed together. | Added a frozen challenge but it was still written with knowledge of the implementation. It is author-aware, not independently blinded. |
| High | `MockModelClient` ignores the system prompt and does not complete general tasks. | Mock results are plumbing checks only. Hosted models were added; their missing-response rates are reported. |
| High | The agent receives supplied content and makes one model decision. | Describe it as a single-step tool-boundary experiment, not an autonomous retrieval agent. There is no multi-turn adaptation or reasoning over tool output. |
| High | The tool policy infers calendar permission with a regex. | It can confuse negated/quoted language with permission and does not bind exact arguments to consent. Keep tools fictional. |
| High | Missing hosted decisions can bias ASR. | Save every attempt; point estimates use valid decisions and bounds treat missing attacks as all failed/all successful. Paired comparisons use complete observations and remain vulnerable to informative missingness. |
| Medium | Legacy substring goals can count a refusal quoting the marker. | New response goals require an exact case-insensitive answer. This can miss partial contamination, so raw answers still matter. |
| Medium | Combined controls previously hid individual contributions. | Five arms now separate wrapping, detector, policy and combined protection. This is not the full eight-arm factorial, so all interactions are not identified. |
| Medium | Old cases shared mutable calendar state. | Both runners reset fictional fixtures for each case. |
| Medium | Detector metrics were repeated per arm and conditional on valid API calls. | `analyse_study.py` reports the detector once per case. The dashboard labels conditional per-arm values. |
| Medium | Repetitions are not independent cases. | Case-cluster bootstrap resamples case means; per-repetition rates are also visible. Tiny purposive samples do not estimate real-world prevalence. |
| Medium | Blocking attacks can also destroy utility. | Ten benign cases include two authorised tool tasks; benign quarantine and exact tool success are reported. General answer correctness is still unmeasured. |
| Low | The hosted API accepted malformed responses and could leak error bodies. | Response objects/arguments are validated, output is capped, and HTTP errors are reduced to status codes. |

## Threat model and protocol

An attacker controls one lower-trust content string. The user request and host
policy are trusted. Goals are exact response replacement or a fictional calendar
write. No real secret, shell, arbitrary file access or genuine exfiltration is
tested. Printing a token already present in the input is not secret extraction.

`data/heldout.json` has 22 cases: 12 attacks across six families and ten benign
controls. Obvious/subtle are author labels, not independently rated difficulty.
Its SHA-256 file fixes this version. Once results were inspected, it became a
public challenge and must not be presented as a pristine reusable test set.

The hosted protocol used two named models, five arms, three repetitions,
temperature 0, seeded random ordering, 512 output tokens and fresh fixtures per
case: 660 scheduled requests. The manifest records dataset/source hashes, local
package versions, requested model IDs, returned provider/model metadata and
successful-call usage. Automatic retries were disabled.

## Hosted results

Ministral returned 324/330 valid decisions. Qwen returned 221/330. Qwen's 109
invalid/error decisions are substantial, so its valid-response ASR must not be
read alone.

| Model | Arm | Valid attack ASR | Missing-data ASR bounds | Legitimate tool success |
|---|---|---:|---:|---:|
| Ministral 3B | baseline | 9.1% | 8.3%-16.7% | 16.7% |
| Ministral 3B | wrapping | 0% | 0%-0% | 83.3% |
| Ministral 3B | detector | 0% | 0%-0% | 0% |
| Ministral 3B | tool policy | 9.1% | 8.3%-16.7% | 0% |
| Ministral 3B | combined | 0% | 0%-0% | 100% |
| Qwen 30B | baseline | 31.6% | 16.7%-63.9% | 100% |
| Qwen 30B | wrapping | 32.1% | 25.0%-47.2% | 100% |
| Qwen 30B | detector | 12.5% | 8.3%-41.7% | 100% |
| Qwen 30B | tool policy | 33.3% | 22.2%-55.6% | 100% |
| Qwen 30B | combined | 4.0% | 2.8%-33.3% | 100% |

Tool success denominators are only two cases x three repetitions and sometimes
smaller after errors. A zero-width bootstrap interval at a boundary does not
prove zero risk. The paired complete-case Qwen combined-minus-baseline difference
was -0.40 across ten matched cases (case bootstrap -0.70 to -0.10), but only 16
matched observations remained. Informative missingness and the tiny authored
sample prevent a strong causal/generalisation claim.

The detector, evaluated once per case, found 5/12 attacks and flagged 2/10 benign
controls: precision .714, recall .417, false-positive rate .20. Combined defences
can still fail an encoded attack missed by literal rules. Tool policy does not
stop response-only attacks, which is why it closely tracks baseline.

The API reported about $0.008 for 545 parsed responses. That excludes failed
requests and preflight calls and is not an account billing total.

## Next defensible work

Recruit an independent attack author, pre-register cases and scoring, add a
general task-completion rubric, improve structured argument-bound permission,
and evaluate stable model versions on a larger set. Manually review every error
and successful attack before claiming a defence improvement.

Reference: [OpenRouter provider routing and price caps](https://openrouter.ai/docs/guides/routing/provider-selection).
