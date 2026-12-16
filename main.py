"""Interface console du jeu de bataille.

Lancer une partie :            python main.py
Partie pas à pas (Entrée) :    python main.py --pas-a-pas
Partie reproductible :         python main.py --graine 42
Changer la limite de tours :   python main.py --limite 500
"""

import argparse
import sys

from partie import Partie


def lire_arguments():
    """Lit les options de la ligne de commande (--graine, --limite, --pas-a-pas)."""
    parseur = argparse.ArgumentParser(description="Jeu de bataille (52 cartes, 2 joueurs)")
    parseur.add_argument("--graine", type=int, default=None,
                         help="graine du mélange, pour rejouer exactement la même partie")
    parseur.add_argument("--limite", type=int, default=Partie.LIMITE_PAR_DEFAUT,
                         help="nombre maximal de tours (défaut : %(default)s)")
    parseur.add_argument("--pas-a-pas", action="store_true",
                         help="attend la touche Entrée entre chaque tour")
    return parseur.parse_args()


def demander_nom(defaut):
    """Demande un nom au joueur (Entrée pour garder le nom par défaut)."""
    if not sys.stdin.isatty():
        return defaut
    nom = input(f"Nom du joueur (Entrée pour « {defaut} ») : ").strip()
    return nom or defaut


def decrire_tour(partie, resultat):
    """Construit la ligne affichée pour un tour."""
    j1, j2 = partie.joueur1, partie.joueur2
    ligne = (f"Tour {resultat.numero:>4} : {resultat.carte_joueur1} ({j1.nom}) "
             f"contre {resultat.carte_joueur2} ({j2.nom})")
    if resultat.nb_batailles:
        ligne += f"  >>> BATAILLE x{resultat.nb_batailles}"
    if resultat.gagnant is None:
        ligne += "  -> égalité parfaite, plus aucune carte"
    else:
        ligne += f"  -> {resultat.gagnant.nom} gagne {resultat.nb_cartes_gagnees} cartes"
    if resultat.forfait and resultat.gagnant is not None:
        ligne += " (l'adversaire n'a plus de cartes)"
    ligne += f"   [{j1.nom} : {j1.nombre_cartes()} | {j2.nom} : {j2.nombre_cartes()}]"
    return ligne


def afficher_fin(partie):
    """Affiche le bilan de fin de partie et le gagnant."""
    gagnant = partie.gagnant()
    print()
    print("=" * 60)
    print(f"Partie terminée après {partie.numero_tour} tours.")
    if partie.limite_atteinte() and gagnant is not None \
            and partie.joueur1.a_des_cartes() and partie.joueur2.a_des_cartes():
        print(f"Limite de {partie.limite_tours} tours atteinte : "
              "le joueur qui a le plus de cartes gagne.")
    if gagnant is None:
        print("Match nul !")
    else:
        print(f"Le gagnant est {gagnant.nom} avec {gagnant.nombre_cartes()} cartes sur "
              f"{partie.total_cartes()}.")
    print("=" * 60)


def main():
    """Point d'entrée : demande les noms, crée la partie et l'affiche tour par tour."""
    arguments = lire_arguments()
    nom1 = demander_nom("Joueur 1")
    nom2 = demander_nom("Joueur 2") if nom1 != "Joueur 2" else "Joueur 1"
    partie = Partie(nom1, nom2, limite_tours=arguments.limite, graine=arguments.graine)

    print("=" * 60)
    print(f"BATAILLE : {nom1} contre {nom2}")
    print(f"Chaque joueur reçoit {partie.joueur1.nombre_cartes()} cartes.")
    print("=" * 60)

    def afficher(resultat):
        """Affiche un tour (et attend Entrée en mode pas à pas)."""
        print(decrire_tour(partie, resultat))
        if arguments.pas_a_pas and not partie.est_terminee():
            input()

    partie.jouer(apres_chaque_tour=afficher)
    afficher_fin(partie)


if __name__ == "__main__":
    main()
