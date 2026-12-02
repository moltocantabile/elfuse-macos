# Source provenance

Upstream project: https://github.com/sysprog21/elfuse
Upstream license: Apache-2.0, retained in LICENSE and file headers.

The first fork commit on 2026-12-01 imported a locally modified October 2026 snapshot of upstream main. The archive lacked Git metadata.

On 2026-12-02 we fetched upstream history and compared the archive against the last upstream main commit before extraction. All 583 regular files retaining the extraction timestamp matched that commit byte for byte. We used it as the three-way comparison base and kept the original import commit intact. [October comparison base](https://github.com/sysprog21/elfuse/commit/33471885ceefd0e59ed81289aee28d8506f503d0)

The first upstream merge joins the fork and upstream histories at the November 28 upstream tip. Subsequent merges can use the shared Git history directly. The fork keeps its manual build workflow. Upstream’s benchmark suite and reporting tools are available locally, while upstream manages its scheduled jobs and dashboard. [Integrated upstream changes](https://github.com/sysprog21/elfuse/compare/33471885ceefd0e59ed81289aee28d8506f503d0...d3c07851c5b290a80aa9c94b3028e5f421d6fc4d)

The original source, tests, supporting scripts and documentation are preserved. Existing application-specific build outputs, caches, logs, rootfs archives, compiled guest fixtures, personal configuration and proprietary programs were not copied. A small local Mach-O shim extractor is included and selected as the portable build fallback. The top-level README and extraction documentation describe the independent repository.

Local runtime modifications are summarized in docs/local-changes.md. Source headers retain their original authorship; this snapshot does not claim sole authorship of upstream elfuse. Additional changes in this repository are covered by the same Apache-2.0 terms.
