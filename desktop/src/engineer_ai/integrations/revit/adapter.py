"""Revit is integrated through an in-process C# add-in and local bridge.
Python must not call Revit API objects directly or from worker threads."""
from pathlib import Path
import os
from ..base import AdapterStatus

class RevitAdapter:
    def __init__(self, install_dir: str | None = None, bridge_url: str = "http://127.0.0.1:8765"):
        self.install_dir = Path(install_dir or r"C:\Program Files\Autodesk\Revit 2027")
        self.bridge_url = bridge_url
    def preflight(self) -> AdapterStatus:
        exe = self.install_dir / "Revit.exe"
        detected = exe.exists()
        return AdapterStatus("Autodesk Revit", "2027.2", detected, False,
            "Revit executable detected; bridge not yet connected." if detected else f"Revit not found at {exe}. Set install_dir.",
            ("read selected element metadata (planned)", "export structural geometry (planned)", "write model changes only after explicit approval (planned)"))
