# Agent F — independent release/security audit

**Reviewer:** GPT-6.1 Sol (`agentrouter/gpt-6.1-sol`), independent fresh session.  
**Date:** 2026-11-21. **Overall status: FAIL — Windows registration is not safe to ship as inspected.**

**What this change does:** `scripts/build.py` creates platform cursor assets and Windows registration files without installing them. `scripts/package.py` assembles archives and checksums; the installation documents leave activation to the user.

## Scope and method

- Read `scripts/build.py`, `scripts/package.py`, their relevant callers/tests, `source/windows/install.inf`, the actual generated PowerShell script and decoded UTF-16 INF, installation documents, README, LICENSE and notices.
- Ran read-only Python text/metadata checks: encodings, generated/source INF equality, file presence, exact 17-slot scheme mapping, distributed document equality, and Linux symbolic-link targets. An isolated in-memory check tested the packaging assertion under Python optimization.
- Consulted Microsoft primary documentation for PowerShell 5.1 and INF semantics. Assumed one release author building from a trusted project tree, and a normal user who may already have other saved schemes or an older Harmony installation.
- No PNG/image contents were read, decoded or displayed. No build, full test suite, packager, installer, theme activation, configuration change or agent delegation was run. Only this report was written.
- **PASS** means a specific source/document or read-only check supports the stated fact, not native Windows certification. **FAIL** means a concrete source-level defect. **NOT TESTED** means the required artifact, permission evidence or runtime was unavailable.

## Must fix

### F1 — FAIL / High: PowerShell can delete every other saved cursor scheme

**Evidence:** `scripts/build.py:159` emits `New-Item -Path $registry -Force`; the actual `dist/windows/Harmony-Cursor-Windows/Register-Scheme.ps1:13` runs it on `HKCU:\Control Panel\Cursors\Schemes`. The collision check at generated-script line 6 checks only the Harmony value, not whether this shared key already contains other schemes.

Microsoft's [PowerShell 5.1 New-Item documentation, Example 9 note](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/new-item?view=powershell-5.1) explicitly says forcing creation of an existing registry key overwrites the key and all its properties/values with an empty key. File-system directory behavior is different and must not be used as the model here.

**Reproduction:** On a disposable Windows profile, let `Cursors\Schemes` contain an unrelated saved scheme, with no Harmony entry and no Harmony destination directory. The script passes both guards, copies assets, recreates the shared key with `-Force`, then adds Harmony. Other saved scheme values are lost. This reproduction was **not executed** in this audit; the defect is source- and Microsoft-documentation-confirmed.

**Smallest fix:** Create the registry key only when absent, without `-Force`, then add only the new Harmony property. Change the generator and regenerate the distributed script. Add a regression check that an unrelated sentinel scheme survives; `tests/test_windows.py:68-76` currently checks strings and misses this destructive command.

**If skipped:** User settings outside Harmony can be destroyed. `docs/installation-windows.md:66-71` cannot restore those deleted entries, so the safe rollback promise is false even though active cursor-role values are not directly written.

### F2 — FAIL / High: INF can overwrite existing cursor files

**Evidence:** `source/windows/install.inf:46-75` and the actual decoded `dist/windows/Harmony-Cursor-Windows/install.inf:46-75` list files without copy flags. Only the registry entry at line 78 has a no-clobber flag. `docs/installation-windows.md:24-30` advertises direct INF installation without a fresh-destination precondition.

Microsoft's [CopyFiles documentation](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-copyfiles-directive) provides `0x00000010` (`COPYFLG_NO_OVERWRITE`) to preserve existing files. Existing non-versioned files cannot be assumed protected by version checking. The AddReg flag `0x00000002` protects the scheme value, not its cursor files.

**Reproduction:** In a disposable Windows profile, place an older or user-modified `pointer.cur` in the INF destination, optionally with an existing Harmony scheme referring to it. Process the INF. The copy list permits replacing that file, while the scheme entry may remain untouched because of no-clobber. No original-file backup or rollback is provided. Native installation was **not executed** here.

