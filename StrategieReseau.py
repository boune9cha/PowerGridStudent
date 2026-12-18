
from Terrain import Terrain, Case

class StrategieReseau:
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        return -1, {}, []

class StrategieReseauManuelle(StrategieReseau):
    def _afficher_etat(
        self,
        t: Terrain,
        noeuds: dict[int, tuple[int, int]],
        arcs: list[tuple[int, int]],
    ) -> None:
        coords_vers_id = {coord: nid for nid, coord in noeuds.items()}
        largeur = max((len(ligne) for ligne in t.cases), default=0)
        print("    " + " ".join(f"{c:>2}" for c in range(largeur)))
        for i, ligne in enumerate(t.cases):
            symboles = []
            for j, case in enumerate(ligne):
                if (i, j) in coords_vers_id:
                    symboles.append(str(coords_vers_id[(i, j)]))
                elif case == Case.OBSTACLE:
                    symboles.append("X")
                elif case == Case.CLIENT:
                    symboles.append("C")
                elif case == Case.VIDE:
                    symboles.append("~")
                elif case == Case.ENTREE:
                    symboles.append("E")
                else:
                    symboles.append(" ")
            print(f"{i:>2}: " + " ".join(f"{s:>2}" for s in symboles))
        print(f"Noeuds : {noeuds}")
        print(f"Arcs : {arcs}")

    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        entree = t.get_entree()
        if entree == (-1, -1):
            print("Aucune entrée trouvée sur le terrain.")
            return -1, {}, []

        noeud_entree = 0
        noeuds = {0: entree}
        arcs: list[tuple[int, int]] = []
        prochain_id = 1

        while True:
            self._afficher_etat(t, noeuds, arcs)
            saisie = input("Nouveau noeud 'ligne colonne' (ou 'q' pour terminer) : ").strip()
            if saisie.lower() == "q":
                break

            parties = saisie.split()
            if len(parties) != 2:
                print("Format invalide. Attendu : 'ligne colonne' ou 'q'.")
                continue
            try:
                l, c = int(parties[0]), int(parties[1])
            except ValueError:
                print("Les coordonnées doivent être des entiers.")
                continue

            if not (0 <= l < len(t.cases) and 0 <= c < len(t.cases[l])):
                print("Coordonnées hors du terrain.")
                continue
            if (l, c) in noeuds.values():
                print("Un noeud existe déjà sur cette case.")
                continue

            nouveau_id = prochain_id
            prochain_id += 1
            noeuds[nouveau_id] = (l, c)

            voisins = [
                nid for nid, (nl, nc) in noeuds.items()
                if nid != nouveau_id and abs(nl - l) + abs(nc - c) == 1
            ]
            if not voisins:
                print("Aucun noeud voisin existant à relier pour le moment.")
                continue

            liens = input(
                f"Voisins disponibles {voisins} — IDs à relier (espaces, vide = aucun) : "
            ).strip()
            for token in liens.split():
                try:
                    voisin = int(token)
                except ValueError:
                    print(f"Identifiant invalide ignoré : {token}")
                    continue
                if voisin not in voisins:
                    print(f"Le noeud {voisin} n'est pas un voisin existant.")
                    continue
                arc = (min(voisin, nouveau_id), max(voisin, nouveau_id))
                if arc not in arcs:
                    arcs.append(arc)

        return noeud_entree, noeuds, arcs

class StrategieReseauAuto(StrategieReseau):
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        # TODO
        return -1, {}, []

