
from Terrain import Terrain, Case
from StrategieReseau import StrategieReseau, StrategieReseauAuto

class Reseau:
    def __init__(self):
        self.strat = StrategieReseauAuto()
        self.noeuds = {}
        self.arcs = []

        self.noeud_entree = -1

    def definir_entree(self, n: int) -> None:
        if n in self.noeuds.keys():
            self.noeud_entree = n
        else:
            self.noeud_entree = -1

    def ajouter_noeud(self, n: int, coords: tuple[int, int]):
        if isinstance(n, int) and n >= 0 and n not in self.noeuds:
            self.noeuds[n] = coords

    def ajouter_arc(self, n1: int, n2: int) -> None:
        if n1 > n2:
            tmp = n2
            n2 = n1
            n1 = tmp
        if n1 not in self.noeuds.keys() or n2 not in self.noeuds.keys():
            return
        if (n1, n2) not in self.arcs:
            self.arcs.append((n1, n2))

    def set_strategie(self, strat: StrategieReseau):
        self.strat = strat

    def _noeuds_atteignables(self) -> set[int]:
        if self.noeud_entree not in self.noeuds:
            return set()
        adjacence = {n: [] for n in self.noeuds}
        for n1, n2 in self.arcs:
            if n1 in adjacence and n2 in adjacence:
                adjacence[n1].append(n2)
                adjacence[n2].append(n1)
        visites = {self.noeud_entree}
        file = [self.noeud_entree]
        while file:
            courant = file.pop(0)
            for voisin in adjacence[courant]:
                if voisin not in visites:
                    visites.add(voisin)
                    file.append(voisin)
        return visites

    def valider_reseau(self) -> bool:
        if self.noeud_entree not in self.noeuds:
            return False
        for n1, n2 in self.arcs:
            if n1 not in self.noeuds or n2 not in self.noeuds:
                return False
            l1, c1 = self.noeuds[n1]
            l2, c2 = self.noeuds[n2]
            if abs(l1 - l2) + abs(c1 - c2) != 1:
                return False
        return len(self._noeuds_atteignables()) == len(self.noeuds)

    def valider_distribution(self, t: Terrain) -> bool:
        entree = t.get_entree()
        if entree == (-1, -1) or self.noeud_entree not in self.noeuds:
            return False
        if self.noeuds[self.noeud_entree] != entree:
            return False
        atteignables = self._noeuds_atteignables()
        coords_atteignables = {self.noeuds[n] for n in atteignables}
        for client in t.get_clients():
            if client not in coords_atteignables:
                return False
        return True

    def configurer(self, t: Terrain):
        self.noeud_entree, self.noeuds, self.arcs  = self.strat.configurer(t)

    def afficher(self) -> None:
        if not self.noeuds:
            print("Réseau vide")
            return
        print(f"Noeuds : {len(self.noeuds)}, arcs : {len(self.arcs)}, entrée : {self.noeud_entree}")
        max_l = max(l for l, _ in self.noeuds.values())
        max_c = max(c for _, c in self.noeuds.values())
        grille = [[" " for _ in range(2 * max_c + 1)] for _ in range(2 * max_l + 1)]
        for n, (l, c) in self.noeuds.items():
            grille[2 * l][2 * c] = "E" if n == self.noeud_entree else "o"
        for n1, n2 in self.arcs:
            if n1 in self.noeuds and n2 in self.noeuds:
                l1, c1 = self.noeuds[n1]
                l2, c2 = self.noeuds[n2]
                if l1 == l2 and abs(c1 - c2) == 1:
                    grille[2 * l1][c1 + c2] = "-"
                elif c1 == c2 and abs(l1 - l2) == 1:
                    grille[l1 + l2][2 * c1] = "|"
        for ligne in grille:
            print("".join(ligne))

    def afficher_avec_terrain(self, t: Terrain) -> None:
        for ligne, l in enumerate(t.cases):
            for colonne, c in enumerate(l):
                if (ligne, colonne) not in self.noeuds.values():
                    if c == Case.OBSTACLE:
                        print("X", end="")
                    elif c == Case.CLIENT:
                        print("C", end="")
                    elif c == Case.VIDE:
                        print("~", end="")
                    elif c == Case.ENTREE:
                        print("E", end="")
                    else:
                        print(" ", end="")
                else:
                    if c == Case.OBSTACLE:
                        print("T", end="")
                    elif c == Case.CLIENT:
                        print("C", end="")
                    elif c == Case.VIDE:
                        print("+", end="")
                    elif c == Case.ENTREE:
                        print("E", end="")
                    else:
                        print(" ", end="")
            print()

    def calculer_cout(self, t: Terrain) -> float:
        cout = 0
        for _ in self.arcs:
            cout += 1.5
        for n in self.noeuds.values():
            if t[n[0]][n[1]] == Case.OBSTACLE:
                cout += 2
            else:
                cout += 1
        return cout

