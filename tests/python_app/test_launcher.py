import unittest
import os
from python_app.launcher import app_root_dir, launcher_exe_dir

class TestLauncherPaths(unittest.TestCase):
    def test_paths_exist(self):
        """Verify that the calculated application root and launcher directory exist."""
        self.assertTrue(os.path.exists(app_root_dir), f"App root directory {app_root_dir} does not exist.")
        self.assertTrue(os.path.exists(launcher_exe_dir), f"Launcher directory {launcher_exe_dir} does not exist.")

    def test_app_root_is_absolute(self):
        """Verify that the app root directory is an absolute path."""
        self.assertTrue(os.path.isabs(app_root_dir), "App root directory is not an absolute path.")

if __name__ == '__main__':
    unittest.main()
