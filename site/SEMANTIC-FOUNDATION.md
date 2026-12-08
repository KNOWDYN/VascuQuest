# Public semantic foundation
Only site/, tools/site/, tests/site/ and three public-site workflows are authorised. The package is read-only.

The canonical public graph is knowledge-graph.jsonld. Run python tools/site/sync_knowledge_graph.py after updating it. CI checks inline synchronisation, references and package version without importing the scientific engine. Stable entity IDs use the canonical Pages URL.

Verified DataCite records:
- https://doi.org/10.13140/rg.2.2.26784.96004 identifies "VascuQuest 0.1.0: A Provenance-Aware Scientific Software Interface to the Pulse Wave DataBase" (Dataset/Code, 2026). CITATION.cff still associates it with 1.0.0, but is protected. The graph uses the GitHub release URL for 1.0.0 and records the historical citation separately.
- https://doi.org/10.5281/zenodo.3275625 identifies PWDB, 4,374 virtual subjects, 2019, PDDL 1.0.
- No new DOI, creator or licence is asserted for the frozen archive or derived public dashboard summary.

Author/version sources: CITATION.cff, pyproject.toml, release v1.0.0. Scientific limitations: docs/SCIENTIFIC_MODEL.md. Dashboard lineage: site/IMPLEMENTATION.md.

Brand: pearl V and Q ring, graphite ground, oxide Q tail; font-independent SVG geometry. Same paths in header/favicon and social preview. The Pages workflow renders the preview directly in the deployment artifact. The tracked PNG remains a legacy snapshot; the validation workflow no longer writes to main.

Host-root robots.txt is outside this repository and its response remains unverified. The project file is informational. Submit the sitemap directly in a verified Search Console property. Pass 2 expands the sitemap and dedicated pages; pass 3 covers external schema validation, browser acceptance and live crawl checks.

## Pass 2: public research library

The public content registry is research-library.json; the graph retains canonical entity identifiers from Pass 1. Run node tools/site/build_public_library.mjs to regenerate all 13 scientific/support pages and sitemap, then python tools/site/sync_knowledge_graph.py to synchronise homepage metadata after graph edits. Generated pages use the shared stylesheet and point to authoritative repository documentation. The cardioacoustics page includes static archived pressure summaries generated from the unchanged data asset. No article metadata or unverified clinical claims are introduced. CI verifies deterministic output and link integrity. Host-root crawl control and live browser/schema verification remain Pass 3 matters.

## Pass 2 closure correction

The eight scientific capability topics are DefinedTerm entities in a single DefinedTermSet. The documentation directory is an ItemList on a CollectionPage; the citation page describes the current software as its main entity and distinguishes historical DOI and dataset references. The standalone graph retains all existing entity IDs. Page-level projections are reference-closed, retaining canonical values and omitting only out-of-page navigation/index relationships. All thirteen guides include deeper documented method, input, qualification and interpretation content. Tests verify page-level closure, canonical node values, scope-specific citation and dataset dependencies, source-document existence and substantive guide sections. No new runtime or public routes were introduced.

## Pass 3: production qualification

The dashboard starts with unavailable readings and disabled controls until the scientific JSON has passed structure checks. Fetch or validation failures clear derived displays and preserve a direct static study link. A keyboard-operable table presents all 21 sampled frequency values; matrix selection restores focus after rendering. Browser CI serves the public directory at /VascuQuest/ and exercises every public URL at 1440, 390 and 320 px widths, scientific state selection, keyboard focus, malformed/failed fetch and JavaScript-disabled fallback. The browser dependency is isolated to CI; no new production dependencies. External font requests are blocked in the browser test to qualify fallback typography. This is not a full WCAG audit or a live Core Web Vitals measurement. Host-root crawl access, indexing and live deployment acceptance require verification after authorised merge; no ranking claims are made.

The website CI runner is pinned to Ubuntu 24.04 for compatibility with the isolated browser tooling. Qualification and deployment share assemble_public_site.py, which renders the current VQ social PNG and verifies its dimensions. The Schema.org vocabulary check reads the official public JSON-LD and verifies term existence, not rich-result eligibility. The post-deploy HTTP check verifies the actual deployed pages and host-root robots response once merge is authorised. The release download URL is the official GitHub source ZIP endpoint, verified from release metadata.

Closing correction: a static no-script angiography variant and explicit stop/play control preserve the original animated SVG, with reduced-motion handling. Browser CI runs axe-core WCAG-tagged checks over all 14 pages at each of three widths, stores full findings and manual-review items, and exercises stop/play and preference changes. The semantic audit checks inherited domains and declared ranges from official Schema.org definitions. Live acceptance checks exact HTML, sitemap and critical assets against the deployed artifact. Automated accessibility results are not a complete manual WCAG conformance assessment.

The first axe audit identified seven homepage contrast targets, one shared library contrast target, and the mobile scrollable data table. The surgical refinement darkens the affected teal text, lightens channel-unit text, and provides a focusable, named table region. The test gate is unchanged.

## Author identity bridge (pending coordinated release)

The existing author Person ID https://khalid-saqr.github.io/#khalid-saqr is canonical across both sites. The former https://knowdyn.github.io/VascuQuest/#author remains an explicitly identified alias and an HTML anchor. Software ID https://knowdyn.github.io/VascuQuest/#software is unchanged. The author's homepage and biography identify the software, and three authored scientific guides link to seven relevant VascuQuest pages; reciprocal page relationships are visible in HTML and represented as relatedLink. No claims are made that the software validates or reproduces the author's publications. The original package and data remain protected. The author-side project catalogue, identity graph and evidence registry record the software separately from scholarly publications. Merge both reviewed pull requests together and validate live identities and links; do not infer ranking changes from markup alone.
