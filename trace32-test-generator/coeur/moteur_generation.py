"""Assemble le texte du script de test à partir d'un scénario, d'une cible
et des templates du backend choisi (templates_cmm/ pour TRACE32,
templates_resc/ pour Renode)."""

from __future__ import annotations

from enum import Enum
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

import config
from coeur.cible_abstraite import CibleEmbarquee
from coeur.modele_test import ScenarioTest, TypeScenario, valider_parametres


class Backend(Enum):
    """Backend de génération/exécution des scripts de test."""

    TRACE32 = "trace32"
    RENODE = "renode"


EXTENSION_PAR_BACKEND: dict[Backend, str] = {
    Backend.TRACE32: "cmm",
    Backend.RENODE: "resc",
}

DOSSIER_TEMPLATES_PAR_BACKEND: dict[Backend, Path] = {
    Backend.TRACE32: config.DOSSIER_TEMPLATES,
    Backend.RENODE: config.DOSSIER_TEMPLATES_RESC,
}

NOM_TEMPLATE_PAR_BACKEND: dict[Backend, dict[TypeScenario, str]] = {
    Backend.TRACE32: {
        TypeScenario.INJECTION_VALEUR: "template_injection_valeur.cmm.j2",
        TypeScenario.SURVEILLANCE_EVENEMENT: "template_surveillance_evenement.cmm.j2",
        TypeScenario.MESURE_TIMING: "template_mesure_timing.cmm.j2",
        TypeScenario.VALEURS_LIMITES: "template_valeurs_limites.cmm.j2",
    },
    Backend.RENODE: {
        TypeScenario.INJECTION_VALEUR: "template_injection_valeur.resc.j2",
        TypeScenario.SURVEILLANCE_EVENEMENT: "template_surveillance_evenement.resc.j2",
        TypeScenario.MESURE_TIMING: "template_mesure_timing.resc.j2",
        TypeScenario.VALEURS_LIMITES: "template_valeurs_limites.resc.j2",
    },
}

_environnements: dict[Backend, Environment] = {
    backend: Environment(
        loader=FileSystemLoader(str(dossier)),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    for backend, dossier in DOSSIER_TEMPLATES_PAR_BACKEND.items()
}


def _resoudre_adresses_registres(contexte: dict[str, object], cible: CibleEmbarquee) -> dict[str, object]:
    """Pour le backend Renode : remplace toute valeur de paramètre qui
    correspond à un nom de registre connu de la cible par son adresse
    réelle. Nécessaire car les commandes sysbus Renode attendent une
    adresse, contrairement à Var.Set/Break.Set en PRACTICE qui acceptent un
    nom symbolique résolu via les infos de debug."""
    resolu = dict(contexte)
    for cle, valeur in contexte.items():
        if isinstance(valeur, str):
            try:
                resolu[cle] = cible.adresse_registre(valeur)
            except KeyError:
                pass
    return resolu


def generer_script(
    scenario: ScenarioTest,
    cible: CibleEmbarquee,
    backend: Backend = Backend.TRACE32,
) -> str:
    """Génère le script de test correspondant à scenario, pour la cible et
    le backend donnés (TRACE32 → .cmm, Renode → .resc).

    Lève ValueError si des paramètres obligatoires manquent dans
    scenario.parametres pour son type_scenario.
    """
    manquants = valider_parametres(scenario)
    if manquants:
        raise ValueError(
            f"Paramètres manquants pour '{scenario.nom}' "
            f"({scenario.type_scenario.value}) : {manquants}"
        )

    template = _environnements[backend].get_template(
        NOM_TEMPLATE_PAR_BACKEND[backend][scenario.type_scenario]
    )
    contexte = {
        "nom_scenario": scenario.nom,
        "cible": cible.nom_cible,
        "commande_demarrage_cible": cible.commande_demarrage_cible,
        **scenario.parametres,
    }
    if backend is Backend.RENODE:
        contexte = _resoudre_adresses_registres(contexte, cible)
    return template.render(**contexte)
