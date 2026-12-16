"""Tests du jeu de bataille.

Lancer : python test_bataille.py
Le programme affiche, pour chaque test, le résultat attendu, le résultat obtenu
et le verdict : à copier dans le document des résultats de tests.
"""

import io
import os
import subprocess
import sys
import unittest

from carte import COULEURS, Carte
from joueur import Joueur
from paquet import Paquet
from partie import Partie

RESULTATS = []  # (identifiant, description, attendu, obtenu, verdict)


def carte(valeur, couleur="cœur"):
    """Raccourci pour créer une carte dans les tests."""
    return Carte(couleur, valeur)


def partie_avec_mains(main1, main2):
    """Crée une partie dont les mains sont imposées (pour tester des cas précis)."""
    partie = Partie(graine=0)
    partie.joueur1.vider_main()
    partie.joueur2.vider_main()
    partie.joueur1.ramasser(main1)
    partie.joueur2.ramasser(main2)
    return partie


class TestBataille(unittest.TestCase):
    """Tests T1 à T7 du plan de tests du cahier des charges."""

    def verifier(self, identifiant, description, attendu, obtenu):
        """Compare attendu et obtenu, et garde la ligne pour le tableau des résultats."""
        verdict = "OK" if attendu == obtenu else "ÉCHEC"
        RESULTATS.append((identifiant, description, attendu, obtenu, verdict))
        self.assertEqual(attendu, obtenu, f"{identifiant} : {description}")

    # ---------------------------------------------------------------- T1
    def test_t1_generation_du_paquet(self):
        paquet = Paquet()
        cartes = paquet.cartes
        self.verifier("T1", "nombre de cartes du paquet", 52, len(cartes))
        self.verifier("T1", "cartes toutes différentes (couleur + valeur)", 52, len(set(cartes)))
        par_couleur = {c: sum(1 for k in cartes if k.couleur == c) for c in COULEURS}
        self.verifier("T1", "13 cartes par couleur", {c: 13 for c in COULEURS}, par_couleur)

    def test_t1_images_des_cartes(self):
        paquet = Paquet()
        existantes = sum(1 for c in paquet.cartes if os.path.isfile(c.chemin_image()))
        self.verifier("T1", "chaque carte a son image dans cartes/", 52, existantes)
        self.verifier("T1", "nom de l'image de la Dame de cœur", "Dame de Coeur.png",
                      Carte("cœur", 12).nom_image())

    # ---------------------------------------------------------------- T2
    def test_t2_distribution(self):
        paquet = Paquet()
        paquet.melanger()
        j1, j2 = Joueur("A"), Joueur("B")
        paquet.distribuer(j1, j2)
        self.verifier("T2", "cartes du joueur 1", 26, j1.nombre_cartes())
        self.verifier("T2", "cartes du joueur 2", 26, j2.nombre_cartes())
        self.verifier("T2", "aucune carte en commun", 0, len(set(j1.main) & set(j2.main)))
        self.verifier("T2", "paquet vide après distribution", 0, paquet.taille())
        self.verifier("T2", "52 cartes différentes réparties", 52, len(set(j1.main) | set(j2.main)))

    # ---------------------------------------------------------------- T3
    def test_t3_comparaison_de_deux_cartes(self):
        self.verifier("T3", "12 contre 5 : plus forte", 1, carte(12).comparer(carte(5)))
        self.verifier("T3", "5 contre 12 : plus faible", -1, carte(5).comparer(carte(12)))
        self.verifier("T3", "7 contre 7 (couleurs différentes) : égale", 0,
                      carte(7, "cœur").comparer(carte(7, "pique")))
        self.verifier("T3", "As contre Roi : l'as est plus fort", 1, carte(1).comparer(carte(13)))

    # ---------------------------------------------------------------- T4
    def test_t4_egalite_bataille_simple(self):
        partie = partie_avec_mains(
            [carte(5), carte(2, "trèfle"), carte(9, "pique")],
            [carte(5, "carreau"), carte(3, "trèfle"), carte(4, "pique")])
        resultat = partie.jouer_tour()
        self.verifier("T4", "bataille simple : nombre de batailles", 1, resultat.nb_batailles)
        self.verifier("T4", "bataille simple : gagnant du tour", partie.joueur1.nom, resultat.gagnant.nom)
        self.verifier("T4", "bataille simple : cartes ramassées", 6, partie.joueur1.nombre_cartes())

    def test_t4_double_bataille(self):
        partie = partie_avec_mains(
            [carte(5), carte(2, "trèfle"), carte(6, "pique"), carte(3, "carreau"), carte(9)],
            [carte(5, "carreau"), carte(8, "trèfle"), carte(6, "carreau"), carte(4, "trèfle"), carte(2, "pique")])
        resultat = partie.jouer_tour()
        self.verifier("T4", "double bataille : nombre de batailles", 2, resultat.nb_batailles)
        self.verifier("T4", "double bataille : cartes ramassées", 10, partie.joueur1.nombre_cartes())

    def test_t4_joueur_a_court_de_cartes(self):
        # Le joueur 1 n'a plus aucune carte pour la bataille : il perd.
        partie = partie_avec_mains([carte(5)], [carte(5, "carreau"), carte(2, "trèfle"), carte(8, "pique")])
        resultat = partie.jouer_tour()
        self.verifier("T4", "sans carte pour la bataille : gagnant", partie.joueur2.nom, resultat.gagnant.nom)
        self.verifier("T4", "sans carte pour la bataille : partie terminée", True, partie.est_terminee())
        self.verifier("T4", "sans carte pour la bataille : cartes conservées", 4, partie.total_cartes())

    def test_t4_derniere_carte_jouee_face_visible(self):
        # Le joueur 1 n'a qu'une carte pour la bataille : elle est jouée face visible.
        partie = partie_avec_mains(
            [carte(5), carte(3, "trèfle")],
            [carte(5, "carreau"), carte(2, "trèfle"), carte(8, "pique")])
        resultat = partie.jouer_tour()
        self.verifier("T4", "une seule carte pour la bataille : gagnant", partie.joueur2.nom, resultat.gagnant.nom)
        self.verifier("T4", "une seule carte pour la bataille : cartes ramassées", 5, resultat.nb_cartes_gagnees)

    def test_t4_egalite_parfaite(self):
        partie = partie_avec_mains([carte(5)], [carte(5, "carreau")])
        partie.jouer_tour()
        self.verifier("T4", "deux joueurs à court en même temps : partie terminée", True, partie.est_terminee())
        self.verifier("T4", "deux joueurs à court en même temps : match nul", None, partie.gagnant())
        self.verifier("T4", "deux joueurs à court en même temps : cartes conservées", 2, partie.total_cartes())

    # ---------------------------------------------------------------- T5
    def test_t5_conservation_des_cartes(self):
        totaux = set()
        for graine in range(5):
            partie = Partie(graine=graine)
            totaux.add(partie.total_cartes())
            while not partie.est_terminee():
                partie.jouer_tour()
                totaux.add(partie.total_cartes())
        self.verifier("T5", "total de cartes après chaque tour (5 parties)", {52}, totaux)

    # ---------------------------------------------------------------- T6
    def test_t6_fin_de_partie_joueur_sans_cartes(self):
        partie = partie_avec_mains([carte(13)], [carte(2, "trèfle")])
        self.verifier("T6", "partie en cours avant le tour", False, partie.est_terminee())
        partie.jouer_tour()
        self.verifier("T6", "partie terminée quand un joueur n'a plus de cartes", True, partie.est_terminee())
        self.verifier("T6", "gagnant annoncé", partie.joueur1.nom, partie.gagnant().nom)

    def test_t6_fin_de_partie_limite_de_tours(self):
        partie = Partie(limite_tours=3, graine=1)
        partie.jouer()
        n1, n2 = partie.joueur1.nombre_cartes(), partie.joueur2.nombre_cartes()
        attendu = None if n1 == n2 else (partie.joueur1 if n1 > n2 else partie.joueur2)
        self.verifier("T6", "partie arrêtée à la limite de tours", 3, partie.numero_tour)
        self.verifier("T6", "gagnant = joueur avec le plus de cartes", attendu, partie.gagnant())

    # ---------------------------------------------------------------- T7
    def test_t7_partie_complete(self):
        partie = Partie(graine=42)
        partie.jouer()
        self.verifier("T7", "partie complète terminée", True, partie.est_terminee())
        self.verifier("T7", "partie complète : 52 cartes à la fin", 52, partie.total_cartes())

    def test_t7_lancement_depuis_la_console(self):
        dossier = os.path.dirname(os.path.abspath(__file__))
        processus = subprocess.run(
            [sys.executable, "main.py", "--graine", "42"],
            cwd=dossier, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        self.verifier("T7", "main.py se termine sans erreur", 0, processus.returncode)
        self.verifier("T7", "main.py annonce la fin de partie", True, "Partie terminée" in processus.stdout)


def afficher_tableau():
    """Affiche le tableau attendu / obtenu / verdict de tous les tests."""
    print("=" * 70)
    print("RÉSULTATS DES TESTS")
    print("=" * 70)
    for identifiant, description, attendu, obtenu, verdict in sorted(RESULTATS, key=lambda r: r[0]):
        print(f"{identifiant} - {description}")
        print(f"    attendu : {attendu}")
        print(f"    obtenu  : {obtenu}")
        print(f"    verdict : {verdict}")
    ok = sum(1 for r in RESULTATS if r[4] == "OK")
    print("=" * 70)
    print(f"{ok} vérifications réussies sur {len(RESULTATS)}")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestBataille)
    sortie = io.StringIO()
    resultat = unittest.TextTestRunner(stream=sortie, verbosity=0).run(suite)
    afficher_tableau()
    if not resultat.wasSuccessful():
        print(sortie.getvalue())
    sys.exit(0 if resultat.wasSuccessful() else 1)
