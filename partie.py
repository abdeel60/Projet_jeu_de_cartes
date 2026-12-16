"""Classe Partie : le déroulement d'une partie de bataille entre deux joueurs."""

import random
from dataclasses import dataclass
from typing import Optional

from joueur import Joueur
from paquet import Paquet


@dataclass
class ResultatTour:
    """Ce qui s'est passé pendant un tour (la classe Partie ne fait aucun affichage)."""

    numero: int
    carte_joueur1: object      # première carte posée par le joueur 1
    carte_joueur2: object      # première carte posée par le joueur 2
    nb_batailles: int          # nombre d'égalités successives pendant ce tour
    gagnant: Optional[Joueur]  # None si égalité parfaite (les deux joueurs à court de cartes)
    nb_cartes_gagnees: int     # cartes ramassées par le gagnant
    forfait: bool              # True si un joueur n'a pas pu continuer une bataille


class Partie:
    """Une partie de bataille.

    Règles retenues (voir le cahier des charges) :
    - la carte la plus forte gagne le tour, l'as est la plus forte ;
    - en cas d'égalité, bataille : chaque joueur pose une carte face cachée puis
      une carte face visible, et on recommence si elles sont encore égales ;
    - un joueur qui n'a qu'une carte pendant une bataille la joue face visible,
      s'il n'en a aucune il perd la partie ;
    - les cartes gagnées retournent sous la pile du gagnant dans un ordre aléatoire ;
    - la partie s'arrête quand un joueur n'a plus de cartes, ou après
      `limite_tours` tours (le joueur avec le plus de cartes gagne).
    """

    LIMITE_PAR_DEFAUT = 1000

    def __init__(self, nom_joueur1="Joueur 1", nom_joueur2="Joueur 2",
                 limite_tours=LIMITE_PAR_DEFAUT, graine=None):
        self._rng = random.Random(graine)
        self._joueur1 = Joueur(nom_joueur1)
        self._joueur2 = Joueur(nom_joueur2)
        self._limite_tours = limite_tours
        self._paquet = Paquet()
        self._numero_tour = 0
        self._forfait = None   # joueur qui n'a pas pu continuer une bataille
        self._nulle = False    # égalité parfaite
        self.preparer()

    # ------------------------------------------------------------------ accès
    @property
    def joueur1(self):
        return self._joueur1

    @property
    def joueur2(self):
        return self._joueur2

    @property
    def numero_tour(self):
        return self._numero_tour

    @property
    def limite_tours(self):
        return self._limite_tours

    def total_cartes(self):
        """Nombre de cartes détenues par les deux joueurs (52 entre deux tours)."""
        return self._joueur1.nombre_cartes() + self._joueur2.nombre_cartes()

    # ------------------------------------------------------------ préparation
    def preparer(self):
        """Crée un paquet neuf, le mélange et le distribue aux deux joueurs."""
        self._joueur1.vider_main()
        self._joueur2.vider_main()
        self._numero_tour = 0
        self._forfait = None
        self._nulle = False
        self._paquet = Paquet()
        self._paquet.melanger(self._rng)
        self._paquet.distribuer(self._joueur1, self._joueur2)

    # ------------------------------------------------------------------ tours
    def jouer_tour(self):
        """Joue un tour complet (bataille comprise) et renvoie un ResultatTour."""
        if self.est_terminee():
            raise RuntimeError("La partie est terminée.")

        self._numero_tour += 1
        j1, j2 = self._joueur1, self._joueur2
        carte1, carte2 = j1.jouer_carte(), j2.jouer_carte()
        premiere1, premiere2 = carte1, carte2
        en_jeu = [carte1, carte2]
        batailles = 0

        while carte1.comparer(carte2) == 0:
            batailles += 1
            manque1, manque2 = not j1.a_des_cartes(), not j2.a_des_cartes()
            if manque1 and manque2:
                # Les deux joueurs sont à court en même temps : partie nulle.
                self._nulle = True
                self._rendre_cartes(en_jeu)
                return ResultatTour(self._numero_tour, premiere1, premiere2,
                                    batailles, None, 0, True)
            if manque1 or manque2:
                perdant = j1 if manque1 else j2
                gagnant = j2 if manque1 else j1
                self._forfait = perdant
                gagnant.ramasser(en_jeu)
                return ResultatTour(self._numero_tour, premiere1, premiere2,
                                    batailles, gagnant, len(en_jeu), True)
            carte1 = self._poser_bataille(j1, en_jeu)
            carte2 = self._poser_bataille(j2, en_jeu)

        gagnant = j1 if carte1.comparer(carte2) > 0 else j2
        nb_cartes = len(en_jeu)
        self._rng.shuffle(en_jeu)
        gagnant.ramasser(en_jeu)
        return ResultatTour(self._numero_tour, premiere1, premiere2,
                            batailles, gagnant, nb_cartes, False)

    @staticmethod
    def _poser_bataille(joueur, en_jeu):
        """Pose une carte face cachée (si possible) puis une carte face visible.

        Avec une seule carte, elle est jouée face visible. Renvoie la carte visible.
        """
        if joueur.nombre_cartes() >= 2:
            en_jeu.append(joueur.jouer_carte())  # face cachée
        visible = joueur.jouer_carte()
        en_jeu.append(visible)
        return visible

    def _rendre_cartes(self, cartes):
        """Redistribue des cartes en jeu une par une (cas de la partie nulle)."""
        for i, carte in enumerate(cartes):
            (self._joueur1 if i % 2 == 0 else self._joueur2).ramasser([carte])

    # ------------------------------------------------------------ fin de partie
    def limite_atteinte(self):
        """Renvoie True si le nombre maximal de tours est atteint."""
        return self._numero_tour >= self._limite_tours

    def est_terminee(self):
        """Renvoie True si la partie est finie (plus de cartes, forfait, nulle ou limite)."""
        return (self._nulle
                or self._forfait is not None
                or not self._joueur1.a_des_cartes()
                or not self._joueur2.a_des_cartes()
                or self.limite_atteinte())

    def gagnant(self):
        """Renvoie le gagnant de la partie, ou None (partie en cours ou match nul)."""
        if not self.est_terminee() or self._nulle:
            return None
        if self._forfait is not None:
            return self._joueur2 if self._forfait is self._joueur1 else self._joueur1
        if not self._joueur1.a_des_cartes():
            return self._joueur2
        if not self._joueur2.a_des_cartes():
            return self._joueur1
        # Limite de tours atteinte : le joueur avec le plus de cartes gagne.
        n1, n2 = self._joueur1.nombre_cartes(), self._joueur2.nombre_cartes()
        if n1 == n2:
            return None
        return self._joueur1 if n1 > n2 else self._joueur2

    def jouer(self, apres_chaque_tour=None):
        """Enchaîne les tours jusqu'à la fin et renvoie le gagnant (ou None).

        `apres_chaque_tour` est une fonction appelée avec le ResultatTour de
        chaque tour : c'est par là que l'interface peut afficher la partie.
        """
        while not self.est_terminee():
            resultat = self.jouer_tour()
            if apres_chaque_tour is not None:
                apres_chaque_tour(resultat)
        return self.gagnant()
