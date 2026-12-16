"""Interface graphique du jeu de bataille (Tkinter, fourni avec Python).

Lancer : python interface_graphique.py

- Le jeu s'ouvre en plein écran sur le menu ABD GAME.
- Échap : revenir au menu (ou quitter depuis le menu).
- F11 : activer / désactiver le plein écran.
- En jeu : fais glisser une carte de ta pioche vers l'emplacement à côté
  (ou appuie sur Espace) pour jouer un tour.

La logique du jeu reste dans la classe Partie : cette fenêtre affiche les
pioches retournées et les cartes jouées à chaque tour.
"""

import os
import tkinter as tk

from partie import Partie

DOSSIER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(DOSSIER, "logo_abd_game.png")
DOS = os.path.join(DOSSIER, "cartes", "Dos.png")

VERT_TAPIS = "#1e6b3a"
BORDEAUX = "#7d0f23"
OR = "#d4a83c"
DELAI_AUTO = 300       # millisecondes entre deux tours en mode automatique
ETAPES_ANIMATION = 15  # nombre de petits déplacements pour la carte de l'ordinateur
DELAI_ANIMATION = 20   # millisecondes entre deux déplacements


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
        """Construit le menu d'accueil : logo et boutons."""
        self.menu = tk.Frame(self.racine, bg=VERT_TAPIS)
        self.image_logo = tk.PhotoImage(file=LOGO)
        self.petit_logo = self.image_logo.subsample(4)   # pour le coin de la table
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
        """Cache la table de jeu et affiche le menu."""
        self.auto = False
        self.ecran_jeu.place_forget()
        self.menu.place(relx=0.5, rely=0.5, anchor="center")

    def lancer_partie(self):
        """Quitte le menu et démarre une nouvelle partie."""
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
        """Active ou désactive le plein écran (touche F11)."""
        self.plein_ecran = not self.plein_ecran
        self.racine.attributes("-fullscreen", self.plein_ecran)

    # ========================================================== ÉCRAN DE JEU
    def creer_ecran_jeu(self):
        """La table de jeu : un Canvas sur tout l'écran."""
        self.largeur = self.racine.winfo_screenwidth()
        self.hauteur = self.racine.winfo_screenheight()
        self.ecran_jeu = tk.Canvas(self.racine, width=self.largeur, height=self.hauteur,
                                   bg=VERT_TAPIS, highlightthickness=0)
        self.dos = tk.PhotoImage(file=DOS).subsample(self.reduction)
        self.carte_l = 500 // self.reduction    # largeur d'une carte à l'écran
        self.carte_h = 700 // self.reduction    # hauteur d'une carte à l'écran

        # Positions sur la table
        self.x_pioche = self.largeur * 0.30      # colonne des pioches
        self.x_jeu = self.largeur * 0.55         # colonne des cartes retournées
        self.y_ordi = self.hauteur * 0.27        # ligne de l'ordinateur (en haut)
        self.y_toi = self.hauteur * 0.70         # ligne du joueur (en bas)

        # Glisser-déposer : on prend une carte sur sa pioche et on la pose
        self.carte_glissee = None                # carte en train d'être déplacée
        self.animation = False                   # True pendant que l'ordinateur pose sa carte
        self.ecran_jeu.tag_bind("pioche_j1", "<ButtonPress-1>", self.prendre_carte)
        self.ecran_jeu.bind("<B1-Motion>", self.deplacer_carte)
        self.ecran_jeu.bind("<ButtonRelease-1>", self.lacher_carte)
        # Main au survol de ta pioche
        self.ecran_jeu.tag_bind("pioche_j1", "<Enter>",
                                lambda e: self.ecran_jeu.config(cursor="hand2"))
        self.ecran_jeu.tag_bind("pioche_j1", "<Leave>",
                                lambda e: self.ecran_jeu.config(cursor=""))
        # La barre Espace joue directement un tour (sans glisser)
        self.racine.bind("<space>",
                         lambda e: self.jouer_un_tour() if self.partie and not self.animation else None)

        # Boutons en bas de l'écran
        boutons = tk.Frame(self.ecran_jeu, bg=VERT_TAPIS)
        self.bouton_auto = self._bouton(boutons, "Lecture auto", self.basculer_auto, 14)
        self.bouton_auto.pack(side="left", padx=8)
        self._bouton(boutons, "Nouvelle partie", self.nouvelle_partie, 14).pack(side="left", padx=8)
        self._bouton(boutons, "Menu", self.afficher_menu, 14).pack(side="left", padx=8)
        self.boutons = boutons

    def image(self, carte):
        """Charge (une seule fois) l'image réduite d'une carte."""
        chemin = carte.chemin_image()
        if chemin not in self.images:
            self.images[chemin] = tk.PhotoImage(file=chemin).subsample(self.reduction)
        return self.images[chemin]

    def nouvelle_partie(self):
        """Crée une nouvelle partie et redessine la table."""
        self.auto = False
        self.bouton_auto.config(text="Lecture auto")
        self.partie = Partie("Toi", "Ordinateur")
        self.dernier_tour = None
        self.carte_glissee = None
        self.animation = False
        self.message = ("Fais glisser une carte de ta pioche vers l'emplacement "
                        "à côté (ou appuie sur Espace).")
        self.dessiner_table()

    # ---------------------------------------------------- glisser-déposer
    def prendre_carte(self, evenement):
        """Appui sur ta pioche : une carte face cachée se détache du deck."""
        if self.auto or self.animation or self.partie.est_terminee():
            return
        self.carte_glissee = self.ecran_jeu.create_image(
            self.x_pioche, self.y_toi, image=self.dos)
        # écart entre la souris et le centre de la carte, pour qu'elle ne « saute » pas
        self.ecart = (evenement.x - self.x_pioche, evenement.y - self.y_toi)

    def deplacer_carte(self, evenement):
        """La carte suit la souris."""
        if self.carte_glissee is None:
            return
        self.ecran_jeu.coords(self.carte_glissee,
                              evenement.x - self.ecart[0], evenement.y - self.ecart[1])

    def lacher_carte(self, evenement):
        """On lâche la carte : posée sur l'emplacement = on joue, sinon elle revient."""
        if self.carte_glissee is None:
            return
        x, y = evenement.x - self.ecart[0], evenement.y - self.ecart[1]
        carte = self.carte_glissee
        self.carte_glissee = None
        bien_posee = (abs(x - self.x_jeu) < self.carte_l * 0.6
                      and abs(y - self.y_toi) < self.carte_h * 0.6)
        if bien_posee:
            # Ta carte se cale sur l'emplacement, puis l'ordinateur pose la sienne
            self.ecran_jeu.coords(carte, self.x_jeu, self.y_toi)
            self.animer_ordinateur()
        else:
            self.ecran_jeu.delete(carte)
            self.message = "Pose ta carte sur l'emplacement à côté de ta pioche."
            self.dessiner_table()

    # ------------------------------------------- animation de l'ordinateur
    def animer_ordinateur(self):
        """L'ordinateur fait glisser sa carte de sa pioche vers son emplacement."""
        self.animation = True
        carte = self.ecran_jeu.create_image(self.x_pioche, self.y_ordi, image=self.dos)
        # distance à parcourir à chaque petite étape
        pas_x = (self.x_jeu - self.x_pioche) / ETAPES_ANIMATION
        self.deplacer_petit_a_petit(carte, pas_x, ETAPES_ANIMATION)

    def deplacer_petit_a_petit(self, carte, pas_x, etapes_restantes):
        """Avance la carte d'un petit pas, puis recommence un peu plus tard."""
        if etapes_restantes > 0:
            self.ecran_jeu.move(carte, pas_x, 0)
            self.racine.after(DELAI_ANIMATION, self.deplacer_petit_a_petit,
                              carte, pas_x, etapes_restantes - 1)
        else:
            # Arrivée : les deux cartes se retournent et le tour est joué
            self.animation = False
            self.jouer_un_tour()

    # ------------------------------------------------------------- dessin
    def dessiner_table(self):
        """Redessine toute la table : les deux pioches, les cartes jouées, le message."""
        c = self.ecran_jeu
        c.delete("all")
        x_pioche, x_jeu = self.x_pioche, self.x_jeu
        y_ordi, y_toi = self.y_ordi, self.y_toi

        j1, j2 = self.partie.joueur1, self.partie.joueur2
        self.dessiner_pioche(x_pioche, y_ordi, j2, "pioche_j2")
        self.dessiner_pioche(x_pioche, y_toi, j1, "pioche_j1")

        # Cartes retournées au dernier tour (ou emplacements vides)
        tour = self.dernier_tour
        for y, carte in ((y_ordi, tour.carte_joueur2 if tour else None),
                         (y_toi, tour.carte_joueur1 if tour else None)):
            if carte is None:
                self.emplacement_vide(x_jeu, y)
            else:
                c.create_image(x_jeu, y, image=self.image(carte))

        # Noms des joueurs
        police = ("Arial", 20, "bold")
        c.create_text(x_jeu + self.carte_l, y_ordi, text=j2.nom, fill="white",
                      font=police, anchor="w")
        c.create_text(x_jeu + self.carte_l, y_toi, text=j1.nom, fill=OR,
                      font=police, anchor="w")

        # Message au centre de la table
        c.create_text(self.largeur / 2, self.hauteur * 0.485, text=self.message,
                      fill="white", font=("Arial", 18, "bold"))

        # Petit logo en haut à gauche + boutons en bas
        c.create_image(20, 20, image=self.petit_logo, anchor="nw")
        c.create_window(self.largeur / 2, self.hauteur - 40, window=self.boutons)

    def dessiner_pioche(self, x, y, joueur, tag):
        """Dessine le deck retourné d'un joueur : une pile de dos de cartes."""
        n = joueur.nombre_cartes()
        if n == 0:
            self.emplacement_vide(x, y)
        else:
            epaisseur = min(8, (n + 3) // 4)     # plus il y a de cartes, plus la pile est haute
            for i in range(epaisseur):
                self.ecran_jeu.create_image(x - 2 * i, y - 2 * i, image=self.dos, tags=tag)
        self.ecran_jeu.create_text(x, y + self.carte_h / 2 + 22, text=f"{n} cartes",
                                   fill="white", font=("Arial", 16, "bold"))

    def emplacement_vide(self, x, y):
        """Rectangle en pointillés là où il n'y a pas de carte."""
        l, h = self.carte_l / 2, self.carte_h / 2
        self.ecran_jeu.create_rectangle(x - l, y - h, x + l, y + h, outline="white",
                                        dash=(6, 4), width=2)

    # ------------------------------------------------------------- tours
    def jouer_un_tour(self):
        """Les deux joueurs retournent la carte du dessus de leur pioche."""
        if not self.ecran_jeu.winfo_ismapped() or self.partie.est_terminee():
            return
        resultat = self.partie.jouer_tour()
        self.dernier_tour = resultat

        texte = f"Tour {resultat.numero} : "
        if resultat.nb_batailles:
            texte += f"BATAILLE x{resultat.nb_batailles} ! "
        if resultat.gagnant is None:
            texte += "égalité parfaite."
        else:
            texte += f"{resultat.gagnant.nom} gagne {resultat.nb_cartes_gagnees} cartes."
        self.message = texte

        if self.partie.est_terminee():
            self.afficher_fin()
        self.dessiner_table()

    def afficher_fin(self):
        """Prépare le message de fin et arrête la lecture automatique."""
        self.auto = False
        self.bouton_auto.config(text="Lecture auto")
        gagnant = self.partie.gagnant()
        if gagnant is None:
            fin = "Match nul !"
        elif gagnant is self.partie.joueur1:
            fin = "BRAVO, tu as gagné !"
        else:
            fin = "L'ordinateur a gagné..."
        self.message = f"Fin après {self.partie.numero_tour} tours. {fin}"

    def basculer_auto(self):
        """Démarre ou arrête la lecture automatique des tours."""
        if self.partie.est_terminee():
            return
        self.auto = not self.auto
        self.bouton_auto.config(text="Pause" if self.auto else "Lecture auto")
        if self.auto:
            self.tour_auto()

    def tour_auto(self):
        """Joue un tour puis se reprogramme tant que la lecture auto est active."""
        if self.auto and not self.partie.est_terminee():
            self.jouer_un_tour()
            self.racine.after(DELAI_AUTO, self.tour_auto)


if __name__ == "__main__":
    fenetre = tk.Tk()
    FenetreBataille(fenetre)
    fenetre.mainloop()
