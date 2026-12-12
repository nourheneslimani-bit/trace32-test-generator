"""Point d'entrée de l'application : démarre l'interface graphique."""

from __future__ import annotations

from interface_graphique.fenetre_principale import FenetrePrincipale


def main() -> None:
    FenetrePrincipale().mainloop()


if __name__ == "__main__":
    main()
