# Zenodo DOI and citation guidance

The repository has archived software releases on Zenodo. The Concept DOI identifies the project across all versions:

- **Concept DOI (all versions):** https://doi.org/10.5281/zenodo.24582467

The following version-specific DOIs identify archived immutable snapshots:

- **Version-specific DOI for v0.1.2:** https://doi.org/10.5281/zenodo.24597976
- **Version-specific DOI for v0.1.1:** https://doi.org/10.5281/zenodo.24582468

## Which DOI should I cite?

Use the version-specific DOI shown on the Zenodo record for the exact software snapshot used in a study. Do not use an earlier release's DOI to identify a later software snapshot. Use the Concept DOI when referring to the project across releases rather than to one exact version.

## Historical BibTeX example for release v0.1.2

```bibtex
@software{moghadam2026peft_rbicl_zenodo,
  author       = {Ebrahimi Moghadam, Mahsima and
                  Mousavi, Seyyed Amir Hossein and
                  AbbasiRad, Ensieh},
  title        = {A Systematic Comparison of Parameter-Efficient Fine-Tuning and
                  Retrieval-Based In-Context Learning for Large Language
                  Model-Based Question Answering},
  year         = {2026},
  version      = {0.1.2},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.24597976},
  url          = {https://doi.org/10.5281/zenodo.24597976}
}
```

For a manuscript using a numbered Springer bibliography style, the entry may need to be adapted to the selected BibTeX style (for example, `@misc` instead of `@software`). Preserve the version-specific DOI and release number for the archived snapshot being cited.
