
import heapq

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
    def _plus_court_chemin(
        self,
        t: Terrain,
        sources: set[tuple[int, int]],
        cible: tuple[int, int],
    ) -> list[tuple[int, int]]:
        file: list[tuple[float, tuple[int, int]]] = [(0.0, s) for s in sources]
        heapq.heapify(file)
        distances: dict[tuple[int, int], float] = {s: 0.0 for s in sources}
        precedents: dict[tuple[int, int], tuple[int, int] | None] = {s: None for s in sources}

        while file:
            cout, (l, c) = heapq.heappop(file)
            if (l, c) == cible:
                break
            if cout > distances.get((l, c), float("inf")):
                continue

            for dl, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nl, nc = l + dl, c + dc
                if not (0 <= nl < len(t.cases) and 0 <= nc < len(t.cases[nl])):
                    continue
                cout_case = 2.0 if t.cases[nl][nc] == Case.OBSTACLE else 1.0
                nouveau_cout = cout + 1.5 + cout_case
                if nouveau_cout < distances.get((nl, nc), float("inf")):
                    distances[(nl, nc)] = nouveau_cout
                    precedents[(nl, nc)] = (l, c)
                    heapq.heappush(file, (nouveau_cout, (nl, nc)))

        chemin: list[tuple[int, int]] = []
        courant: tuple[int, int] | None = cible
        while courant is not None and courant not in sources:
            chemin.append(courant)
            courant = precedents.get(courant)
        if courant is None:
            return []
        chemin.append(courant)
        chemin.reverse()
        return chemin

    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        entree = t.get_entree()
        if entree == (-1, -1):
            return -1, {}, []

        noeud_entree = 0
        noeuds: dict[int, tuple[int, int]] = {0: entree}
        coords_vers_id: dict[tuple[int, int], int] = {entree: 0}
        arcs: list[tuple[int, int]] = []
        prochain_id = 1

        for client in t.get_clients():
            if client in coords_vers_id:
                continue
            chemin = self._plus_court_chemin(t, set(coords_vers_id.keys()), client)
            for i in range(1, len(chemin)):
                prev_coord = chemin[i - 1]
                curr_coord = chemin[i]
                if curr_coord not in coords_vers_id:
                    coords_vers_id[curr_coord] = prochain_id
                    noeuds[prochain_id] = curr_coord
                    prochain_id += 1
                n1 = coords_vers_id[prev_coord]
                n2 = coords_vers_id[curr_coord]
                arc = (min(n1, n2), max(n1, n2))
                if arc not in arcs:
                    arcs.append(arc)

        return noeud_entree, noeuds, arcs

