# SPDX-License-Identifier: Apache-2.0
"""The checker must accept the published data and reject common mistakes."""
import copy, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check import check, load
from sizing import CASES, load as sizes, total
from reachability import between, designs, edges
DATA = [load(n) for n in ("zones", "conduits", "requirements", "tests", "components")]
class Check(unittest.TestCase):
    def setUp(self):
        self.z, self.c, self.r, self.t, self.m = copy.deepcopy(DATA)
    def errors(self):
        return "\n".join(check(self.z, self.c, self.r, self.t, self.m))
    def test_published_data_is_consistent(self):
        self.assertEqual(self.errors(), "")
    def test_direct_path_from_it_to_process(self):
        self.c[0].update(initiator="L4", target="L2")
        self.assertIn("direct path", self.errors())
    def test_exchange_zones_stay_apart(self):
        self.c[0].update(initiator="DMZ-R", target="DMZ-D")
        self.assertIn("must not communicate", self.errors())
    def test_unknown_zone(self):
        self.c[0]["target"] = "Z9"
        self.assertIn("unknown zone Z9", self.errors())
    def test_requirement_without_test(self):
        self.t = [t for t in self.t if "R-19" not in t["requirements"]]
        self.assertIn("R-19: no test", self.errors())
    def test_duplicate_id(self):
        self.r.append(dict(self.r[0]))
        self.assertIn("duplicate requirement id R-01", self.errors())
    def test_process_never_uses_the_update_relay(self):
        self.c[0].update(initiator="L2", target="DMZ-U")
        self.assertIn("R-34", self.errors())
    def test_no_session_on_a_controller(self):
        self.c[2]["target"] = "L1"
        self.assertIn("R-37", self.errors())
    def test_level_5_stays_behind_level_4(self):
        self.c[0].update(initiator="L5", target="DMZ-D")
        self.assertIn("Level 5", self.errors())
    def test_administration_network_stays_apart(self):
        self.c[-1].update(initiator="L3-S", target="ADM")
        self.assertIn("R-40", self.errors())
    def test_two_zones_cannot_share_a_vlan(self):
        n = load("network")
        n[1]["vlan"] = n[0]["vlan"]
        self.assertIn("used twice", "\n".join(check(self.z, self.c, self.r, self.t, self.m, load("sizing"), n)))
class Sizing(unittest.TestCase):
    def test_complete_small_site_fits_one_64_gb_host(self):
        t = total(sizes(), CASES["Small site with data to IT"])
        self.assertEqual(t["host_ram"], 64)
        self.assertLessEqual(t["cores"], 16)
        self.assertLessEqual(t["main"], 1920)  # four 960 GB disks in RAID 10
class Reachability(unittest.TestCase):
    def test_logs_are_the_only_direct_route_from_it(self):
        d = designs()
        self.assertEqual(between(edges(d["C OTCG standard"], False), "L4"), 3)
        self.assertIsNone(between(edges(d["D OTCG standard, isolated logs"], False), "L4"))
    def test_high_security_has_no_permanent_route_from_outside(self):
        self.assertIsNone(between(edges(designs()["E OTCG high security"], True), "EXT"))
    def test_remote_access_needs_one_zone(self):
        self.assertEqual(between(edges(designs()["C OTCG standard"], False), "EXT"), 1)
if __name__ == "__main__":
    unittest.main()
