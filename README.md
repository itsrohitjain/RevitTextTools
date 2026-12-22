# Revit Text Tools for pyRevit

**Developed by:** Rohit Jain  
**Published by:** Collab Studio LLP  
**Initial release date:** 18 December 2026  
**Version:** 1.1.0

Revit Text Tools is a community extension for Autodesk Revit running under pyRevit.

## Commands

1. **Replace Text in Sheet Names** — searches and replaces text in sheet names. Sheet numbers are not changed.
2. **Replace Text in View Names** — searches and replaces text in non-template view names.
3. **Replace Text in Family Names** — searches loaded family names and family type names, including system-family types. Search works with no replacement text; enter replacement text to enable renaming.
4. **Find & Replace** — posts Revit's native `FindOrReplace` command.

The custom renaming tools show matching items, individual approval checkboxes, a before/after preview, and a confirmation step. Review proposed changes before approving them.

## Requirements

- Autodesk Revit 2024 (initial target; other versions have not yet been validated).
- pyRevit installed and loaded in Revit.
- The custom WPF tools currently use .NET/WPF and `System.Data`; test with the pyRevit engine configuration used in your environment.

## Install manually

1. Install pyRevit from its official website: https://www.pyrevitlabs.io/
2. Download the latest `RevitTextTools-Install.zip` from the GitHub Releases page.
3. Close Revit.
4. Extract `TextTools.extension` into `%APPDATA%\\pyRevit\\Extensions`.
5. Start Revit and click **pyRevit → Reload**.
6. The **Text Tools** tab should appear.

You can also install the extension from its Git URL using pyRevit's Extension Manager after this repository is public.

## Safety and scope

- Sheet tool: sheet names only; does not change sheet numbers.
- View tool: non-template view names only.
- Family tool: loaded family names and family type names only; does not change instances or type parameters.
- Native command: delegates to Revit's own Find & Replace implementation.
- Always test on a copy of a project and review the preview before approving changes.

## Known validation status

The family-type search and rename flow has been exercised in a Revit 2024 project. The extension has **not yet been independently tested across Revit versions, pyRevit engines, or clean installations**. Please report compatibility issues with the Revit version, pyRevit version/engine, and error traceback.

## Authorship

Copyright (c) 2026 Rohit Jain / Collab Studio LLP.

See [LICENSE](LICENSE).
