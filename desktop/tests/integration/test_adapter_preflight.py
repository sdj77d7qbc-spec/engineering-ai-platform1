from engineer_ai.integrations.revit.adapter import RevitAdapter
from engineer_ai.integrations.plaxis.adapter import PlaxisAdapter
from engineer_ai.integrations.csi.adapter import CSIAdapter


def test_adapters_return_preflight_status_without_vendor_apps():
    assert RevitAdapter(install_dir="Z:/not-installed").preflight().software == "Autodesk Revit"
    assert PlaxisAdapter(port=1).preflight().software == "PLAXIS 3D"
    assert CSIAdapter("ETABS").preflight().software == "CSI ETABS"
