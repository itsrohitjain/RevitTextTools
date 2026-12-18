# -*- coding: utf-8 -*-
# Launch Revit's native Find & Replace command.
from Autodesk.Revit.UI import RevitCommandId, PostableCommand

command_id = RevitCommandId.LookupPostableCommandId(PostableCommand.FindOrReplace)
if command_id is None:
    from pyrevit import forms
    forms.alert("Revit's Find & Replace command could not be found.", title="Text Tools")
else:
    __revit__.PostCommand(command_id)
