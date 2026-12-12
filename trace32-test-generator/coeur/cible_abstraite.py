"""Contrat commun à toute cible embarquée pilotable par l'application."""

from __future__ import annotations

from abc import ABC, abstractmethod


class CibleEmbarquee(ABC):
    """Classe abstraite : contrat commun à toute cible (MPC5777, S32K, ...)."""

    def __init__(self, nom_cible: str, registres: dict[str, str]) -> None:
        self.nom_cible = nom_cible
        self.registres = registres

    @property
    @abstractmethod
    def commande_demarrage_cible(self) -> str:
        """Bloc de commandes PRACTICE démarrant la cible via le simulateur
        logiciel TRACE32 (pas de JTAG, pas de matériel physique)."""

    def adresse_registre(self, nom_registre: str) -> str:
        """Renvoie l'adresse du registre nommé nom_registre.

        Lève KeyError si le registre est inconnu pour cette cible.
        """
        try:
            return self.registres[nom_registre]
        except KeyError as exc:
            raise KeyError(
                f"Registre '{nom_registre}' inconnu pour la cible {self.nom_cible}"
            ) from exc
