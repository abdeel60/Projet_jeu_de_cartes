"""Classe Paquet : le jeu de 52 cartes."""

import random

from carte import COULEURS, Carte


class Paquet:
    """Un paquet de 52 cartes différentes (4 couleurs x 13 valeurs)."""

    def __init__(self):
        self._cartes = []
        self.generer()

    def generer(self):
        """(Re)crée les 52 cartes, dans l'ordre : couleur par couleur."""
        self._cartes = [
            Carte(couleur, valeur)
            for couleur in COULEURS
            for valeur in range(1, 14)
        ]

    def melanger(self, generateur=None):
        """Mélange le paquet.

        `generateur` peut être un objet random.Random(graine) pour obtenir un
        mélange reproductible (utile pour les tests).
        """
        (generateur or random).shuffle(self._cartes)

    def distribuer(self, joueur1, joueur2):
        """Distribue toutes les cartes une par une, en alternant les joueurs.

        Avec 52 cartes, chaque joueur en reçoit 26. Le paquet est vide ensuite.
        """
        destinataire = joueur1
        while self._cartes:
            destinataire.ramasser([self._cartes.pop()])
            destinataire = joueur2 if destinataire is joueur1 else joueur1

    def taille(self):
        """Renvoie le nombre de cartes encore dans le paquet."""
        return len(self._cartes)

    @property
    def cartes(self):
        """Copie de la liste des cartes (le paquet ne peut pas être modifié de l'extérieur)."""
        return list(self._cartes)
