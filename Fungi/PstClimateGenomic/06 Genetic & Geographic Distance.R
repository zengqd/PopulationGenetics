# Task: Pearson correlation between genetic and great-circle geographic distance
# Input: site coordinates and a precomputed genetic distance matrix
# Output: density plot and PDF/PNG figures
# Run: Rscript 06_genetic_geographic_distance.R

library(geosphere)

site <- read.delim(
  "1976siteposition_snp4548_matched.txt",
  header = TRUE,
  stringsAsFactors = FALSE
)

# Longitude and latitude
coords <- as.matrix(
  site[, c("Longitude", "Latitude")]
)

rownames(coords) <- site$Station.identifier

# Great-circle distance in metres
site_dist <- geosphere::distm(
  coords,
  fun = geosphere::distHaversine
)

# Convert to kilometres
site_dist <- site_dist / 1000

dimnames(site_dist) <- list(
  site$Station.identifier,
  site$Station.identifier
)

# Save
write.table(
  site_dist,
  file = "1976site_dist_greatcircle.txt",
  sep = "\t",
  quote = FALSE,
  col.names = NA
)

# Check that the file was written
file.exists("1976site_dist_greatcircle.txt")



# ============================================================
# 1. Read the genetic distance matrix
# ============================================================

a_dist <- read.table(
  "1976sample-4548snp.mat",
  header = FALSE,
  row.names = 1,
  check.names = FALSE
)

a_dist <- as.matrix(a_dist)

# Check that the matrix is square
stopifnot(
  nrow(a_dist) == ncol(a_dist),
  nrow(a_dist) == nrow(site)
)

# Check that sample labels match the site table
stopifnot(
  identical(rownames(a_dist), site$Station.identifier)
)

# The file has no column names; column order is assumed to match row order
colnames(a_dist) <- rownames(a_dist)

# Check symmetry and diagonal
isSymmetric(a_dist)
max(abs(diag(a_dist)))

a_dist[1:3, 1:3]


# ============================================================
# 2. Read the precomputed great-circle distance matrix
# ============================================================

site_dist <- as.matrix(
  read.table(
    "1976site_dist_greatcircle.txt",
    header = TRUE,
    row.names = 1,
    check.names = FALSE
  )
)

# Ensure both matrices share the same sample order
stopifnot(
  identical(rownames(site_dist), rownames(a_dist)),
  identical(colnames(site_dist), colnames(a_dist))
)


# ============================================================
# 3. Extract all lower-triangle isolate pairs
# ============================================================

ij <- which(
  lower.tri(site_dist, diag = FALSE),
  arr.ind = TRUE
)

k <- data.frame(
  sample1 = rownames(site_dist)[ij[, 1]],
  sample2 = rownames(site_dist)[ij[, 2]],
  genetic_distance = as.vector(a_dist[ij]),
  geographical_distance = as.vector(site_dist[ij])
)

k <- k[complete.cases(k), ]

nrow(k)


# ============================================================
# 4. Plot
# ============================================================
library(ggplot2)
library(ggpubr)
library(ggpmisc)

plot_theme <- theme_bw() +
  theme(
    text = element_text(family = "serif"),
    axis.text.x = element_text(size = 10, face = "bold"),
    axis.text.y = element_text(size = 10, face = "bold"),
    plot.title = element_text(hjust = 0.5)
  )

p <- ggplot(
  k,
  aes(
    x = geographical_distance,
    y = genetic_distance
  )
) +
  geom_point(
    color = "gray",
    size = 0.3,
    alpha = 0.08
  ) +
  geom_smooth(
    method = "lm",
    color = "black",
    fill = "lightgray",
    size = 0.6
  ) +
  stat_density2d(
    aes(fill = ..level..),
    geom = "polygon",
    alpha = 0.5
  ) +
  scale_fill_gradientn(
    colours = c("#D6D5FE", "blue", "orange", "red")
  ) +
  stat_cor(
    method = "pearson",
    label.x = Inf,
    label.y = Inf,
    hjust = 1,
    vjust = 1,
    family = "serif"
  ) +
  stat_poly_eq(
    aes(label = ..eq.label..),
    formula = y ~ x,
    parse = TRUE,
    geom = "text",
    label.x = Inf,
    label.y = Inf,
    hjust = 1,
    vjust = 2,
    family = "serif"
  ) +
  labs(
    title = "Relationship Between Genetic and Great-circle Geographical Distances",
    x = "Great-circle geographical distance (km)",
    y = "Genetic distance"
  ) +
  plot_theme

print(p)


ggsave(
  filename = "1976_genetic_vs_greatcircle_distance.pdf",
  plot = p,
  device = cairo_pdf,
  width = 7,
  height = 7
)

