# BoardgameQA public solver implementation screen — 2026-12-09

Status: **SOURCE-METADATA ONLY; NO DATA ARCHIVE OR MEMBER ACCESSED.** This checks whether the paper points to a first-party implementation that could settle the generator's solver semantics.

## H / T / D / C / U

- **H:** The official paper or an indexed public repository may expose the exact solver source needed to compare BoardgameQA's label generator with Maher `DL(∂||)`.
- **T:** Inspect the official arXiv HTML's external links and run public GitHub repository searches for `BoardgameQA` and `BoardgameQA dataset`. Do not request the dataset archive or inspect any archive member.
- **D:** Advance the exact-solver mapping gate only if an authoritative repository or code link identifies the solver/label adapter. No code link means mapping remains unresolved.
- **C:** Source code may exist inside the paper-linked ZIP, under an unlinked repository name, or in a separate author release not found by these searches.
- **U:** The dataset ZIP and its contents, including any possible scripts, were not accessed. The search does not prove that no implementation exists elsewhere.

## Result

The official arXiv HTML for Kazemi et al., arXiv:2306.07934, links to Google Research T5X in its experiment discussion and gives a Google Cloud Storage URL for the dataset archive. No BoardgameQA-specific solver repository or source code link appears among the official paper's GitHub links. Public GitHub repository searches for `BoardgameQA` and `BoardgameQA dataset` returned no repositories. This is a bounded search result, not proof of absence.

The exact generator solver and label adapter remain unverified. Our c1–c8/clingo fixture passes establish only that selected hand-authored ground theories agree with Maher et al.'s formal compilation; they do not show that the BoardgameQA generator or released labels use that implementation. Keep all benchmark payload access gated until an authoritative code/semantics route or an independently adjudicated alternative is available.

## Reproducibility and access boundary

- Source reviewed: [official arXiv HTML](https://arxiv.org/html/2306.07934); arXiv:2306.07934.
- External-link extraction found GitHub links for T5X and arXiv HTML feedback/authoring infrastructure; no project-specific solver repo link.
- GitHub public repository search queries: `BoardgameQA`; `BoardgameQA dataset`. Both returned zero results in the connected search tool.
- No GET/HEAD request was made to the dataset ZIP. No corpus member, row, label, or generated theory was opened.

Overall objective: **ACTIVE / NOT COMPLETE**.
