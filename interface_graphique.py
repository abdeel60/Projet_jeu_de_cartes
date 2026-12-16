"""Interface graphique du jeu de bataille (Tkinter, fourni avec Python).

Lancer : python interface_graphique.py

- Le jeu s'ouvre en plein écran sur le menu ABD GAME.
- Échap : revenir au menu (ou quitter depuis le menu).
- F11 : activer / désactiver le plein écran.

La logique du jeu reste dans la classe Partie : cette fenêtre se contente
d'afficher les cartes jouées à chaque tour.
"""

import os
import tkinter as tk

from partie import Partie

DOSSIER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(DOSSIER, "logo_abd_game.png")

VERT_TAPIS = "#1e6b3a"
BORDEAUX = "#7d0f23"
OR = "#d4a83c"
DELAI_AUTO = 300       # millisecondes entre deux tours en mode automatique


class FenetreBataille:
    """La fenêtre du jeu : un menu d'accueil puis l'écran de jeu."""

    def __init__(self, racine):
        self.racine = racine
        self.racine.title("ABD GAME - Jeu de la bataille")
        self.racine.configure(bg=VERT_TAPIS)

        # Plein écran dès le lancement
        self.plein_ecran = True
        self.racine.attributes("-fullscreen", True)
        self.racine.bind("<F11>", self.basculer_plein_ecran)
        self.racine.bind("<Escape>", self.touche_echap)

        # Les images 500x700 sont réduites selon la hauteur de l'écran
        self.reduction = 2 if self.racine.winfo_screenheight() >= 1000 else 3

        self.images = {}        # cache des images déjà chargées
        self.auto = False       # True quand la partie se joue toute seule
        self.partie = None

        self.creer_menu()
        self.creer_ecran_jeu()
        self.afficher_menu()

    # ================================================================ MENU
    def creer_menu(self):
        self.menu = tk.Frame(self.racine, bg=VERT_TAPIS)
        self.image_logo = tk.PhotoImage(file=LOGO)
        tk.Label(self.menu, image=self.image_logo, bg=VERT_TAPIS).pack(pady=(0, 30))
        self._bouton(self.menu, "Lancer une partie", self.lancer_partie).pack(pady=10)
        self._bouton(self.menu, "Quitter", self.racine.destroy).pack(pady=10)
        tk.Label(self.menu, text="Échap : menu / quitter     F11 : plein écran",
                 bg=VERT_TAPIS, fg="white", font=("Arial", 11)).pack(pady=(30, 0))

    def _bouton(self, parent, texte, action, largeur=20):
        """Bouton aux couleurs ABD GAME."""
        return tk.Button(parent, text=texte, command=action, width=largeur,
                         font=("Arial", 16, "bold"), bg=BORDEAUX, fg=OR,
                         activebackground=OR, activeforeground=BORDEAUX,
                         relief="flat", cursor="hand2")

    def afficher_menu(self):
        self.auto = False
        self.ecran_jeu.place_forget()
        self.menu.place(relx=0.5, rely=0.5, anchor="center")

    def lancer_partie(self):
        self.menu.place_forget()
        self.ecran_jeu.place(relx=0.5, rely=0.5, anchor="center")
        self.nouvelle_partie()

    def touche_echap(self, _evenement=None):
        """Échap : retour au menu pendant une partie, sinon on quitte."""
        if self.menu.winfo_ismapped():
            self.racine.destroy()
        else:
            self.afficher_menu()

    def basculer_plein_ecran(self, _evenement=None):
        self.plein_ecran = not self.plein_ecran
        self.racine.attributes("-fullscreen", self.plein_ecran)

    # ========================================================== ÉCRAN DE JEU
    def creer_ecran_jeu(self):
        self.ecran_jeu = tk.Frame(self.racine, bg=VERT_TAPIS)
        jeu = self.ecran_jeu

        # --- noms des joueurs + nombre de cartes
        self.label_j1 = self._label(jeu, "", 18)
        self.label_j2 = self._label(jeu, "", 18)
        self.label_j1.grid(row=0, column=0, padx=40, pady=(0, 10))
        self.label_j2.grid(row=0, column=1, padx=40, pady=(0, 10))

        # --- emplacements des deux cartes jouées
        self.carte_j1 = tk.Label(jeu, bg=VERT_TAPIS)
        self.carte_j2 = tk.Label(jeu, bg=VERT_TAPIS)
        self.carte_j1.grid(row=1, column=0, padx=40)
        self.carte_j2.grid(row=1, column=1, padx=40)

        # --- message du tour (qui gagne, bataille...)
        self.message = self._label(jeu, "", 16)
        self.message.grid(row=2, column=0, columnspan=2, pady=20)

        # --- boutons
        boutons = tk.Frame(jeu, bg=VERT_TAPIS)
        boutons.grid(row=3, column=0, columnspan=2)
        self.bouton_tour = self._bouton(boutons, "Jouer un tour", self.jouer_un_tour, 14)
        self.bouton_auto = self._bouton(boutons, "Lecture auto", self.basculer_auto, 14)
        self.bouton_tour.pack(side="left", padx=8)
        self.bouton_auto.pack(side="left", padx=8)
        self._bouton(boutons, "Nouvelle partie", self.nouvelle_partie, 14).pack(side="left", padx=8)
        self._bouton(boutons, "Menu", self.afficher_menu, 14).pack(side="left", padx=8)

    def _label(self, parent, texte, taille):
        return tk.Label(parent, text=texte, bg=VERT_TAPIS, fg="white",
                        font=("Arial", taille, "bold"))

    def image(self, carte):
        """Charge (une seule fois) l'image réduite d'une carte."""
        chemin = carte.chemin_image()
        if chemin not in self.images:
            self.images[chemin] = tk.PhotoImage(file=chemin).subsample(self.reduction)
        return self.images[chemin]

    def nouvelle_partie(self):
        self.auto = False
        self.bouton_auto.config(text="Lecture auto")
        self.partie = Partie("Joueur 1", "Joueur 2")
        for emplacement in (self.carte_j1, self.carte_j2):
            emplacement.config(image="", text="?", fg="white", font=("Arial", 40),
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
