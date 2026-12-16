"""Classe Joueur : un joueur et sa pile de cartes."""

from collections import deque


class Joueur:
    """Un joueur, avec sa main gérée comme une file.

    On joue la carte du dessus (début de la file) et on ajoute les cartes
    gagnées sous la pile (fin de la file).
    """

    def __init__(self, nom):
        self._nom = nom
        self._main = deque()

    @property
    def nom(self):
        return self._nom

    @property
    def main(self):
        """Copie de la main, de la carte du dessus à la carte du dessous."""
        return tuple(self._main)

    def jouer_carte(self):
        """Retire et renvoie la carte du dessus de la pile."""
        if not self._main:
            raise IndexError(f"{self._nom} n'a plus de cartes à jouer.")
        return self._main.popleft()

    def ramasser(self, cartes):
        """Ajoute des cartes sous la pile du joueur."""
        self._main.extend(cartes)

    def vider_main(self):
        """Retire toutes les cartes de la main et les renvoie (utile pour les tests)."""
        cartes = list(self._main)
        self._main.clear()
        return cartes

    def a_des_cartes(self):
        """Renvoie True s'il reste au moins une carte au joueur."""
        return len(self._main) > 0

    def nombre_cartes(self):
        """Renvoie le nombre de cartes dans la pile du joueur."""
        return len(self._main)

    def __str__(self):
        return f"{self._nom} ({len(self._main)} cartes)"
