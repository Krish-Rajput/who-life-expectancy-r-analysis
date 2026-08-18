#!/usr/bin/env Rscript
# Install the CRAN packages used by Weeks 1–3.
# Base / Recommended packages that do NOT need installing:
#   rpart, nnet, MASS, class, boot, mgcv, lattice, KernSmooth, Matrix, survival, grid
#
# Usage (from the repo root):
#   Rscript install_r_packages.R

repos <- "https://cloud.r-project.org"
needed <- c(
  "readr",
  "dplyr",
  "tidyr",
  "stringr",
  "ggplot2",
  "scales",
  "corrplot",
  "gridExtra",
  "RColorBrewer"
)

have <- rownames(installed.packages())
to_install <- setdiff(needed, have)

if (!length(to_install)) {
  message("All required CRAN packages are already installed: ",
          paste(needed, collapse = ", "))
  quit(status = 0)
}

message("Installing: ", paste(to_install, collapse = ", "))
install.packages(to_install, repos = repos, Ncpus = max(1L, parallel::detectCores() - 1L))

missing <- setdiff(needed, rownames(installed.packages()))
if (length(missing)) {
  stop("Failed to install: ", paste(missing, collapse = ", "))
}
message("Done.")
