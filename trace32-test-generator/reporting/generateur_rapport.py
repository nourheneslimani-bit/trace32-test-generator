"""Écrit le rapport final au format .log, horodaté, à partir d'une liste de
ResultatTest."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any

import config
from execution.collecteur_resultats import ResultatTest, StatutTest

_MOTIF_NOM_FICHIER_INTERDIT = re.compile(r"[^A-Za-z0-9_-]+")


def _nom_fichier_sur(nom_scenario: str) -> str:
    """Assainit nom_scenario pour en faire un nom de fichier valide."""
    nettoye = _MOTIF_NOM_FICHIER_INTERDIT.sub("_", nom_scenario.strip())
    return nettoye.strip("_") or "scenario"


def generer_rapport(
    resultats: list[ResultatTest],
    nom_scenario: str,
    *,
    cible: str = "",
    type_scenario: str = "",
    backend: str = "",
    parametres: dict[str, Any] | None = None,
    dossier_sortie: Path | None = None,
) -> Path:
    """Écrit un fichier .log horodaté résumant resultats, renvoie son chemin.

    Le fichier est nommé `<nom_scenario>_YYYYMMDD_HHMMSS.log` pour ne jamais
    écraser un rapport précédent. cible/type_scenario/backend/parametres sont
    optionnels et, s'ils sont fournis, ajoutent un en-tête décrivant le
    scénario exécuté (utile car ResultatTest lui-même ne porte que
    nom_scenario/statut/horodatage/details)."""
    dossier = dossier_sortie or config.DOSSIER_RAPPORTS
    dossier.mkdir(parents=True, exist_ok=True)

    horodatage = datetime.now()
    chemin = (
        dossier
        / f"{_nom_fichier_sur(nom_scenario)}_{horodatage.strftime('%Y%m%d_%H%M%S')}.log"
    )

    nb_pass = sum(1 for r in resultats if r.statut is StatutTest.PASS)
    nb_fail = sum(1 for r in resultats if r.statut is StatutTest.FAIL)

    lignes = [
        f"Rapport de test - {horodatage.isoformat(timespec='seconds')}",
        f"Scenario : {nom_scenario}",
    ]
    if cible:
        lignes.append(f"Cible : {cible}")
    if type_scenario:
        lignes.append(f"Type de scenario : {type_scenario}")
    if backend:
        lignes.append(f"Backend : {backend}")
    if parametres:
        lignes.append(f"Parametres : {parametres}")
    lignes.append(f"Total : {len(resultats)} | PASS : {nb_pass} | FAIL : {nb_fail}")
    lignes.append("-" * 60)
    for resultat in resultats:
        lignes.append(
            f"[{resultat.horodatage.isoformat(timespec='seconds')}] "
            f"{resultat.statut.value} - {resultat.nom_scenario}"
        )
        if resultat.details:
            lignes.append(f"    {resultat.details}")

    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return chemin
