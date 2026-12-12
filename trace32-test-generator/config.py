"""Paramètres centralisés de l'application (chemins, options de connexion).

Modifiable sans toucher au reste du code.
"""

from __future__ import annotations

from pathlib import Path

RACINE = Path(__file__).resolve().parent

DOSSIER_TEMPLATES = RACINE / "templates_cmm"
DOSSIER_RAPPORTS = RACINE / "rapports"
DOSSIER_EXEMPLES_GENERES = RACINE / "exemples_generes"

# Templates texte brut, independants de tout simulateur (voir §6 du rapport :
# alternative Renode en attente d'implementation).
DOSSIER_TEMPLATES_TXT = RACINE / "templates_txt"
DOSSIER_EXEMPLES_GENERES_TXT = RACINE / "exemples_generes_txt"

# Templates Renode (backend .resc, alternative a TRACE32 — voir §7 du rapport).
DOSSIER_TEMPLATES_RESC = RACINE / "templates_resc"

# --- Connexion TRACE32 (API Remote lauterbach-trace32-rcl) ---
# Utilisés par execution/pilote_trace32.py. TRACE32 doit être lancé
# manuellement au préalable, avec l'API Remote activée dans config.t32
# (RCL=NETASSIST, PORT=<TRACE32_PORT>).
# RCL=NETASSIST fait écouter TRACE32 en UDP sur TRACE32_PORT (confirmé par
# `netstat -an | findstr 20000`) — le protocole doit donc correspondre ici,
# sinon la connexion échoue avec [WinError 10061] (paquet TCP envoyé à un
# port qui n'écoute qu'en UDP). packlen=1024 est la valeur par défaut
# documentée par lauterbach-trace32-rcl pour l'UDP (16384 pour le TCP).
TRACE32_NODE = "localhost"
TRACE32_PORT = 20000
TRACE32_PACKLEN = 1024
TRACE32_PROTOCOL = "UDP"
TRACE32_TIMEOUT_S = 10

# --- Renode (backend alternatif, .resc) ---
# Chemin vers l'executable Renode. "renode" seul ne se resout que si le
# dossier d'installation a ete ajoute au PATH (ce qui n'est pas garanti,
# notamment si l'installateur ne le fait pas automatiquement) ; le chemin
# complet ci-dessous evite d'en dependre. A adapter si Renode est installe
# ailleurs (ex. archive portable dezippee dans un autre dossier).
RENODE_EXECUTABLE = r"C:\Program Files\Renode\renode.exe"
RENODE_TIMEOUT_S = 60
