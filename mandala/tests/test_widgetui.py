"""Edits to interface layout files, on the text."""
import json
import unittest

from mandala import widgetui

LAYOUT = """{
  "Collection": {
    "Name": "Panel",
    "ViewPort": {"xorigin": 10, "yorigin": 0, "width": 1790, "height": 1225, "alignment": "TopRight"},
    "Widgets": [{
      "Widget": {
        "Type": "Base",
        "Name": "Stats",
        "ChildWidgets": [
          {
            "Widget": {
\t\t\t  "Type": "Base",
              "Name": "StatIconDamage",
              "ViewPort": {"xorigin": 0, "yorigin": 0, "width": 180, "height": 50},
              "Help": "a \\"quoted\\" } brace",
              "ChildWidgets": [{"Widget": {"Type": "Label", "Name": "Label", "ViewPort": {"yorigin": 15}}}]
            }
          },
          {
            "Widget": {
              "Type": "Base",
              "Name": "StatIconArmor",
              "ViewPort": {"xorigin": 0, "yorigin": 0, "width": 160, "height": 50, "show": true}
            }
          }
        ]
      }
    }]
  }
}"""


class WidgetuiTests(unittest.TestCase):
    def test_values_are_read_by_path(self):
        self.assertEqual(widgetui.get_value(LAYOUT, ("Collection", "ViewPort", "height")), 1225)
        self.assertEqual(widgetui.get_value(LAYOUT, ("ViewPort", "width"), widget="StatIconArmor"), 160)
        self.assertEqual(widgetui.get_value(LAYOUT, ("ChildWidgets", 0, "Widget", "ViewPort", "yorigin"),
                                            widget="StatIconDamage"), 15)
        self.assertEqual(widgetui.get_value(LAYOUT, ("Help",), widget="StatIconDamage"), 'a "quoted" } brace')

    def test_a_value_is_replaced_and_nothing_else_changes(self):
        edited = widgetui.set_value(LAYOUT, ("ViewPort", "width"), 200, widget="StatIconDamage")
        self.assertEqual(edited, LAYOUT.replace('"width": 180', '"width": 200'))
        edited = widgetui.set_value(LAYOUT, ("Collection", "ViewPort", "width"), 3890)
        self.assertEqual(edited, LAYOUT.replace('"width": 1790', '"width": 3890'))

    def test_a_widget_is_copied_in_after_its_sibling(self):
        block = widgetui.widget_block(LAYOUT, "StatIconArmor").replace("StatIconArmor", "StatIconDamageBleed")
        edited = widgetui.insert_after(LAYOUT, "StatIconDamage", block)
        stats = json.loads(edited)["Collection"]["Widgets"][0]["Widget"]["ChildWidgets"]
        self.assertEqual([w["Widget"]["Name"] for w in stats], ["StatIconDamage", "StatIconDamageBleed", "StatIconArmor"])
        piece = ",\n" + " " * 10 + block                     # indented as the sibling
        self.assertEqual(edited.replace(piece, "", 1), LAYOUT)
        self.assertTrue(widgetui.has_widget(edited, "StatIconDamageBleed"))
        self.assertFalse(widgetui.has_widget(LAYOUT, "StatIconDamageBleed"))

    def test_the_files_line_ends_are_kept(self):
        crlf = LAYOUT.replace("\n", "\r\n")
        block = widgetui.widget_block(LAYOUT, "StatIconArmor").replace("StatIconArmor", "New")
        edited = widgetui.insert_after(crlf, "StatIconDamage", block)
        self.assertNotIn("\n", edited.replace("\r\n", ""))
        self.assertEqual(widgetui.get_value(edited, ("ViewPort", "width"), widget="New"), 160)

    def test_a_key_is_added_after_another(self):
        edited = widgetui.add_value(LAYOUT, ("Accessibility",), "IDS_X", widget="StatIconDamage", after="ViewPort")
        piece = ',\n' + " " * 14 + '"Accessibility": "IDS_X"'
        self.assertEqual(edited.replace(piece, "", 1), LAYOUT)
        widget = json.loads(edited)["Collection"]["Widgets"][0]["Widget"]["ChildWidgets"][0]["Widget"]
        self.assertEqual(list(widget), ["Type", "Name", "ViewPort", "Accessibility", "Help", "ChildWidgets"])

    def test_a_key_is_added_at_the_end_with_the_files_line_ends(self):
        crlf = LAYOUT.replace("\n", "\r\n")
        edited = widgetui.add_value(crlf, ("ViewPort", "show2"), False, widget="StatIconArmor")
        self.assertNotIn("\n", edited.replace("\r\n", ""))
        self.assertEqual(widgetui.get_value(edited, ("ViewPort", "show2"), widget="StatIconArmor"), False)
        self.assertEqual(widgetui.get_value(edited, ("ViewPort", "show"), widget="StatIconArmor"), True)

    def test_a_key_that_is_there_is_not_added_again(self):
        with self.assertRaises(KeyError):
            widgetui.add_value(LAYOUT, ("Help",), "x", widget="StatIconDamage")
        with self.assertRaises(KeyError):
            widgetui.add_value(LAYOUT, ("New",), "x", widget="StatIconDamage", after="Nothing")

    def test_names_must_be_unique(self):
        with self.assertRaises(KeyError):
            widgetui.widget_block(LAYOUT, "Label" + "x")
        doubled = LAYOUT.replace('"Name": "StatIconArmor"', '"Name": "StatIconDamage"')
        with self.assertRaises(KeyError):
            widgetui.set_value(doubled, ("ViewPort", "width"), 1, widget="StatIconDamage")


if __name__ == "__main__":
    unittest.main()
