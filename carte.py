"""Classe Carte : une carte à jouer (couleur + valeur de 1 à 13)."""

import os

COULEURS = ("cœur", "carreau", "trèfle", "pique")

NOMS_VALEURS = {1: "As", 11: "Valet", 12: "Dame", 13: "Roi"}

# Nom de la couleur dans le nom des fichiers images (sans accent)
COULEURS_FICHIER = {"cœur": "Coeur", "carreau": "Carreau", "trèfle": "Trefle", "pique": "Pique"}

# Dossier qui contient les 52 images (à côté de ce fichier)
DOSSIER_IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cartes")


class Carte:
    """Une carte du jeu, définie par sa couleur et sa valeur.

    La valeur va de 1 à 13. Pour la bataille, l'as (1) est la carte la plus
    forte : sa force est donc 14. La couleur ne départage jamais deux cartes.
    """

    def __init__(self, couleur, valeur):
        if couleur not in COULEURS:
            raise ValueError(f"Couleur inconnue : {couleur!r}")
        if not isinstance(valeur, int) or not 1 <= valeur <= 13:
            raise ValueError(f"La valeur doit être un entier de 1 à 13, pas {valeur!r}")
        self._couleur = couleur
        self._valeur = valeur

    @property
    def couleur(self):
        return self._couleur

    @property
    def valeur(self):
        return self._valeur

    @property
    def force(self):
        """Force de la carte dans le jeu : l'as est la plus forte."""
        return 14 if self._valeur == 1 else self._valeur

    def comparer(self, autre):
        """Compare la force de deux cartes.

        Renvoie 1 si cette carte est plus forte, -1 si elle est plus faible,
        0 si les deux ont la même force (égalité, donc bataille).
        """
        if self.force > autre.force:
            return 1
        if self.force < autre.force:
            return -1
        return 0

    def nom_image(self):
        """Nom du fichier image de la carte, par exemple « Dame de Coeur.png »."""
        nom = NOMS_VALEURS.get(self._valeur, str(self._valeur))
        return f"{nom} de {COULEURS_FICHIER[self._couleur]}.png"

    def chemin_image(self):
        """Chemin complet vers l'image de la carte (dans le dossier cartes/)."""
        return os.path.join(DOSSIER_IMAGES, self.nom_image())

    def __eq__(self, autre):
        if not isinstance(autre, Carte):
            return NotImplemented
        return self._couleur == autre._couleur and self._valeur == autre._valeur

    def __hash__(self):
        return hash((self._couleur, self._valeur))

    def __str__(self):
        nom = NOMS_VALEURS.get(self._valeur, str(self._valeur))
        return f"{nom} de {self._couleur}"

    def __repr__(self):
        return f"Carte({self._couleur!r}, {self._valeur})"
