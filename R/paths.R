# Portable path resolver for this repository.
# Works when a week script is launched with Rscript, sourced from RStudio
# inside the week folder, or sourced from the repository root.
#
# Usage (from a week-*/scripts/*.R file):
#   source(file.path("...", "R", "paths.R"))  # or use resolve_paths() below
#   p <- resolve_paths("week1_r_analysis")
#   p$week, p$repo, p$raw, p$processed, p$outputs, p$plots

resolve_paths <- function(week_folder) {
  args <- commandArgs(trailingOnly = FALSE)
  file_flag <- sub("^--file=", "", grep("^--file=", args, value = TRUE))

  week_dir <- NULL
  if (length(file_flag) && nzchar(file_flag[[1]])) {
    week_dir <- normalizePath(
      file.path(dirname(file_flag[[1]]), ".."),
      winslash = "/", mustWork = TRUE
    )
  } else if (file.exists(file.path("scripts")) &&
             (dir.exists("outputs") || dir.exists("plots"))) {
    week_dir <- normalizePath(".", winslash = "/", mustWork = TRUE)
  } else if (dir.exists(week_folder)) {
    week_dir <- normalizePath(week_folder, winslash = "/", mustWork = TRUE)
  } else {
    stop(
      "Cannot locate ", week_folder,
      ". Run Rscript from the repo root or from the week folder."
    )
  }

  repo_dir <- normalizePath(file.path(week_dir, ".."), winslash = "/", mustWork = TRUE)
  list(
    week      = week_dir,
    repo      = repo_dir,
    raw       = file.path(repo_dir, "data", "raw"),
    processed = file.path(repo_dir, "data", "processed"),
    outputs   = file.path(week_dir, "outputs"),
    plots     = file.path(week_dir, "plots")
  )
}
