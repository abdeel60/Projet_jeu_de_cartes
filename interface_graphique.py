"""Interface graphique du jeu de bataille (Tkinter, fourni avec Python).

Lancer : python interface_graphique.py

La logique du jeu reste dans la classe Partie : cette fenêtre se contente
d'afficher les cartes jouées à chaque tour.
"""

import tkinter as tk

from partie import Partie

REDUCTION = 3          # les images font 500x700 : on les divise par 3 pour l'écran
VERT_TAPIS = "#1e6b3a"
DELAI_AUTO = 300       # millisecondes entre deux tours en mode automatique


class FenetreBataille:
    """La fenêtre du jeu : deux cartes, les scores et des boutons."""

    def __init__(self, racine):
        self.racine = racine
        self.racine.title("Jeu de la bataille")
        self.racine.configure(bg=VERT_TAPIS)
        self.images = {}        # cache des images déjà chargées
        self.auto = False       # True quand la partie se joue toute seule
        self.partie = None

        # --- noms des joueurs + nombre de cartes
        self.label_j1 = self._label("", 14)
        self.label_j2 = self._label("", 14)
        self.label_j1.grid(row=0, column=0, padx=20, pady=(15, 5))
        self.label_j2.grid(row=0, column=1, padx=20, pady=(15, 5))

        # --- emplacements des deux cartes jouées
        self.carte_j1 = tk.Label(racine, bg=VERT_TAPIS)
        self.carte_j2 = tk.Label(racine, bg=VERT_TAPIS)
        self.carte_j1.grid(row=1, column=0, padx=20)
        self.carte_j2.grid(row=1, column=1, padx=20)

        # --- message du tour (qui gagne, bataille...)
        self.message = self._label("", 13)
        self.message.grid(row=2, column=0, columnspan=2, pady=10)

        # --- boutons
        boutons = tk.Frame(racine, bg=VERT_TAPIS)
        boutons.grid(row=3, column=0, columnspan=2, pady=(0, 15))
        self.bouton_tour = tk.Button(boutons, text="Jouer un tour", width=14,
                                     command=self.jouer_un_tour)
        self.bouton_auto = tk.Button(boutons, text="Lecture auto", width=14,
                                     command=self.basculer_auto)
        bouton_nouvelle = tk.Button(boutons, text="Nouvelle partie", width=14,
                                    command=self.nouvelle_partie)
        self.bouton_tour.pack(side="left", padx=5)
        self.bouton_auto.pack(side="left", padx=5)
        bouton_nouvelle.pack(side="left", padx=5)

        self.nouvelle_partie()

    def _label(self, texte, taille):
        return tk.Label(self.racine, text=texte, bg=VERT_TAPIS, fg="white",
                        font=("Arial", taille, "bold"))

    def image(self, carte):
        """Charge (une seule fois) l'image réduite d'une carte."""
        chemin = carte.chemin_image()
        if chemin not in self.images:
            self.images[chemin] = tk.PhotoImage(file=chemin).subsample(REDUCTION)
        return self.images[chemin]

    def nouvelle_partie(self):
        self.auto = False
        self.bouton_auto.config(text="Lecture auto")
        self.partie = Partie("Joueur 1", "Joueur 2")
        self.carte_j1.config(image="", text="?", fg="white", font=("Arial", 40),
                             width=8, height=4)
        self.carte_j2.config(image="", text="?", fg="white", font=("Arial", 40),
                             width=8, height=4)
        self.bouton_tour.config(state="normal")
        self.message.config(text="Clique sur « Jouer un tour » pour commencer.")
        self.mettre_a_jour_scores()

    def mettre_a_jour_scores(self):
        j1, j2 = self.partie.joueur1, self.partie.joueur2
        self.label_j1.config(text=f"{j1.nom} : {j1.nombre_cartes()} cartes")
        self.label_j2.config(text=f"{j2.nom} : {j2.nombre_cartes()} cartes")

    def jouer_un_tour(self):
        if self.partie.est_terminee():
            return
        resultat = self.partie.jouer_tour()

        # Affiche les deux premières cartes posées pendant ce tour
        for emplacement, carte in ((self.carte_j1, resultat.carte_joueur1),
                                   (self.carte_j2, resultat.carte_joueur2)):
            emplacement.config(image=self.image(carte), text="", width=0, height=0)

        texte = f"Tour {resultat.numero} : "
        if resultat.nb_batailles:
            texte += f"BATAILLE x{resultat.nb_batailles} ! "
        if resultat.gagnant is None:
            texte += "égalité parfaite."
        else:
            texte += f"{resultat.gagnant.nom} gagne {resultat.nb_cartes_gagnees} cartes."
        self.message.config(text=texte)
        self.mettre_a_jour_scores()

        if self.partie.est_terminee():
            self.afficher_fin()

    def afficher_fin(self):
        self.auto = False
        self.bouton_auto.config(text="Lecture auto")
        self.bouton_tour.config(state="disabled")
        gagnant = self.partie.gagnant()
        fin = "Match nul !" if gagnant is None else f"{gagnant.nom} remporte la partie !"
        self.message.config(text=f"Fin après {self.partie.numero_tour} tours. {fin}")

    def basculer_auto(self):
        """Démarre ou arrête la lecture automatique des tours."""
        if self.partie.est_terminee():
            return
        self.auto = not self.auto
        self.bouton_auto.config(text="Pause" if self.auto else "Lecture auto")
        if self.auto:
            self.tour_auto()

    def tour_auto(self):
        if self.auto and not self.partie.est_terminee():
            self.jouer_un_tour()
            self.racine.after(DELAI_AUTO, self.tour_auto)


if __name__ == "__main__":
    fenetre = tk.Tk()
    FenetreBataille(fenetre)
    fenetre.mainloop()
