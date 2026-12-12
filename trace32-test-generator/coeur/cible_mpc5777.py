"""Implémentation concrète de CibleEmbarquee pour la carte MPC5777
(Power Architecture, applications haute criticité)."""

from __future__ import annotations

from coeur.cible_abstraite import CibleEmbarquee

# Registres du module SIU (System Integration Unit), GPIO en sortie.
# Adresse de base SIU : 0xC3F9_0000 ; SIU_GPDOn (GPIO Pin Data Output) =
# base + 0x64B + numero de pin.
# Source: MPC5777C Reference Manual Rev.8 (chapitre 8, SIU)
REGISTRES_MPC5777 = {
    "SIU_BASE": "0xC3F90000",      # Adresse de base du module SIU
    "SIU_GPDO0": "0xC3F9064B",     # GPIO Pin Data Output - pin 0
    "SIU_GPDO1": "0xC3F9064C",     # GPIO Pin Data Output - pin 1
    "SIU_GPDO2": "0xC3F9064D",     # GPIO Pin Data Output - pin 2
    "SIU_GPDO3": "0xC3F9064E",     # GPIO Pin Data Output - pin 3
}


class CibleMPC5777(CibleEmbarquee):
    """Cible Power Architecture MPC5777C."""

    def __init__(self) -> None:
        super().__init__(nom_cible="MPC5777", registres=dict(REGISTRES_MPC5777))

    @property
    def commande_demarrage_cible(self) -> str:
        # À VALIDER avec le Reference Manual Lauterbach (syntaxe PRACTICE
        # exacte pour forcer le mode simulateur) et avec NXP (référence
        # précise de la variante MPC5777C/M montée sur le banc cible).
        return "SYStem.RESet\nSYStem.CPU MPC5777C\nSYStem.Up"
