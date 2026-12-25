"""CSI SAFE / ETABS Windows COM API preflight; requires installed product/API."""
import importlib.util
from ..base import AdapterStatus

class CSIAdapter:
    def __init__(self, product="SAFE"):
        self.product=product.upper()
        if self.product not in {"SAFE","ETABS"}: raise ValueError("product must be SAFE or ETABS")
    def preflight(self) -> AdapterStatus:
        com_available=importlib.util.find_spec("win32com") is not None
        return AdapterStatus(f"CSI {self.product}", "installed version (detect at runtime)", com_available, False,
            "pywin32 is available; CSI API attachment not yet performed." if com_available else "Install optional pywin32 in the Windows environment to use CSI COM automation.",
            ("CSI OAPI/COM attach (planned)", "model database tables (planned)", "analysis and result extraction (planned)"))
