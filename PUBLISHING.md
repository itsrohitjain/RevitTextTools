# Publishing checklist

## Repository layout

This repository is an extension root: `Text Tools.tab/`, `extension.json`,
and `pyrevit-catalog-entry.json` are at the repository root. For manual
installation, package these contents inside a folder named
`RevitTextTools.extension/`.

## Release and catalog publication

1. Verify the public repository:
   https://github.com/itsrohitjain/RevitTextTools
2. Keep `Text Tools.tab` at the repository root; do not nest it inside another
   extension directory in the source repository.
3. Create a GitHub Release with a version tag. Attach an install ZIP whose
   single top-level folder is `RevitTextTools.extension/` and which contains
   `Text Tools.tab/` and `extension.json`.
4. In a fork of https://github.com/pyrevitlabs/pyRevit, create a branch from
   `develop`.
5. Add the object from `pyrevit-catalog-entry.json` to
   `extensions/extensions.json`.
6. Open a pull request to `pyrevitlabs/pyRevit`, base branch `develop`,
   describing the extension and linking to the public repository and release.
7. Respond to maintainer feedback and update the PR if requested.

## Validation before publishing

- Run the pyRevit API compatibility check for every supported Revit version.
- Clean install using the Git URL / Extension Manager.
- Revit 2024, 2025, 2026 and 2027 startup and pyRevit Reload.
- Sheet renaming, view renaming, case sensitivity, no-match search,
  duplicate-name collision, cancel and partial approval.
- Native Find & Replace button.
- Confirm the tool does not rename sheet numbers, text notes, title-block text,
  or view templates.
- Verify 64-bit ElementId values survive collection, DataTable storage and
  reconstruction with `DB.ElementId(Int64(...))`.

## Compatibility note

The rename commands declare `min_revit_version: "2024"`. They therefore use
`ElementId.Value` and .NET `Int64` throughout the DataTable storage and
ElementId reconstruction path. Do not reintroduce `IntegerValue` or narrow
ElementId IDs to `Int32`.
