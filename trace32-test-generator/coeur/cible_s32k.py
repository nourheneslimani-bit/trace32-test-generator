"""Implémentation concrète de CibleEmbarquee pour la carte S32K
(Arm Cortex-M, applications automobiles générales)."""

from __future__ import annotations

from coeur.cible_abstraite import CibleEmbarquee

# Registres du module GPIO, port A. Adresse de base GPIOA : 0x400F_F000.
# Source: S32K1xx Series Reference Manual Rev.13 (chapitre 13, GPIO)
REGISTRES_S32K = {
    "GPIOA_BASE": "0x400FF000",    # Adresse de base du port GPIOA
    "GPIOA_PDOR": "0x400FF000",    # Port Data Output Register (offset 0x00)
    "GPIOA_PSOR": "0x400FF004",    # Port Set Output Register (offset 0x04)
    "GPIOA_PCOR": "0x400FF008",    # Port Clear Output Register (offset 0x08)
    "GPIOA_PTOR": "0x400FF00C",    # Port Toggle Output Register (offset 0x0C)
    "GPIOA_PDIR": "0x400FF010",    # Port Data Input Register (offset 0x10)
    "GPIOA_PDDR": "0x400FF014",    # Port Data Direction Register (offset 0x14)
}


class CibleS32K(CibleEmbarquee):
    """Cible Arm Cortex-M S32K."""

    def __init__(self) -> None:
        super().__init__(nom_cible="S32K", registres=dict(REGISTRES_S32K))

    @property
    def commande_demarrage_cible(self) -> str:
        # À VALIDER avec le Reference Manual Lauterbach (syntaxe PRACTICE
        # exacte pour forcer le mode simulateur) et avec NXP (référence
        # précise de la variante S32K1xx montée sur le banc cible,
        # ex. S32K144 vs S32K148).
        return "SYStem.RESet\nSYStem.CPU S32K144\nSYStem.Up"
