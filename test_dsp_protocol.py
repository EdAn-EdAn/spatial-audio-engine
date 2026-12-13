"""Sanitized protocol tests verifying AURA 3D interface & acoustic invariants."""

import json
import math
import pathlib
import unittest

from dsp_interface import DSPParametersSpec, SpatializerDSPInterface


class ReferenceWoodworthSpatializer(SpatializerDSPInterface):
    """Minimal reference implementation for protocol & geometry verification."""

    def __init__(self):
        self.params = DSPParametersSpec()
        self.speakers = {}

    def update_parameters(self, new_params: DSPParametersSpec) -> None:
        self.params = new_params

    def update_speaker_position(
        self, name: str, azimuth_deg: float, distance_m: float = 2.0
    ) -> None:
        self.speakers[name] = (azimuth_deg, distance_m)

    def calculate_itd_ild(self, azimuth_deg: float):
        rad = math.radians(azimuth_deg)
        sin_t = abs(math.sin(rad))
        theta = abs(rad)
        itd_sec = (self.HEAD_RADIUS_M / self.SOUND_SPEED_MPS) * (sin_t + theta)
        itd_samples = itd_sec * self.SAMPLE_RATE_HZ
        shadow_gain = 10.0 ** (-(9.0 * sin_t) / 20.0)
        if rad < 0:
            return 0.0, itd_samples, 1.0, shadow_gain
        return itd_samples, 0.0, shadow_gain, 1.0

    def process(self, audio_in):
        return audio_in


class TestSpatialAudioProtocol(unittest.TestCase):
    def setUp(self):
        self.dsp = ReferenceWoodworthSpatializer()
        self.catalog = json.loads(
            pathlib.Path(__file__).with_name("presets_catalog.json").read_text()
        )

    def test_woodworth_symmetry(self):
        dl_c, dr_c, gl_c, gr_c = self.dsp.calculate_itd_ild(0.0)
        self.assertEqual((dl_c, dr_c, gl_c, gr_c), (0.0, 0.0, 1.0, 1.0))

        dl_l, dr_l, gl_l, gr_l = self.dsp.calculate_itd_ild(-90.0)
        self.assertEqual(dl_l, 0.0)
        self.assertGreater(dr_l, 0.0)
        self.assertEqual(gl_l, 1.0)
        self.assertLess(gr_l, 1.0)

    def test_presets_catalog_schema(self):
        self.assertEqual(len(self.catalog["virtual_speakers_7_1"]), 8)
        self.assertIn("Movie Theater", self.catalog["presets"])
        self.assertTrue(self.catalog["presets"]["Bypass (Flat)"]["bypass"])


if __name__ == "__main__":
    unittest.main()
