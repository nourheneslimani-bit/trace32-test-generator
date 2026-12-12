"""Structures de données décrivant un scénario de test, indépendamment de la
cible sur laquelle il sera exécuté ou du moteur qui le générera en script .cmm.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TypeScenario(Enum):
    """Les 4 types de scénarios de test d'intégration retenus pour le projet."""

    INJECTION_VALEUR = "injection_valeur"
    SURVEILLANCE_EVENEMENT = "surveillance_evenement"
    MESURE_TIMING = "mesure_timing"
    VALEURS_LIMITES = "valeurs_limites"


@dataclass
class ScenarioTest:
    """Décrit un scénario de test à générer, sans préjuger de la façon de le produire."""

    nom: str
    cible: str
    type_scenario: TypeScenario
    parametres: dict[str, Any] = field(default_factory=dict)


# Paramètres obligatoires attendus dans ScenarioTest.parametres, par type de scénario.
PARAMETRES_OBLIGATOIRES: dict[TypeScenario, tuple[str, ...]] = {
    TypeScenario.INJECTION_VALEUR: (
        "nom_variable",
        "valeur_a_injecter",
        "variable_a_observer",
        "valeur_attendue",
    ),
    TypeScenario.SURVEILLANCE_EVENEMENT: (
        "fonction_a_surveiller",
        "doit_etre_atteinte",
        "delai_maximum",
    ),
    TypeScenario.MESURE_TIMING: (
        "evenement_depart",
        "evenement_arrivee",
        "duree_max_ms",
    ),
    TypeScenario.VALEURS_LIMITES: (
        "nom_variable",
        "liste_valeurs_limites",
        "comportement_attendu",
    ),
}


def valider_parametres(scenario: ScenarioTest) -> list[str]:
    """Vérifie que scenario.parametres contient tous les paramètres obligatoires
    pour scenario.type_scenario.

    Renvoie la liste des noms de paramètres manquants (liste vide si tout est présent).
    """
    obligatoires = PARAMETRES_OBLIGATOIRES.get(scenario.type_scenario, ())
    return [nom for nom in obligatoires if nom not in scenario.parametres]
