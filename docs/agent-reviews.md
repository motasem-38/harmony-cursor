# Independent agent review ledger

All successful reviewers used **GPT-6.1 Sol (`agentrouter/gpt-6.1-sol`)** in
separate sessions. GPT-6.1 Sol coordinated and authored the implementation.
Independent contexts are not independent model families; the user explicitly
authorized this fallback after unavailable DeepSeek routes/quota.

| Agent | Evidence file | Findings / latest scoped outcome |
|---|---|---|
| A — Reference forensics | reviews/A-reference.md | 18 states, sampled colors, proportions, hotspot ambiguity; reference analysis PASS, runtime NOT TESTED |
| B — Vector geometry | reviews/B-geometry.md | Corrected Background layout, pointer width, resize symmetry, Help gap; latest scoped geometry/exports PASS |
| C — Formats/hotspots | reviews/C-formats.md | Corrected transparent RGB, tip cells, alias-test assumption; native/parser reinspection PASS; final Mac extensions separately rechecked |
| D — Compatibility | reviews/D-compatibility.md | Corrected cape root keys/role mapping; primary-source method PASS, target OS runtime NOT TESTED |
| E — Visual quality | reviews/E-visual.md and reviews/E-final-help.md | 17 original states PASS, corrected Help PASS; low black keyline hook/dot join remains documented |
| F — Release/security | reviews/F-release.md | Registry-key clobber, INF overwrite, failed-copy cleanup, relocated paths and validation guards corrected; F1–F6 source closure PASS; archive inspection separate |

The integration helper edited only assigned palette/mapping/export files and
performed mocked checks. That work is **implementation**, not independent audit.

## Failed attempts — not counted as approvals

- AgentRouter DeepSeek V4 Flash was listed but had no available execution route.
- The other provider's exact DeepSeek V4.1 Flash Free route hit its usage limit.
- Initial C/F GPT sessions failed on cross-resource provider state; fresh
  sessions completed the actual audits.
- The original E reinspection exceeded a 50-image request/context limit; a
  fresh Help-only reviewer used three combined sheets and completed inspection.

Reports preserve earlier failed snapshots and append correction evidence.
Only the latest scoped section applies to current assets. No reviewer installed
the theme or certified inaccessible Windows/Mac hosts. Final checksum values
come from the release manifest, not historical snapshot hashes inside reviews.
