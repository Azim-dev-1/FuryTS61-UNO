import unittest

import volume_hotkeys as hotkeys
import furyrgb as app

class VolumeHotkeyTests(unittest.TestCase):
    def test_shortcut_normalization_and_virtual_keys(self):
        self.assertEqual(hotkeys.normalize_shortcut("alt + ctrl + up"),"CTRL+ALT+UP")
        self.assertEqual(hotkeys.normalize_shortcut("a"),"A")
        self.assertEqual(hotkeys.normalize_shortcut("f12"),"F12")
        self.assertEqual(hotkeys.normalize_shortcut("space"),"SPACE")
        self.assertEqual(hotkeys.key_virtual_code("UP"),0x26)
        self.assertEqual(hotkeys.key_virtual_code("F12"),0x7b)
        for value in ("CTRL","CTRL+","CTRL+CTRL+UP","CTRL+UNKNOWN"):
            with self.assertRaises(ValueError):
                hotkeys.normalize_shortcut(value)

    def test_bindings_allow_unassigned_rows_and_reject_duplicates(self):
        bindings=hotkeys.validate_bindings([
            {"action":"volume_up","shortcut":"CTRL+ALT+UP"},
            {"action":"volume_down","shortcut":""},
            {"action":"mute","shortcut":"CTRL+ALT+M"},
        ])
        self.assertEqual(bindings[0]["shortcut"],"CTRL+ALT+UP")
        self.assertEqual(bindings[1]["shortcut"],"")
        duplicate=[dict(binding) for binding in bindings]
        duplicate[1]["shortcut"]="CTRL+ALT+UP"
        with self.assertRaisesRegex(ValueError,"Cada combinación"):
            hotkeys.validate_bindings(duplicate)

    def test_config_validates_enabled_flag(self):
        enabled,bindings=hotkeys.validate_config(False,hotkeys.DEFAULT_BINDINGS)
        self.assertFalse(enabled)
        self.assertEqual(len(bindings),3)
        with self.assertRaises(ValueError):
            hotkeys.validate_config(1,hotkeys.DEFAULT_BINDINGS)

    def test_profile_defaults_and_validates_hotkey_settings(self):
        profile=app.validate_music_profile(dict(
            map=app.DEFAULT_MAP,colors=["#000000"]*61,brightness=50,audio_style=next(iter(app.STYLES))))
        self.assertFalse(profile["volume_hotkeys_enabled"])
        self.assertEqual(profile["volume_hotkeys"],list(hotkeys.DEFAULT_BINDINGS))
        invalid=dict(profile,volume_hotkeys_enabled=True,volume_hotkeys=[
            {"action":"volume_up","shortcut":"UNKNOWN"},
            {"action":"volume_down","shortcut":""},
            {"action":"mute","shortcut":""},
        ])
        with self.assertRaises(ValueError):
            app.validate_music_profile(invalid)

if __name__=="__main__":
    unittest.main()