**Smallest fix:** Add the documented no-overwrite flag to every copy entry and explicitly require a fresh destination for a complete installation, or stop advertising the direct INF alternative until its safety is established. Rebuild the UTF-16 artifact and check preservation of a pre-existing sentinel file. Do not rely on AddReg no-clobber to protect files.

**If skipped:** Previously installed or user-authored cursor assets can be lost. This violates the no-existing-data-overwrite requirement independently of F1.

### F3 — FAIL / Medium: failed PowerShell registration leaves a partial installation that blocks retry

**Evidence:** `scripts/build.py:155-159`; actual `dist/windows/Harmony-Cursor-Windows/Register-Scheme.ps1:9-14`. The directory is created before copying and registry writing. There is no `try`, `catch` or failure cleanup. Line 5 rejects any subsequent run if that directory exists. `docs/installation-windows.md:66-71` describes successful-install removal, not failed-install recovery.

**Reproduction:** Start with no Harmony directory/scheme. A source file can disappear or become unreadable after the existence preflight, a copy can fail for insufficient space, or registry writing can be denied after copying. `$ErrorActionPreference = 'Stop'` exits with the newly created directory and any copied files still present. The next run throws `Destination exists; nothing changed.` Fixing F1 does not fix this case.

**Smallest fix:** Catch failures after successfully creating the new destination and remove only artifacts created by this invocation. Never delete the shared Schemes key or anything that predated the invocation. Preserve the original exception and document failed-install recovery; add an injected copy/registry-failure regression check.

**If skipped:** A normal transient failure requires manual cleanup and does not meet the specified safe installation/rollback behavior.

## Should fix

### F4 — FAIL / Medium: INF and documented uninstall disagree when Local AppData is relocated

**Evidence:** `source/windows/install.inf:10,78` and the decoded distributed INF use DIRID 53 plus the literal `AppData\Local\Harmony-Cursor-Dark`. The PowerShell script at line 4 and `docs/installation-windows.md:70` instead use `%LOCALAPPDATA%`.

DIRID 53 is correctly the user profile, **not** the Local AppData special folder. Microsoft's [DIRID](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/using-dirids) and [CSIDL](https://learn.microsoft.com/en-us/windows/win32/shell/csidl) documentation distinguish profile paths from independently located special folders.

**Reproduction:** For a profile `C:\Users\Alice` whose actual Local AppData is `D:\AliceLocal`, INF paths remain `C:\Users\Alice\AppData\Local\Harmony-Cursor-Dark`, while the script and uninstall instructions target `D:\AliceLocal\Harmony-Cursor-Dark`. Following the documented INF uninstall misses the installed folder, and the two methods no longer share collision detection. This path mismatch follows directly from the strings; redirected-folder native behavior was **not tested**.

**Smallest fix:** Use the Local AppData special-folder DIRID consistently in destination and scheme strings, or document the INF's actual profile-relative destination separately. Check both locations in a non-default-profile-path test before claiming equivalence.

**If skipped:** Non-default folder layouts have incomplete removal and inconsistent installation locations. DIRID 53's WHQL deprecation is not, by itself, a finding that this non-driver cursor INF is unsupported.

### F5 — FAIL / Medium: Python optimization disables release validation guards

**Evidence:** `scripts/package.py:75` uses `assert validation["success"]` as the failed-test gate. Archive/member guards also use assertions at lines 20-21, 44, 50 and 57-70.

**Reproduction:** An isolated, in-memory compilation of the exact success assertion rejected `{"success": false}` with optimization level 0, but accepted it at optimization level 1. Thus `python3 -O scripts/package.py` or `PYTHONOPTIMIZE=1` removes the promised gate. No release packaging was executed.

**Smallest fix:** Use explicit exceptions for failed validation and archive safety checks that must remain enforced, regardless of Python optimization. Keep assertions for internal invariants only. Add one negative check under optimized Python.

**If skipped:** A failed test report or unsafe member can bypass the protection advertised by the script. Normal, unoptimized invocation still enforces the current assertions.

## PASS findings

