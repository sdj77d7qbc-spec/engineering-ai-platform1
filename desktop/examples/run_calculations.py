from engineer_ai.engineering.structural.rc_beam import RCBeamInput, design_rectangular_beam
from engineer_ai.engineering.structural.steel_tension import SteelTensionInput, design_tension_member
from engineer_ai.engineering.geotechnical.bearing_capacity import StripFootingInput, terzaghi_strip_footing

if __name__ == "__main__":
    print(design_rectangular_beam(RCBeamInput(300, 500, 30, 500, 120, "ACI318")))
    print(design_rectangular_beam(RCBeamInput(300, 500, 30, 500, 120, "EC2")))
    print(design_tension_member(SteelTensionInput(2000, 1600, 345, 450, "AISC360")))
    print(terzaghi_strip_footing(StripFootingInput(2.0, 1.0, 18.0, 10.0, 30.0)))
