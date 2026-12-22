# -*- coding: utf-8 -*-
"""
Find / Replace - Revit Family Names
Revit 2024 / pyRevit IronPython.

Layout improvements:
- Strong, larger column-header band with high-contrast colour.
- Proposed replacement is removed from the results grid.
- A dedicated lower preview panel shows the selected row's
  current name and proposed name in large, separate fields.
- Select a result row to update the lower preview.
- Each result has an individual Approve checkbox.
- Find, Select All, Select None, Approve Selected Changes, Cancel.

Scope: Loaded family names and family type names.
"""

import re
import clr

clr.AddReference("System")
clr.AddReference("System.Data")
clr.AddReference("PresentationCore")
clr.AddReference("PresentationFramework")
clr.AddReference("WindowsBase")

from System import Boolean, Int32, String
from System.Data import DataTable
from pyrevit import revit, DB, forms, script

doc = revit.doc
logger = script.get_logger()

MODE = "families"
MODE_LABEL = "Family and Type Names"

XAML = r"""
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="Find and Replace - Family and Type Names"
        Width="1120" Height="760" MinWidth="900" MinHeight="620"
        WindowStartupLocation="CenterScreen" ResizeMode="CanResize"
        Background="#FFF5F6F8">
  <Window.Resources>
    <Style TargetType="{x:Type DataGridColumnHeader}">
      <Setter Property="Background" Value="#FFFFD54F"/>
      <Setter Property="Foreground" Value="#FF202124"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="FontWeight" Value="Bold"/>
      <Setter Property="Padding" Value="9,8,9,8"/>
      <Setter Property="BorderBrush" Value="#FFB58B00"/>
      <Setter Property="BorderThickness" Value="0,0,1,1"/>
      <Setter Property="HorizontalContentAlignment" Value="Left"/>
      <Setter Property="VerticalContentAlignment" Value="Center"/>
    </Style>
    <Style TargetType="{x:Type GroupBox}">
      <Setter Property="FontWeight" Value="SemiBold"/>
      <Setter Property="Padding" Value="8"/>
      <Setter Property="Margin" Value="0,6,0,0"/>
    </Style>
  </Window.Resources>

  <Grid Margin="16">
    <Grid.RowDefinitions>
      <RowDefinition Height="Auto"/>
      <RowDefinition Height="Auto"/>
      <RowDefinition Height="*"/>
      <RowDefinition Height="Auto"/>
      <RowDefinition Height="155"/>
      <RowDefinition Height="Auto"/>
    </Grid.RowDefinitions>

    <TextBlock Grid.Row="0"
      Text="FIND AND REPLACE — MODE_LABEL_PLACEHOLDER"
      FontSize="19" FontWeight="Bold" Foreground="#FF202124"
      Margin="0,0,0,14"/>

    <Grid Grid.Row="1" Margin="0,0,0,12">
      <Grid.ColumnDefinitions>
        <ColumnDefinition Width="Auto"/>
        <ColumnDefinition Width="2*"/>
        <ColumnDefinition Width="Auto"/>
        <ColumnDefinition Width="2*"/>
        <ColumnDefinition Width="Auto"/>
      </Grid.ColumnDefinitions>
      <TextBlock Grid.Column="0" Text="Find:" FontWeight="SemiBold"
                 VerticalAlignment="Center" Margin="0,0,8,0"/>
      <TextBox x:Name="FindBox" Grid.Column="1" Height="32"
               FontSize="14" VerticalContentAlignment="Center"/>
      <TextBlock Grid.Column="2" Text="Replace with:" FontWeight="SemiBold"
                 VerticalAlignment="Center" Margin="16,0,8,0"/>
      <TextBox x:Name="ReplaceBox" Grid.Column="3" Height="32"
               FontSize="14" VerticalContentAlignment="Center"/>
      <Button x:Name="FindButton" Grid.Column="4" Content="Find"
              Width="92" Height="32" FontSize="13" FontWeight="SemiBold"
              Margin="12,0,0,0" Click="find_clicked"/>
    </Grid>

    <DataGrid x:Name="PreviewGrid" Grid.Row="2"
      AutoGenerateColumns="False" CanUserAddRows="False"
      CanUserDeleteRows="False" CanUserReorderColumns="True"
      CanUserResizeRows="True" HeadersVisibility="Column"
      GridLinesVisibility="Horizontal" SelectionMode="Single"
      SelectionUnit="FullRow" IsReadOnly="False"
      AlternationCount="2" FontSize="13"
      RowHeight="30" SelectionChanged="selection_changed"
      Background="White" BorderBrush="#FFB8BEC7"
      BorderThickness="1">
      <DataGrid.Columns>
        <DataGridCheckBoxColumn Header="Approve" Width="82"
          Binding="{Binding [Approve], UpdateSourceTrigger=PropertyChanged}"/>
        <DataGridTextColumn Header="Type" Width="125"
          Binding="{Binding [Type]}" IsReadOnly="True"/>
        <DataGridTextColumn Header="Location" Width="175"
          Binding="{Binding [Location]}" IsReadOnly="True"/>
        <DataGridTextColumn Header="Current name" Width="*"
          Binding="{Binding [Before]}" IsReadOnly="True"/>
      </DataGrid.Columns>
    </DataGrid>

    <Grid Grid.Row="3" Margin="0,10,0,8">
      <Grid.ColumnDefinitions>
        <ColumnDefinition Width="Auto"/>
        <ColumnDefinition Width="Auto"/>
        <ColumnDefinition Width="*"/>
        <ColumnDefinition Width="Auto"/>
      </Grid.ColumnDefinitions>
      <Button x:Name="AllButton" Grid.Column="0" Content="Select All"
              Width="90" Height="29" Margin="0,0,8,0"
              Click="select_all_clicked"/>
      <Button x:Name="NoneButton" Grid.Column="1" Content="Select None"
              Width="96" Height="29" Click="select_none_clicked"/>
      <CheckBox x:Name="CaseCheck" Grid.Column="2" Content="Match case"
                VerticalAlignment="Center" Margin="16,0,0,0"/>
      <TextBlock x:Name="StatusText" Grid.Column="3"
                 VerticalAlignment="Center" HorizontalAlignment="Right"
                 FontWeight="SemiBold"/>
    </Grid>

    <GroupBox Grid.Row="4" Header="PREVIEW — SELECT A ROW ABOVE TO SEE THE EXACT CHANGE"
              BorderBrush="#FF8A929E" Background="White" Padding="10"
              Margin="0,4,0,0" MinHeight="145">
      <Grid>
        <Grid.ColumnDefinitions>
          <ColumnDefinition Width="*"/>
          <ColumnDefinition Width="36"/>
          <ColumnDefinition Width="*"/>
        </Grid.ColumnDefinitions>
        <Grid.RowDefinitions>
          <RowDefinition Height="Auto"/>
          <RowDefinition Height="Auto"/>
        </Grid.RowDefinitions>

        <Border Grid.Column="0" Grid.Row="0" Background="#FFE9EDF2"
                CornerRadius="4" Padding="9" Margin="0,0,0,5">
          <TextBlock Text="CURRENT NAME" FontSize="12"
                     FontWeight="Bold" Foreground="#FF424B57"/>
        </Border>
        <Border Grid.Column="2" Grid.Row="0" Background="#FFDDF2E1"
                CornerRadius="4" Padding="9" Margin="0,0,0,5">
          <TextBlock Text="PROPOSED REPLACEMENT" FontSize="12"
                     FontWeight="Bold" Foreground="#FF14532D"/>
        </Border>

        <Border Grid.Column="0" Grid.Row="1" Background="#FFF3F4F6"
                BorderBrush="#FFD0D5DD" BorderThickness="1"
                CornerRadius="4" Padding="12" MinHeight="66">
          <TextBlock x:Name="BeforePreview" Text="Select a result row above."
                     FontSize="16" FontWeight="SemiBold"
                     TextWrapping="Wrap" VerticalAlignment="Center"/>
        </Border>
        <TextBlock Grid.Column="1" Grid.Row="1" Text="→"
                   FontSize="24" FontWeight="Bold"
                   HorizontalAlignment="Center" VerticalAlignment="Center"
                   Foreground="#FF475569"/>
        <Border Grid.Column="2" Grid.Row="1" Background="#FFEAF7EC"
                BorderBrush="#FF86C995" BorderThickness="1"
                CornerRadius="4" Padding="12" MinHeight="66">
          <TextBlock x:Name="AfterPreview" Text="Proposed name will appear here."
                     FontSize="16" FontWeight="Bold"
                     Foreground="#FF166534"
                     TextWrapping="Wrap" VerticalAlignment="Center"/>
        </Border>
      </Grid>
    </GroupBox>

    <DockPanel Grid.Row="5" LastChildFill="False" Margin="0,12,0,2"
               VerticalAlignment="Center">
      <TextBlock DockPanel.Dock="Left" Foreground="#FF606873"
                 VerticalAlignment="Center"
                 Text="SCOPE_PLACEHOLDER"/>
      <StackPanel DockPanel.Dock="Right" Orientation="Horizontal">
        <Button x:Name="ApplyButton" Content="Approve Selected Changes"
                Width="190" Height="34" Margin="8,0,8,0"
                FontWeight="SemiBold" IsEnabled="False"
                Click="apply_clicked"/>
        <Button x:Name="CancelButton" Content="Cancel"
                Width="90" Height="34" IsCancel="True"
                Click="cancel_clicked"/>
      </StackPanel>
    </DockPanel>
  </Grid>
</Window>
"""


