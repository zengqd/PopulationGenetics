#!/usr/bin/env Rscript
# Descriptive stacked-bar plotting adapted from 02 Population Structure.R.
# Input fractions are precomputed; this script does not infer groups.
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2L) stop("Usage: Rscript plot_membership.R input.csv output.pdf", call. = FALSE)
if (normalizePath(args[1], mustWork = FALSE) == normalizePath(args[2], mustWork = FALSE)) {
  stop("Input and output must differ.", call. = FALSE)
}
q <- read.csv(args[1], colClasses = "character", check.names = FALSE,
              fileEncoding = "UTF-8-BOM", na.strings = "")
required <- c("sample", "group", "fraction")
if (!all(required %in% names(q)) || !nrow(q)) {
  stop("Expected nonempty CSV with sample, group and fraction columns.", call. = FALSE)
}
q <- q[required]
q$sample <- trimws(q$sample)
q$group <- trimws(q$group)
q$fraction <- suppressWarnings(as.numeric(q$fraction))
if (anyNA(q) || any(!nzchar(q$sample) | !nzchar(q$group)) ||
    anyDuplicated(q[c("sample", "group")]) ||
    any(!is.finite(q$fraction) | q$fraction < 0 | q$fraction > 1)) {
  stop("Invalid label, duplicate sample/group pair, or invalid fraction.", call. = FALSE)
}
groups <- sort(unique(q$group))
samples <- unique(q$sample)
if (!length(groups) %in% 2:5) stop("Expected two to five groups.", call. = FALSE)
q$x <- match(q$sample, samples)
q$component <- match(q$group, groups)
q <- q[order(q$x, q$component), ]
totals <- aggregate(fraction ~ x, q, sum)
if (any(table(q$x) != length(groups)) || any(abs(totals$fraction - 1) > 1e-6)) {
  stop("Each sample must include all groups and fractions must sum to 1.", call. = FALSE)
}
colors <- c("#267a8a", "#e4ae47", "#a46582", "#668652", "#6784c6")
top <- ave(q$fraction, q$x, FUN = cumsum)
pdf(args[2], width = 8, height = 4, title = "Precomputed group membership")
par(mar = c(4, 4, 2, 1))
plot.new()
plot.window(range(q$x) + c(-.5, .5), c(0, 1), xaxs = "i", yaxs = "i")
rect(q$x - .5, top - q$fraction, q$x + .5, top, col = colors[q$component], border = NA)
axis(2, las = 1)
box()
mtext("Membership fraction", side = 2, line = 2.6)
legend("bottom", inset = c(0, -.24), xpd = NA, legend = groups,
       fill = colors[seq_along(groups)], horiz = TRUE, bty = "n")
invisible(dev.off())
