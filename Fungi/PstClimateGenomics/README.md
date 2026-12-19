# PstClimateGenomics

This directory contains a standalone descriptive plotting example adapted from
the population-structure plotting step. It visualizes membership fractions
that have already been computed. It does not estimate population structure or
reproduce a paper figure.

## Quick start

Use Python 3.9 or later; no additional packages are required. Run from this
directory:

```bash
python3 plot_membership.py example/synthetic_membership.csv membership.svg
```

Open the SVG in a browser. The input CSV has three columns:
`sample`, `group`, and `fraction`. Include exactly one row per sample and
group, including zero fractions when present. Each sample must have the same
two to five groups and its fractions must sum to one. Bars follow the input
sample order; individual labels are not shown.

The bundled CSV is synthetic. No study data or unpublished sample metadata
are included.

## Base R alternative

`plot_membership.R` adapts the stacked-bar drawing step from `02 Population Structure.R` to the same CSV. It only draws precomputed fractions and needs no additional R packages.

```bash
Rscript plot_membership.R example/synthetic_membership.csv membership.pdf
```
