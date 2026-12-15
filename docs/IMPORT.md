# Import provenance (December 2026)

The initial import brings in the accessible individual research artifacts plus cross-package synthesis. GitHub was initially empty and public. No historical drafts, production data or private records were copied. Four original ZIP archives (stage1, stage2, real-data, consolidated) and supplemental majorizer/smaller-spatial files existed in the conversation workspace. The original archives contain additional large detailed outputs that the connector cannot retrieve as raw ZIP members. The local container cannot reach GitHub. Where exposed files were transferred via text extraction, Python/Markdown/TeX and most JSON retain original blob hashes; some JSON newline bytes and CSV serialization differ (CSV indexing stripped; numeric rendering/line endings may differ). Treat imported CSVs as extracted copies, not checksummed originals. Original exact files including archive-only detailed outputs are preserved in the separate downloadable exact-artifact overlay; apply it in a clean clone after reviewing the diff. See later import manifest and README for missing/replaced paths. No claim that the full historical suite was rerun.

All source package-specific reproduction commands remain valid once archive-only files/requirements are restored or regenerated. Stage 2 summarizer requires original detailed tables or a rerun. Public-data companions passed prior smoke checks but have not completed independent full-data reruns locally. The numerical IAAO example uses 2026 extracted text; exact approved PDF still needs archival verification (endpoint screenshot cache was inconsistent). This import is a repository organization and preservation exercise, not new empirical confirmation.


## Verified import checkpoint

Compared Git blob SHA-1s against all 77 original research artifacts extracted from their archived packages, at commit 7bb011989fa09aa3dcc2cd92586ea62df06f1cf9:

- 50 exact byte matches.
- 19 present as text-extracted copies, not original bytes.
- 8 archive-only files not yet transferred through the connector.

See [IMPORT_MANIFEST.tsv](IMPORT_MANIFEST.tsv) for each original hash and initial remote hash. The archived stage2 SHA256SUMS.txt intentionally describes the **original** full package; it will not pass until the exact artifact overlay is applied. All original experiment source scripts are present and match their source blob hashes; inspect the manifest for precise status. Do not use extracted CSVs as archival originals. Missing files are detailed or derived output tables, not missing main experiment implementations.

### Complete the exact-artifact restoration

Download `refinements_exact_artifacts.zip` from the research handoff in the originating chat. It contains the exact original 77 research files, including the eight archive-only tables; no new or restricted data. From a clean clone of this repository, on a new branch:

```bash
git switch -c restore-exact-artifacts
python scripts/restore_exact_artifacts.py /path/to/refinements_exact_artifacts.zip
python scripts/restore_exact_artifacts.py /path/to/refinements_exact_artifacts.zip --apply
git diff --stat
git add research/
git commit -m "Restore exact archival research artifacts"
git push -u origin restore-exact-artifacts
```

The script validates the ZIP payload against the versioned original Git blob manifest before writing; refuses uncommitted changes or unexpected prior modifications. Dry run first. Review the PR before merging. This step restores bytes without refitting or rewriting past evidence. For future experiments use new run folders. The manifest records initial import, not the live status after collaborators change files.
