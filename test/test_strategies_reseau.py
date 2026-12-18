
import unittest
import xmlrunner

from unittest.mock import patch

from Terrain import Terrain, Case
from Reseau import Reseau
from StrategieReseau import StrategieReseauAuto, StrategieReseauManuelle

class TestStrategiesReseau(unittest.TestCase):

    def test_config_auto(self):
        r = Reseau()
        r.set_strategie(StrategieReseauAuto())

        t = Terrain()
        t.charger("terrains/t1.txt")
        r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

        t.charger("terrains/t2.txt")
        r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

    def test_config_manuelle(self):
        t = Terrain()
        t.cases = [
            [Case.ENTREE, Case.VIDE],
            [Case.OBSTACLE, Case.CLIENT],
        ]
        r = Reseau()
        r.set_strategie(StrategieReseauManuelle())
        with patch("builtins.input", side_effect=["0 1", "0", "1 1", "1", "q"]):
            r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))
        self.assertEqual(len(r.noeuds), 3)
        self.assertEqual(len(r.arcs), 2)

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))

