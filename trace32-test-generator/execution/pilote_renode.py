"""Pilotage Renode : exécution d'un script .resc généré et récupération du
résultat (PASS/FAIL) depuis la sortie du Monitor.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import config
from execution.collecteur_resultats import ResultatTest, StatutTest

_MOTIF_RESULTAT = re.compile(r"^(PASS|FAIL):\s*(.+)$", re.MULTILINE)


class ErreurPiloteRenode(RuntimeError):
    """Levée si Renode ne peut pas être lancé, ou si son exécution échoue."""


def executer_script(chemin_script: Path, nom_scenario: str) -> list[ResultatTest]:
    """Exécute chemin_script (.resc) via Renode en mode console/headless, et
    extrait les résultats PASS/FAIL de la sortie du Monitor.

    Lève ErreurPiloteRenode si l'exécutable Renode est introuvable, si le
    délai d'exécution est dépassé, ou si Renode se termine en erreur.
    """
    commande = [
        config.RENODE_EXECUTABLE,
        "--disable-xwt",
        "--console",
        "-e",
        f"include @{chemin_script.as_posix()}; quit",
    ]

    try:
        processus = subprocess.run(
            commande,
            capture_output=True,
            text=True,
            timeout=config.RENODE_TIMEOUT_S,
            # stdin=DEVNULL est indispensable : sans lui, le processus
            # Renode herite du stdin du parent (l'appli GUI Tkinter), qui
            # n'envoie jamais d'EOF. Le monitor "--console" de Renode reste
            # alors bloque en lecture sur stdin apres l'execution du script
            # (meme apres "quit"), et le bouton "Executer sur Renode" reste
            # bloque jusqu'a RENODE_TIMEOUT_S puis echoue systematiquement,
            # meme pour un script .resc parfaitement valide (confirme par
            # test reel : identique avec/sans ce flag, 60s de blocage vs
            # ~3s sans, memes commande et script).
            stdin=subprocess.DEVNULL,
        )
    except FileNotFoundError as exc:
        raise ErreurPiloteRenode(
            f"Exécutable Renode introuvable ('{config.RENODE_EXECUTABLE}'). "
            "Renode doit être installé et accessible dans le PATH "
            "(voir instructions d'installation, §7 du rapport)."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise ErreurPiloteRenode(
            f"Renode n'a pas terminé dans le délai imparti "
            f"({config.RENODE_TIMEOUT_S}s)."
        ) from exc

    if processus.returncode != 0:
        raise ErreurPiloteRenode(
            f"Renode a terminé avec le code {processus.returncode} :\n{processus.stderr}"
        )

    return _extraire_resultats(processus.stdout, nom_scenario)


def _extraire_resultats(sortie: str, nom_scenario: str) -> list[ResultatTest]:
    """Parcourt la sortie console de Renode et construit un ResultatTest par
    ligne PASS:/FAIL: rencontrée."""
    resultats = []
    for statut_str, details in _MOTIF_RESULTAT.findall(sortie):
        resultats.append(
            ResultatTest(
                nom_scenario=nom_scenario,
                statut=StatutTest.PASS if statut_str == "PASS" else StatutTest.FAIL,
                details=details.strip(),
            )
        )
    return resultats