| Status / severity | Check and exact evidence | Reproduction/check and fix |
|---|---|---|
| PASS / Info | **No direct activation or machine-wide installation:** `scripts/build.py:95-161`, `scripts/package.py:73-97`, source/distributed INF `:5-10,77-78`, and distributed PS1 `:1-15`. Registry writes target HKCU Schemes only; no active role writes, `SPI_SETCURSORS`, service, helper execution, HKLM or protected Windows cursor directory appears in these paths. | Read and traced the named generation/registration paths. No runtime claim; F1 still makes registration unsafe. No activation fix required. |
| PASS / Info | **PowerShell 5.1 encoding:** `scripts/build.py:161` uses `utf-8-sig`; the actual `dist/windows/Harmony-Cursor-Windows/Register-Scheme.ps1` begins `EF BB BF` and preserves the em dash in the exact scheme name. | Read text bytes only. Microsoft's [character encoding documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_character_encoding?view=powershell-5.1) supports UTF-8 BOM for non-ASCII Windows PowerShell scripts. No encoding fix required. |
| PASS / Info | **Null/property-name logic, limited to source semantics:** distributed PS1 `:6` reads property names and uses `-contains`, rather than treating an existing property's empty value as absence. It calls no method on `$null` and sets no StrictMode; `docs/installation-windows.md:9` uses `-NoProfile`. | Microsoft's [null documentation](https://learn.microsoft.com/en-us/powershell/scripting/learn/deep-dives/everything-about-null?view=powershell-5.1) supports default null sub-property reads. No null-dereference defect established. Exact missing-key/access-denial behavior remains NOT TESTED on PS5.1; this is not approval of F1's later key recreation. |
| PASS / Info | **Distributed INF encoding and correspondence:** `scripts/build.py:141-142`; actual distributed `install.inf`. It has UTF-16LE BOM `FF FE`, CRLF-only newlines, and equals `source/windows/install.inf` after newline normalization. | Read/decoded only text. No encoding fix required. |
| PASS / Info | **INF file coverage and scheme structure:** source/distributed INF `:12-44,46-78`, generated PS1 `:7,11`, `manifest.json:7-34`. CopyFiles, SourceDisksFiles and manifest asset sets agree: 26 CUR + 3 ANI, all present as ordinary files by metadata. Both installers have the exact manifest's 17-slot order. | Compared text sets/order without reading cursor/image bytes. AddReg `0x00000002` is REG_SZ plus no-clobber, not REG_MULTI_SZ, per [AddReg documentation](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-addreg-directive). No mapping/type fix required; file protection is F2. |
| PASS / Info | **Distributed instructions/notices match:** `scripts/build.py:136-140`; `dist/windows/Harmony-Cursor-Windows/{INSTALL.md,LICENSE,THIRD_PARTY_NOTICES.md,manifest.json}`, corresponding Linux and macOS directories. | All twelve distributed text files compared byte-for-byte equal with their sources. No copy/synchronization fix required for this snapshot. |
| PASS / Info | **Explicit manual activation and bounded removal:** `docs/installation-windows.md:6-20,66-75`, `docs/installation-linux.md:7-25,39-52`, `docs/installation-macos.md:7-15,24-35`, `README.md:27-38`. Users choose activation; restore precedes removal; Windows uses a process-only policy override; macOS forbids SIP/protected-system workarounds. | Read documented operations; did not execute them. Failed-install handling and INF path mismatch need F3/F4. Native behavior is NOT TESTED here. |
| PASS / Info | **Deterministic archive construction, source inspection only:** `scripts/package.py:13-26,33-51,77-97` fixes member ordering, ZIP timestamps/modes, tar owner/time/modes and gzip filename/mtime. EPOCH and ZIP_DATE both denote 2026-11-21 UTC. | Checked code/constants. Same-stack byte reproducibility and final archive contents remain NOT TESTED, not inferred from this PASS. |
| PASS / Info | **Linux link safety in current staged tree:** `scripts/build.py:111-122`, `scripts/package.py:43-45,63-70`; `dist/linux/Harmony-Cursor-Dark/cursors/`. | Metadata-only check found 108 symbolic links, all single-component relative `harmony-*` targets resolving to existing files within the cursor directory. No broken/external link found. Final tar metadata still requires reinspection. |
| PASS / Info | **Publication caveat is explicit:** `LICENSE:23-27`, `THIRD_PARTY_NOTICES.md:3-6,21-24`, `README.md:98-103`, `scripts/package.py:81-89`. Newly authored material is MIT-scoped; unknown underlying reference rights are not purportedly granted. Source packaging names overview/actual-size/animated previews, not `previews/comparison`. | Read license and selection logic, not images. No third-party executable is intentionally bundled by these paths. This disclosure is not permission to redistribute the underlying adaptation. |

## NOT TESTED / outstanding gates

| Status / severity | Missing evidence | Required follow-up / fix |
|---|---|---|
| NOT TESTED / High | **Windows runtime:** no `powershell.exe`, `powershell` or `pwsh` executable was found. Neither installer, PS5.1 parser, absent Schemes key, existing empty-valued scheme, registry access denial, concurrent registration, nor restoration was exercised. | After fixes, use a disposable Windows 10/11 profile and preserve unrelated schemes/files across success, collision and injected-failure cases. Do not execute destructive F1 reproduction on a real user's settings. |
| NOT TESTED / Medium | **Parent's completed tests, archives and final QA evidence:** at initial inspection `dist/` contained only platform directories; `build/validation.json` and completed release archives/checksums were not available. `docs/qa-report.md`/final aggregate review evidence were forthcoming. | Request Agent F reinspection **after** the parent finishes the tests and packaging. Check final member names/types, UTF-16 INF/PS1 extracted text, license copies, symlink targets, checksum/byte-size agreement and same-stack repeated archive hashes. Do not poll for completion or treat this report as final archive approval. |
| NOT TESTED / Medium | **Validation-to-artifact binding:** `scripts/package.py:74-80` reads a success boolean; `scripts/validate.py:15-22` records counts/environment, not hashes binding the report to current files. A final success report has not yet been reviewed. | Parent must validate the actual final built snapshot immediately before packaging and avoid source/asset changes afterward. A previous success report alone cannot establish that changed release inputs passed. |
| NOT TESTED / High, public-distribution gate | **Reference rights clearance:** `LICENSE:24-26` and `THIRD_PARTY_NOTICES.md:5` explicitly say the author/license was not provided. No permission evidence is present in the reviewed text. | Obtain and record permission/license compatibility before public or commercial redistribution. Do not relabel the adaptation as wholly rights-cleared MIT artwork. This is unknown permission, not a finding of proven infringement. |
| NOT TESTED / Info | **macOS/Linux installation and visual/binary quality:** user-local documents were reviewed, not executed; images and pixel decoding were deliberately excluded. | Rely only on separately completed named audits/tests for these claims; target-OS limitations must remain explicit in the release. |

## Inspected critical-file snapshot

These SHA-256 values identify the inspected text artifacts, **not** final archive checksums:

| File | SHA-256 |
|---|---|
| `scripts/build.py` | `024e65e14c150e37333c1db8ca6709679950e1fbbd9a2eade69e996f6ccefaf6` |
| `scripts/package.py` | `02646d7bd97da5fe15fec3308f96b1b0054341ad72ca33bc6f109021c8966e89` |
| `source/windows/install.inf` | `9ee650717ca4406c68fe260a38a10b151a2e01038210374443c9badf7573e217` |
| `dist/windows/Harmony-Cursor-Windows/Register-Scheme.ps1` | `460207376f2639e8cabe1357c0909de40c9287f279f7d836723e88ac31820157` |
| `dist/windows/Harmony-Cursor-Windows/install.inf` | `7add07658b990f65ed705922fb8eba2067805013e7c25de53281acd2315e4ef7` |

**Verdict: fix F1–F3 before shipping Windows registration; resolve F4/F5 for the stated release safety guarantees. Final archives and underlying-artwork redistribution rights are not approved.**

Not checked: installers, configuration changes, images, the parent's forthcoming full tests/archives, or target-OS runtime.
Risk: the inspected PowerShell registration can erase unrelated saved schemes; underlying reference redistribution permission remains unknown.

---

## Source-fix reinspection — 2026-11-21

**Current source status: F1–F5 PASS / resolved at source level. New F6 FAIL / Medium should fix. Generated final files, final test outcomes, archives and Windows runtime remain NOT TESTED.**

This appendix supersedes the original findings **for the revised source hashes below only**. The initial report and its old artifact hashes are retained as historical evidence. In particular, the original F1 destructive registry command is absent from the revised template; the old warning must not be represented as a defect confirmed in the new source. Final distribution approval still requires inspection after the parent's build/tests/package sequence completes.

### Reinspection method

- Re-read `source/windows/Register-Scheme.ps1.in`, `source/windows/install.inf`, `scripts/build.py`, `scripts/package.py`, new `scripts/snapshot.py`, `scripts/validate.py`, `tests/test_release.py`, `tests/test_windows.py`, and revised Windows installation instructions.
- Ran text-only checks of all 29 INF no-overwrite rows and source names, DIRID arithmetic, 17-slot mapping, template substitution, removal of Force/recurse, cleanup tracking order, and Python syntax/guard structure.
- Executed the actual package success-guard AST in isolation under optimization levels 0 and 1: false, zero, string and null success values were rejected; only boolean True passed. No package function or archive writer was run.
- Executed the actual snapshot verification/fingerprint function ASTs with entirely in-memory filesystem/hash stand-ins. Changed hashes, unsafe paths, missing fingerprints and changed file sets were rejected. The F6 omission was reproduced with a positive control. This did not read actual PNGs, generated cursor binaries or image-containing files.
- Did **not** run the parent's four new release tests or full suite, inspect the still-running build's generated installer, look for pending archives, invoke an installer, change configuration, edit implementation/tests, or delegate. Only this appendix was added.

### F1–F5 resolution evidence

| Finding / updated status | Exact source evidence | Check, remaining limit and fix disposition |
|---|---|---|
| **F1 — PASS / source fix** | `source/windows/Register-Scheme.ps1.in:22-23` creates the registry key only if absent, with no `-Force`, then creates one new property without `-Force`. `scripts/build.py:148-151` expands this template and retains UTF-8 BOM output. `tests/test_windows.py:75-76` checks absence of the old command and presence of the conditional. | Text and template-expansion checks confirm the destructive shared-key recreation is removed. No direct active cursor-role writes were introduced. No further source fix for the original F1; native preservation of unrelated scheme values is NOT TESTED. |
| **F2 — PASS / source fix** | `source/windows/install.inf:47-75` applies `,,,0x00000010` to every copy row. `docs/installation-windows.md:29-34` requires a fresh destination and explains why no-overwrite is not an update mechanism. The scheme entry at INF line 78 still has `0x00000002` no-clobber. | Compared all 29 rows with manifest/source-file sets: every row is protected, none omitted. This matches Microsoft's previously cited CopyFiles flag semantics. No further source fix for the original F2; native SetupAPI skip/partial-install behavior is NOT TESTED. |
| **F3 — PASS / source fix with documented interrupted-copy limit** | `source/windows/Register-Scheme.ps1.in:11-35` tracks successful directory creation and successful copies, uses `File.Copy(..., $false)`, cleans only the successfully copied list, calls non-recursive `Directory.Delete(..., $false)`, warns if cleanup remains incomplete, and rethrows the original failure. `docs/installation-windows.md:77-83` covers recovery and deliberately retained unconfirmed partial files. | Confirmed tracking occurs after successful copy, cleanup is conditional on owned-directory creation, and neither shared-key deletion nor recursive removal exists. File.Copy with overwrite=False is a no-overwrite operation, **not** a guarantee that failed copies leave no partial bytes. That limit is now disclosed with safe manual recovery; the original silent partial-install/retry defect is addressed. Native copy-failure and concurrent-file-replacement behavior is NOT TESTED. |
| **F4 — PASS / source fix** | `source/windows/install.inf:10` uses `CursorFiles=16412,"Harmony-Cursor-Dark"`; all 17 paths at line 78 use `%16412%\Harmony-Cursor-Dark\...`. `docs/installation-windows.md:25,30,74` describes actual Local AppData consistently with template line 4. | Checked `0x4000 + 0x1c == 16412`, all substitutions, and exact positional order. This follows Microsoft's DIRID special-folder rule for CSIDL_LOCAL_APPDATA cited in the initial review. No further source fix for F4; relocated-folder native resolution is NOT TESTED. |
| **F5 — PASS / source fix** | `scripts/package.py:21-24,47-55,62-79,83-86` uses explicit ValueErrors, not assertions, for the release/safety gates. `scripts/validate.py:12-13` refuses optimized Python before test discovery. `tests/test_release.py:13-48` supplies four negative tests for optimized failed-validation/member guards, changed asset hashes and optimized validation. | There is no `assert` AST node in the revised package script. The isolated exact success gate remains effective with optimization; isolated snapshot verification also rejects unsafe/missing/changed inputs. The four repository tests were **read, not run**, so their outcomes await the parent. No further source fix for the original F5; the separate snapshot coverage gap is F6 below. |

### F6 — FAIL / Medium, should fix: fingerprints do not bind the tests or validation code

**Evidence:** `scripts/snapshot.py:14-18` seeds only the manifest and `scripts/build.py`/`scripts/render.py`, then enumerates source assets, build PNGs and the three platform trees. It does not include `tests/*.py`, `scripts/validate.py` or `scripts/snapshot.py`. `scripts/package.py:83-86` accepts a passing report once this incomplete fingerprint verifies. `tests/test_release.py:32-43` tests a changed asset hash with a mocked fingerprint, not changes to the validation/test inputs themselves.

**Reproduction:** Validate an unchanged set of assets, then add a failing test or change a parser/assertion in `tests/common.py` before packaging. No currently selected fingerprint changes, so the old success report can still be accepted without running the revised tests. Similarly, the validator or fingerprint implementation can change without invalidating the report.

**Executed evidence:** With the actual `fingerprint()` function and an in-memory mocked filesystem, changes to `tests/test_release.py`, `scripts/validate.py` and `scripts/snapshot.py` left its dictionary identical. Changing the included `source/windows/install.inf` changed the dictionary, confirming the experiment was detecting included-file changes. No real files were modified and no image bytes were read.

**Smallest fix:** Add the relevant Python test/validation sources to the fingerprint selection, excluding `__pycache__`/bytecode; enumerating the project's Python source under `scripts/` and `tests/` is a small consistent approach. Add one regression that a changed test file invalidates a prior report, and one for test-file additions/removals if the same test does not already cover the set change. Keep intentional report/doc edits outside the binding if that is the release workflow.

**If skipped:** Asset bytes are now bound, but an old report can falsely certify the **current** validation suite. The parent must keep tests and validation code unchanged between a fresh validation run and packaging. This is not evidence that the forthcoming parent run has actually used stale tests.

### Updated remaining gates

- **NOT TESTED / Medium:** Actual generated PS1/UTF-16 INF, final validation report, all four new release-test outcomes, completed archives/checksums/member metadata and repeated archive hashes. Request reinspection after the parent finishes; this source pass is not final artifact approval. No completion polling occurred.
- **NOT TESTED / High:** Windows 10/11 PowerShell 5.1 parsing/registry preservation, missing-key/access-denial cases, rollback, INF installation, relocated-folder handling and native runtime. No target-OS success is claimed.
- **NOT TESTED / High, publication gate:** Underlying reference ownership/license clearance remains unknown. The previously inspected MIT scope/caveat is disclosure, not permission for public/commercial redistribution.
- **PASS / limited source coverage:** `scripts/validate.py:17-22` now records asset fingerprints; `scripts/package.py:86` verifies them before packaging writes. `scripts/snapshot.py:21-30` rejects missing, changed and unsafe entries and compares the selected file set. This closes the earlier asset-binding gap for the enumerated inputs, subject to F6 and a sequential, non-mutating build/test/package workflow.

### Reinspected source hashes

| File | SHA-256 |
|---|---|
| `source/windows/Register-Scheme.ps1.in` | `0ce9b5905d89669b453e88f4fa948a5141fd90599a59b06bca67be55db6de143` |
| `source/windows/install.inf` | `398dc83ab77954742096c759e8ff6a400ef28ab2e8ecb7bf83911f991a4e2098` |
| `scripts/build.py` | `ee9e95dba45623c269a86bab26bbcc17b6489f45ec6b79a2b3909593d493df12` |
| `scripts/package.py` | `3c6c75c425a8438615ac4761b0d74d609509cd54f301cd744b49150d7f458f20` |
| `scripts/snapshot.py` | `e3f479531feeb712ed777a9958f8cdf5b688cc2349bd981ac1a5dbd3073fa466` |
| `scripts/validate.py` | `016eb0c4c13dfb093ed05c4d83c3e42a08e3e9968ac0be5e0b05932fd60d6f68` |
| `tests/test_release.py` | `69475fd369a5ce9b0e6b895c6d92fb6212e0b18f06e03efa307b778aa515f154` |
| `tests/test_windows.py` | `1a513bd3ab916d19cd1cae40fa3842fc81ee22274805389fe7fce1e0ef39ee57` |
| `docs/installation-windows.md` | `5dabfbbefa137f4948f18a27b563f9fc222b692457136eef451cd253029b0e1c` |

**Updated verdict: original F1–F5 resolved in source; fix F6 or maintain the explicitly unchanged-test-source constraint. Await final artifact reinspection. No Windows runtime or public-redistribution approval.**

Not checked: images, installers, running build outputs, the parent's full tests/new test outcomes, final archives, or target-OS runtime.
Risk: the fingerprint still omits validation/test sources, and reference redistribution permission remains unknown.

---

## F6 closure reinspection — 2026-11-21

**F6 — PASS / closed at source level (original severity: Medium). Current scoped source findings F1–F6 are resolved.** This appendix supersedes the preceding F6 failure for the current source hashes below; earlier findings remain historical evidence.

**Evidence:** `scripts/snapshot.py:15-18` now enumerates both `scripts/` and `tests/`, alongside source assets and the generated-asset trees, excluding `__pycache__`. The unchanged `verify()` at `scripts/snapshot.py:21-30` checks each recorded hash and the selected file set. `scripts/package.py:83-86` still requires successful validation and calls this verifier before packaging. `tests/test_release.py:13-18` adds `test_fingerprints_include_verification_code`, asserting inclusion of the validator, snapshot implementation, packager, common test helpers and release tests, plus cache exclusion.

**Reproduction / executed closure check:** Ran the current `fingerprint()` and `verify()` ASTs under optimized Python compilation with an entirely in-memory mocked filesystem. All five named verification sources were included, cache entries were excluded and an unchanged snapshot passed. Editing `tests/common.py`, `scripts/validate.py`, `scripts/snapshot.py` or `scripts/package.py` caused rejection. Adding a test caused file-set rejection; removing a test caused missing-input rejection. The earlier F6 bypass no longer reproduced. No actual generated assets or PNG/image bytes were scanned.

**Fix disposition:** The requested source coverage and regression assertion are present. No additional implementation change is required to close F6. This is a source/in-memory verification result, not execution of the repository's image-reading fingerprint regression or the full test suite by Agent F.

| Reinspected file | SHA-256 |
|---|---|
| `scripts/snapshot.py` | `9207c54a49738d52ff1df561c3a9f1f982986bc1d203c5e2226760f5e0c9ba8d` |
| `tests/test_release.py` | `2239c6c88d36d846bfd060322dbf00b811f0642a7f777157c71da7fbf97301b2` |

**Parent-reported test evidence:** 37 tests passed, zero failures/errors/skips, including native libXcursor. Agent F did not independently rerun or inspect the completed validation report in this source-only closure pass; those outcomes are attributed to the parent, not claimed as Agent F execution.

**Remaining status:** Final generated installer text, completed archives, checksum/size agreement and archive reproducibility await the next explicitly requested artifact audit. Windows installation/runtime and underlying reference redistribution permission remain NOT TESTED/unverified. No old assets were revisited, no completion polling occurred, and only this report was appended.

**Updated verdict: F1–F6 closed in source. Await final archive inspection; no Windows runtime or public-redistribution approval is implied.**

Not checked: images, installers, old/final generated assets, completed full-test evidence, archives or target-OS runtime in this closure pass.
Risk: final distribution contents still need inspection; reference redistribution permission remains unknown.
