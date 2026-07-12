import os
import subprocess


class Sandbox:

    def __init__(self, folder):
        self.folder = folder

    def check_path(self, path):
        full = os.path.abspath(path)
        if not full.startswith(os.path.abspath(self.folder)):
            raise Exception("Access denied")
        return True

    def run_command(self, command):
        dangerous = [
            "rm -rf",
            "format",
            "shutdown",
            "del /"
        ]
        for item in dangerous:
            if item in command:
                return {"error": "Dangerous command blocked"}

        result = subprocess.run(
            command,
            shell=True,
            cwd=self.folder,
            capture_output=True,
            text=True
        )
        return {"output": result.stdout, "error": result.stderr}