"""Mini-projet : jeu de la bataille (programmation orientée objet)."""

import random


class Carte:
    """Une carte à jouer, définie par une couleur et une valeur (1 à 13)."""

    COULEURS = ["cœur", "carreau", "trèfle", "pique"]
    NOMS_VALEURS = {1: "As", 11: "Valet", 12: "Dame", 13: "Roi"}

    def __init__(self, couleur, valeur):
        if couleur not in Carte.COULEURS:
            raise ValueError(f"Couleur invalide : {couleur}")
        if not 1 <= valeur <= 13:
            raise ValueError(f"Valeur invalide : {valeur}")
        self.couleur = couleur
        self.valeur = valeur

    def get_couleur(self):
        return self.couleur

    def get_valeur(self):
        return self.valeur

    def est_plus_forte_que(self, autre):
        """Renvoie True si cette carte bat l'autre carte."""
        return self.valeur > autre.valeur

    def est_egale_a(self, autre):
        """Renvoie True si les deux cartes ont la même valeur (bataille)."""
        return self.valeur == autre.valeur

    def __str__(self):
        nom = Carte.NOMS_VALEURS.get(self.valeur, str(self.valeur))
        return f"{nom} de {self.couleur}"

    def __repr__(self):
        return f"Carte('{self.couleur}', {self.valeur})"


class Paquet:
    """Un paquet de cartes."""

    def __init__(self):
        self.cartes = []

    def generer(self):
        """Remplit le paquet avec les 52 cartes différentes."""
        self.cartes = [Carte(couleur, valeur)
                       for couleur in Carte.COULEURS
                       for valeur in range(1, 14)]

    def melanger(self):
        random.shuffle(self.cartes)

    def distribuer(self, joueur1, joueur2):
        """Distribue les cartes une par une, alternativement aux deux joueurs."""
        for i, carte in enumerate(self.cartes):
            if i % 2 == 0:
                joueur1.recevoir_carte(carte)
            else:
                joueur2.recevoir_carte(carte)
        self.cartes = []

    def taille(self):
        return len(self.cartes)


class Joueur:
    """Un joueur possédant une main (pile de cartes)."""

    def __init__(self, nom):
        self.nom = nom
        self.main = []  # la première carte de la liste est le dessus de la pile

    def recevoir_carte(self, carte):
        """Ajoute une carte sous la pile du joueur."""
        self.main.append(carte)

    def recevoir_cartes(self, cartes):
        """Ajoute plusieurs cartes sous la pile du joueur (cartes gagnées)."""
        self.main.extend(cartes)

    def jouer_carte(self):
        """Retire et renvoie la carte du dessus de la pile."""
        return self.main.pop(0)

    def nombre_cartes(self):
        return len(self.main)

    def a_des_cartes(self):
        return len(self.main) > 0

    def __str__(self):
        return f"{self.nom} ({self.nombre_cartes()} cartes)"


class Bataille:
    """Gère le déroulement d'une partie de bataille entre deux joueurs."""

    def __init__(self, nom_joueur1, nom_joueur2, max_tours=1000):
        self.joueur1 = Joueur(nom_joueur1)
        self.joueur2 = Joueur(nom_joueur2)
        self.paquet = Paquet()
        self.numero_tour = 0
        self.max_tours = max_tours  # évite une partie infinie

    def preparer(self):
        """Génère, mélange et distribue le paquet."""
        self.paquet.generer()
        self.paquet.melanger()
        self.paquet.distribuer(self.joueur1, self.joueur2)

    def jouer_tour(self):
        """Joue un tour et renvoie le joueur gagnant (à compléter, étape suivante)."""
        pass

    def partie_terminee(self):
        """La partie est finie quand un joueur n'a plus de cartes."""
        return not self.joueur1.a_des_cartes() or not self.joueur2.a_des_cartes()

    def gagnant(self):
        """Renvoie le joueur gagnant (à compléter, étape suivante)."""
        pass

    def lancer(self):
        """Enchaîne les tours jusqu'à la fin de la partie (à compléter, étape suivante)."""
        pass


if __name__ == "__main__":
    # Petit essai des classes
    partie = Bataille("Alice", "Bob")
    partie.preparer()
    print(partie.joueur1)
    print(partie.joueur2)
    print("Première carte d'Alice :", partie.joueur1.main[0])
