# Publishing checklist

1. Create a public GitHub repository named `RevitTextTools`.
2. Replace `REPLACE_WITH_GITHUB_USERNAME` in `TextTools.extension/extension.json` and `pyrevit-catalog-entry.json`.
3. Upload the contents of this repository package. The `Text Tools.tab` folder must be at the repository root, not nested inside `TextTools.extension`.
4. Create a GitHub Release tagged `v1.0.0`; attach a separate install ZIP whose root contains `TextTools.extension/`.
5. Fork `https://github.com/pyrevitlabs/pyRevit`.
6. In your fork, create a branch from `develop`.
7. Edit `extensions/extensions.json` and add the object from `pyrevit-catalog-entry.json` to its `extensions` array.
8. Open a pull request to `pyrevitlabs/pyRevit`, base branch `develop`, describing the extension and linking to your public repo and release.
9. Respond to maintainer feedback and update the PR if requested.

Before submitting, test:
- Clean install with `pyrevit extend` / Extension Manager using the public Git URL.
- Revit 2024 clean start and pyRevit Reload.
- Sheet renaming, view renaming, case sensitivity, no-match search, duplicate-name collision, cancel, and partial approval.
- Native Find & Replace button.
- Confirm the tool does not rename sheet numbers, text notes, title-block text, or view templates.

The GitHub username and public repository URL are placeholders until the author chooses them.
