
import unittest
import xmlrunner

from Reseau import Reseau
from Terrain import Terrain, Case

class TestReseau(unittest.TestCase):

    def test_definition_entree(self):
        r = Reseau()
        # Au départ, aucune entrée n'est définie
        self.assertEqual(r.noeud_entree, -1)

        # Cas 1 : le noeud existe, il devient l'entrée
        r.noeuds[0] = (0, 0)
        r.definir_entree(0)
        self.assertEqual(r.noeud_entree, 0)

        # Cas 2 : le noeud n'existe pas, l'entrée revient à -1
        r.definir_entree(5)
        self.assertEqual(r.noeud_entree, -1)

    def test_ajout_noeud(self):
        r = Reseau()

        # Cas 1 : ajout normal
        r.ajouter_noeud(0, (1, 2))
        self.assertIn(0, r.noeuds)
        self.assertEqual(r.noeuds[0], (1, 2))

        # Cas 2 : une clé négative est refusée
        r.ajouter_noeud(-1, (3, 3))
        self.assertNotIn(-1, r.noeuds)

        # Cas 3 : une clé déjà existante est refusée
        r.ajouter_noeud(0, (5, 5))
        self.assertEqual(r.noeuds[0], (1, 2))

        # Cas 4 : une clé qui n'est pas un entier est refusée
        r.ajouter_noeud(2.5, (4, 4))
        self.assertNotIn(2.5, r.noeuds)

        # Au final, un seul noeud a été ajouté
        self.assertEqual(len(r.noeuds), 1)

    def test_ajout_arc(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 1))

        # Cas 1 : ajout normal entre deux noeuds existants
        r.ajouter_arc(0, 1)
        self.assertIn((0, 1), r.arcs)

        # Cas 2 : arc vers un noeud inexistant refusé
        r.ajouter_arc(0, 99)
        self.assertNotIn((0, 99), r.arcs)
        self.assertEqual(len(r.arcs), 1)

        # Cas 3 : doublon refusé
        r.ajouter_arc(0, 1)
        self.assertEqual(len(r.arcs), 1)

        # Cas 4 : l'ordre des identifiants est normalisé (n1 < n2)
        r.ajouter_arc(2, 1)
        self.assertIn((1, 2), r.arcs)
        self.assertNotIn((2, 1), r.arcs)
        self.assertEqual(len(r.arcs), 2)

    def test_validation_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        self.assertTrue(r.valider_reseau())

    def test_validation_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)

        self.assertFalse(r.valider_reseau())

    def test_validation_arc_non_voisin(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeuds[1] = (2, 0)
        r.noeud_entree = 0
        r.arcs.append((0, 1))
        self.assertFalse(r.valider_reseau())

    def test_validation_sans_entree(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeuds[1] = (0, 1)
        r.arcs.append((0, 1))
        self.assertFalse(r.valider_reseau())

    def test_distribution_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.VIDE, Case.CLIENT],
        ]

        self.assertTrue(r.valider_distribution(t))

    def test_distribution_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]

        self.assertFalse(r.valider_distribution(t))

    def test_distribution_entree_mal_placee(self):
        r = Reseau()
        r.noeuds[0] = (0, 1)
        r.noeud_entree = 0
        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE],
                [Case.CLIENT, Case.VIDE],
        ]
        self.assertFalse(r.valider_distribution(t))

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))

