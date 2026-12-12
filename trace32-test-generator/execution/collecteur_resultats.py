"""Modèle de données pour un résultat de test.

La collecte réelle des valeurs depuis TRACE32 se fait dans
execution/pilote_trace32.py. Ce module ne fait que décrire la forme d'un
résultat.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class StatutTest(Enum):
    PASS = "PASS"
    FAIL = "FAIL"


@dataclass
class ResultatTest:
    """Résultat d'un scénario de test exécuté."""

    nom_scenario: str
    statut: StatutTest
    horodatage: datetime = field(default_factory=datetime.now)
    details: str = ""
