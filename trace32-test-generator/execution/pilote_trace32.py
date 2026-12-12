"""Pilotage TRACE32 reel via l'API Remote (paquet lauterbach-trace32-rcl,
alias RCL — voir pyrcl.readthedocs.io).


  - TRACE32 est installe et deja lance manuellement, avec un ecran de
    debug ouvert (ce module ne demarre pas TRACE32 lui-meme).
  - L'API Remote est activee dans config.t32, par ex. :
        RCL=NETASSIST
        PORT=20000
  - Le paquet Python est installe : pip install lauterbach-trace32-rcl

Limite de la licence d'evaluation du simulateur TRACE32 : 50 operations
API au maximum apres le premier Go. Ce module reste donc volontairement
minimal en nombre d'appels API distincts par execution de scenario :
une connexion, un debugger.cmm(...), un debugger.get_message(), une
deconnexion — pas de sondage ni de lecture intermediaire. Le script .cmm
lui-meme (templates_cmm/*.cmm.j2) fait tout le travail (Go/Break/mesures)
sans aller-retour Python entre chaque commande PRACTICE.

Cote parsing : get_message() ne renvoie que la derniere ligne imprimee
par le script (ligne de message TRACE32, pas l'historique complet de la
zone AREA) — c'est pourquoi les templates_cmm/*.cmm.j2 sont ecrits pour
que leur tout dernier PRINT soit systematiquement une ligne PASS:/FAIL:.
"""

from __future__ import annotations

import re
from pathlib import Path

import config
from execution.collecteur_resultats import ResultatTest, StatutTest

_MOTIF_RESULTAT = re.compile(r"^(PASS|FAIL):\s*(.+)$", re.MULTILINE)


class ErreurPiloteTRACE32(RuntimeError):
    """Levee si la connexion a TRACE32 echoue, ou si l'execution du script
    (ou la lecture de son resultat) echoue."""


class PiloteTRACE32:
    """Pilote une instance TRACE32 deja lancee manuellement, via l'API
    Remote (RCL). Ne demarre ni n'arrete TRACE32 lui-meme."""

    def __init__(
        self,
        node: str = config.TRACE32_NODE,
        port: int = config.TRACE32_PORT,
        packlen: int = config.TRACE32_PACKLEN,
        protocol: str = config.TRACE32_PROTOCOL,
        timeout_s: float = config.TRACE32_TIMEOUT_S,
    ) -> None:
        self.node = node
        self.port = port
        self.packlen = packlen
        self.protocol = protocol
        self.timeout_s = timeout_s

    def _connecter(self):
        """Importe le paquet RCL et se connecte a TRACE32. Compte comme
        l'appel API "connexion" du budget de 50 operations."""
        try:
            import lauterbach.trace32.rcl as t32
        except ImportError as exc:
            raise ErreurPiloteTRACE32(
                "Le paquet 'lauterbach-trace32-rcl' n'est pas installe sur "
                "ce poste (pip install lauterbach-trace32-rcl)."
            ) from exc

        try:
            return t32.connect(
                node=self.node,
                port=self.port,
                packlen=self.packlen,
                protocol=self.protocol,
                timeout=self.timeout_s,
            )
        except Exception as exc:
            raise ErreurPiloteTRACE32(
                f"Connexion a TRACE32 impossible ({self.node}:{self.port}, "
                f"protocole {self.protocol}).\n"
                "Verifier :\n"
                "  - TRACE32 est-il lance (avec un ecran de debug ouvert) ?\n"
                "  - L'API Remote est-elle activee dans config.t32 "
                f"(RCL=NETASSIST, PORT={self.port}) ?\n"
                "  - Le protocole configure correspond-il a celui sur lequel "
                f"TRACE32 ecoute reellement (RCL=NETASSIST => UDP ; "
                f"verifiable via `netstat -an | findstr {self.port}`) ? "
                f"Protocole utilise ici : {self.protocol}.\n"
                "  - Le node/port configures sont-ils les bons "
                f"({self.node}:{self.port}) ?\n"
                f"Erreur d'origine : {exc}"
            ) from exc

    def verifier_connexion(self) -> tuple[bool, str]:
        """Teste juste la joignabilite de TRACE32 (connexion + ping +
        deconnexion), sans executer le moindre scenario — n'entame donc pas
        le budget d'operations d'un vrai test. Utile comme bouton "Tester la
        connexion" avant de lancer un test pour de vrai.

        Retourne (ok, message).
        """
        try:
            debugger = self._connecter()
        except ErreurPiloteTRACE32 as exc:
            return False, str(exc)

        try:
            debugger.ping()
        except Exception as exc:
            return False, (
                f"TRACE32 s'est laisse connecter mais ne repond pas au ping "
                f"({self.node}:{self.port}) : {exc}"
            )
        finally:
            try:
                debugger.disconnect()
            except Exception:
                pass

        return True, f"Connexion a TRACE32 reussie ({self.node}:{self.port})."

    def executer_script(self, chemin_script: Path, nom_scenario: str) -> ResultatTest:
        """Execute chemin_script (.cmm, deja genere par
        coeur.moteur_generation) sur l'instance TRACE32 deja lancee, et
        retourne le ResultatTest correspondant (PASS/FAIL parse dans la
        derniere ligne de message renvoyee par TRACE32).

        Nombre d'appels API volontairement minimal (limite de 50
        operations de la licence d'evaluation apres le premier Go) : une
        connexion, un debugger.cmm(...), un debugger.get_message(), une
        deconnexion.

        Leve ErreurPiloteTRACE32 si la connexion, l'execution, ou la
        lecture du resultat echoue.
        """
        chemin_script = Path(chemin_script)
        debugger = self._connecter()

        try:
            try:
                debugger.cmm(str(chemin_script))
            except Exception as exc:
                raise ErreurPiloteTRACE32(
                    f"Echec de l'execution de '{chemin_script.name}' sur "
                    f"TRACE32 : {exc}\n"
                    "Causes possibles : erreur de syntaxe PRACTICE dans le "
                    "script genere, ou limite de 50 operations API de la "
                    "licence d'evaluation atteinte (chaque commande envoyee "
                    "a TRACE32 apres le premier Go en consomme une)."
                ) from exc

            try:
                message = debugger.get_message()
            except Exception as exc:
                raise ErreurPiloteTRACE32(
                    f"Le script '{chemin_script.name}' s'est execute, mais "
                    f"la lecture du message de resultat a echoue : {exc}\n"
                    "La limite de 50 operations API de la licence "
                    "d'evaluation a peut-etre ete atteinte."
                ) from exc

            return _construire_resultat(message.text, nom_scenario)
        finally:
            try:
                debugger.disconnect()
            except Exception:
                pass


def _construire_resultat(sortie: str, nom_scenario: str) -> ResultatTest:
    """Parse la derniere ligne de message TRACE32 pour en extraire un
    PASS:/FAIL: (format produit par templates_cmm/*.cmm.j2)."""
    correspondance = _MOTIF_RESULTAT.search(sortie or "")
    if correspondance is None:
        return ResultatTest(
            nom_scenario=nom_scenario,
            statut=StatutTest.FAIL,
            details=f"Aucun PASS:/FAIL: trouve dans le message TRACE32 : {sortie!r}",
        )

    statut_str, details = correspondance.groups()
    return ResultatTest(
        nom_scenario=nom_scenario,
        statut=StatutTest.PASS if statut_str == "PASS" else StatutTest.FAIL,
        details=details.strip(),
    )