class FindReplaceWindow(forms.WPFWindow):
    def __init__(self):
        xaml = XAML.replace("MODE_LABEL_PLACEHOLDER", MODE_LABEL)
        scope = "Loaded family names and family type names are included. Each proposed change is listed separately."
        xaml = xaml.replace("SCOPE_PLACEHOLDER", scope)
        forms.WPFWindow.__init__(self, xaml, literal_string=True)
        self.Title = "Find and Replace - {}".format(MODE_LABEL)
        self.rows = DataTable()
        self.rows.Columns.Add("Approve", Boolean)
        self.rows.Columns.Add("Type", String)
        self.rows.Columns.Add("Location", String)
        self.rows.Columns.Add("Before", String)
        self.rows.Columns.Add("After", String)
        self.rows.Columns.Add("ElementId", Int32)
        self.PreviewGrid.ItemsSource = self.rows.DefaultView
        self.FindBox.Text = ""
        self.FindBox.ToolTip = "Enter the word or phrase to find"
        self.ReplaceBox.Text = ""
        self.ReplaceBox.ToolTip = "Enter the replacement word or phrase"
        self.StatusText.Text = "Enter search text and click Find. Replacement is optional."
        self.replace_requested = False
        self.FindBox.Focus()

    def _contains(self, text, find_text, match_case):
        if match_case:
            return find_text in text
        return find_text.lower() in text.lower()

    def _replace(self, text, find_text, replacement, match_case):
        flags = 0 if match_case else re.IGNORECASE
        return re.sub(re.escape(find_text), lambda m: replacement,
                      text, flags=flags)

    def _add(self, element, kind, location, before, after):
        row = self.rows.NewRow()
        row["Approve"] = True
        row["Type"] = kind
        row["Location"] = location
        row["Before"] = before
        row["After"] = after
        row["ElementId"] = element.Id.IntegerValue
        self.rows.Rows.Add(row)

    def find_clicked(self, sender, args):
        find_text = self.FindBox.Text or ""
        replacement = self.ReplaceBox.Text or ""
        match_case = bool(self.CaseCheck.IsChecked)

        if not find_text.strip():
            forms.alert("Please enter text in the Find field.",
                        title="Find and Replace")
            return

        self.replace_requested = bool(replacement.strip())

        self.rows.Rows.Clear()
        self.BeforePreview.Text = "Select a result row above."
        self.AfterPreview.Text = "Proposed name will appear here."

        if MODE == "sheets":
            sheets = (DB.FilteredElementCollector(doc)
                      .OfClass(DB.ViewSheet)
                      .WhereElementIsNotElementType()
                      .ToElements())
            for sheet in sheets:
                try:
                    before = sheet.Name
                    if self._contains(before, find_text, match_case):
                        after = self._replace(before, find_text, replacement, match_case)
                        self._add(sheet, "Sheet name",
                                  "Sheet {}".format(sheet.SheetNumber), before, after)
                except Exception as ex:
                    logger.debug("Sheet search issue: {}".format(ex))
        elif MODE == "views":
            views = (DB.FilteredElementCollector(doc)
                     .OfClass(DB.View)
                     .WhereElementIsNotElementType()
                     .ToElements())
            for view in views:
                try:
                    if isinstance(view, DB.ViewSheet) or view.IsTemplate:
                        continue
                    before = view.Name
                    if self._contains(before, find_text, match_case):
                        after = self._replace(before, find_text, replacement, match_case)
                        self._add(view, "View name",
                                  "View ID {}".format(view.Id.IntegerValue), before, after)
                except Exception as ex:
                    logger.debug("View search issue: {}".format(ex))
        else:
            families = (DB.FilteredElementCollector(doc)
                        .OfClass(DB.Family)
                        .WhereElementIsNotElementType()
                        .ToElements())
            for family in families:
                try:
                    before = family.Name
                    if self._contains(before, find_text, match_case):
                        after = self._replace(before, find_text, replacement, match_case)
                        category = family.FamilyCategory.Name if family.FamilyCategory else "Uncategorized"
                        self._add(family, "Family name",
                                  "{} | Family ID {}".format(category, family.Id.IntegerValue),
                                  before, after)
                except Exception as ex:
                    logger.debug("Family search issue: {}".format(ex))
            # FamilySymbol covers loadable-family types only. System-family
            # types (for example panels and railings) are other ElementType
            # subclasses, so inspect all element types and keep those with a
            # family name.
            family_types = (DB.FilteredElementCollector(doc)
                            .OfClass(DB.ElementType)
                            .WhereElementIsElementType()
                            .ToElements())
            for family_type in family_types:
                try:
                    # Keep this focused on actual family types. Other element
                    # types (such as raster images) may also have a name that
                    # matches the search but are not family types.
                    try:
                        family_name = str(family_type.FamilyName or "")
                    except Exception:
                        family_name = ""
                    if not family_name:
                        continue
                    # Reading ElementType.Name through IronPython can fail for
                    # some system types. Revit stores the displayed type name
                    # in SYMBOL_NAME_PARAM, which is also the name shown in
                    # the Project Browser.
                    name_param = family_type.get_Parameter(
                        DB.BuiltInParameter.SYMBOL_NAME_PARAM)
                    before = name_param.AsString() if name_param else None
                    if not before:
                        before = str(family_type.Name)
                    if self._contains(before, find_text, match_case):
                        after = self._replace(before, find_text, replacement, match_case)
                        category = (family_type.Category.Name
                                    if family_type.Category else "Uncategorized")
                        location = "{} | Type ID {}".format(
                            category, family_type.Id.IntegerValue)
                        if family_name:
                            location = "{} | {}".format(category, family_name)
                            location += " | Type ID {}".format(
                                family_type.Id.IntegerValue)
                        self._add(family_type, "Family type",
                                  location, before, after)
                except Exception as ex:
                    logger.debug("Family type search issue for element {}: {} ({})".format(
                        family_type.Id.IntegerValue, ex, type(ex).__name__))

        count = self.rows.Rows.Count
        self.StatusText.Text = "{} match(es) found.".format(count)
        if count and not self.replace_requested:
            self.StatusText.Text += " Enter replacement text to enable renaming."
        self.ApplyButton.IsEnabled = count > 0 and self.replace_requested

    def selection_changed(self, sender, args):
        try:
            selected = self.PreviewGrid.SelectedItem
            if selected is None:
                return
            view = selected.Row
            self.BeforePreview.Text = str(view["Before"])
            if self.replace_requested:
                self.AfterPreview.Text = str(view["After"])
            else:
                self.AfterPreview.Text = "Search only — no replacement entered."
        except Exception as ex:
            logger.debug("Could not update preview: {}".format(ex))

    def select_all_clicked(self, sender, args):
        for row in self.rows.Rows:
            row["Approve"] = True

    def select_none_clicked(self, sender, args):
        for row in self.rows.Rows:
            row["Approve"] = False

    def apply_clicked(self, sender, args):
        if not self.replace_requested:
            forms.alert("Enter replacement text before approving changes.",
                        title="Find and Replace")
            return
        try:
            self.PreviewGrid.CommitEdit()
            self.PreviewGrid.CommitEdit()
        except Exception:
            pass

        chosen = [r for r in self.rows.Rows if bool(r["Approve"])]
        if not chosen:
            forms.alert("No rows are selected. Tick the Approve boxes for the changes you want.",
                        title="Find and Replace")
            return

        answer = forms.alert(
            "You are approving {} selected change(s).\n\n"
            "Review the lower preview panel and the Current name column.\n"
            "Continue?".format(len(chosen)),
            title="Approve selected changes",
            yes=True, no=True)
        if not answer:
            return

        changed = 0
        failures = []

        with revit.Transaction("Find and Replace {}".format(MODE_LABEL)):
            for row in chosen:
                try:
                    element = doc.GetElement(DB.ElementId(int(row["ElementId"])))
                    before = str(row["Before"])
                    after = str(row["After"])
                    if element is None:
                        failures.append("{}: element no longer exists".format(before))
                        continue
                    if str(row["Type"]) == "Family type":
                        name_param = element.get_Parameter(
                            DB.BuiltInParameter.SYMBOL_NAME_PARAM)
                        current_name = name_param.AsString() if name_param else None
                        if current_name != before:
                            failures.append("{}: name changed since search".format(before))
                            continue
                        # IronPython's getter for Element.Name raises
                        # AttributeError on some ElementType subclasses, while
                        # the setter remains supported. Use the parameter for
                        # the stale-name check and assign through Name.
                        element.Name = after
                    else:
                        if element.Name != before:
                            failures.append("{}: name changed since search".format(before))
                            continue
                        element.Name = after
                    changed += 1
                except Exception as ex:
                    failures.append("{}: {}".format(str(row["Before"]), ex))
                    logger.exception("Rename failed")

        summary = "Successfully changed: {}\nFailed or skipped: {}".format(
            changed, len(failures))
        if failures:
            summary += "\n\n" + "\n".join(failures[:10])
        forms.alert(summary, title="Find and Replace result")
        self.Close()

    def cancel_clicked(self, sender, args):
        self.Close()


def main():
    if doc is None:
        forms.alert("Open a Revit project first.", title="Find and Replace")
        return
    window = FindReplaceWindow()
    window.show_dialog()


if __name__ == "__main__":
    main()

