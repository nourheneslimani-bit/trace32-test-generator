# TRACE32 Test Generator

Application Python de **génération et d'exécution automatisées de tests d'intégration** pour cibles embarquées **NXP MPC5777** et **NXP S32K**, avec deux backends d'exécution : **Lauterbach TRACE32** et le simulateur **Renode**.

À partir d'un formulaire graphique, l'application génère des scripts de test (PRACTICE `.cmm` pour TRACE32, `.resc` pour Renode) à partir de templates Jinja2, les exécute sur la cible, collecte les résultats et produit un rapport.

## Fonctionnalités

- **4 types de tests d'intégration** :
  - injection de valeur ;
  - mesure de timing ;
  - surveillance d'événement ;
  - valeurs limites.
- **2 cibles** : MPC5777 et S32K, via une abstraction commune (`cible_abstraite.py`) qui facilite l'ajout de nouvelles cibles.
- **Génération de scripts par templates Jinja2** :
  - `.cmm` (TRACE32 PRACTICE) ;
  - `.resc` (Renode) ;
  - `.txt` (version texte, indépendante du simulateur).
- **Exécution pilotée** :
  - TRACE32 via l'API Remote (`lauterbach-trace32-rcl`, UDP) ;
  - Renode en backend alternatif.
- **Collecte des résultats et génération de rapports** horodatés.
- **Interface graphique** (ttkbootstrap).

## Architecture

```
trace32-test-generator/
├── coeur/                  # Modèle de test, cibles (MPC5777, S32K), moteur de génération
├── execution/              # Pilotes TRACE32 et Renode, collecte des résultats
├── reporting/              # Génération des rapports
├── interface_graphique/    # Fenêtre principale et formulaire de test
├── templates_cmm/          # Templates Jinja2 → scripts TRACE32 (.cmm)
├── templates_resc/         # Templates Jinja2 → scripts Renode (.resc)
├── templates_txt/          # Templates Jinja2 → version texte
├── exemples_generes/       # Exemples de scripts .cmm générés
├── exemples_generes_txt/   # Exemples générés en texte
├── config.py               # Chemins et paramètres de connexion
├── lancer_application.py   # Point d'entrée
└── lancer.bat              # Lancement rapide sous Windows
```

## Prérequis

- Python 3.10+
- Pour l'exécution réelle : **TRACE32** (avec l'API Remote activée) et/ou **Renode**
- La génération de scripts fonctionne sans TRACE32 ni Renode

## Installation

```bash
git clone https://github.com/nourheneslimani-bit/trace32-test-generator.git
cd trace32-test-generator/trace32-test-generator
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Les paramètres se trouvent dans `config.py` :

- **TRACE32** : lancer TRACE32 au préalable avec l'API Remote activée dans `config.t32` :
  ```
  RCL=NETASSIST
  PORT=20000
  ```
  Connexion en UDP sur `localhost:20000` (`TRACE32_PROTOCOL = "UDP"`).
- **Renode** : adapter `RENODE_EXECUTABLE` si Renode n'est pas installé dans `C:\Program Files\Renode\`.

## Utilisation

```bash
python lancer_application.py
```

ou double-cliquer sur `lancer.bat`.

1. Choisir la cible (MPC5777 ou S32K) et le type de test.
2. Renseigner les paramètres dans le formulaire.
3. Générer le script (`.cmm`, `.resc` ou `.txt`).
4. Lancer l'exécution sur TRACE32 ou Renode.
5. Consulter le rapport généré dans `rapports/`.

Des exemples de scripts générés sont disponibles dans `exemples_generes/`.

## Technologies

Python · Jinja2 · ttkbootstrap · Lauterbach TRACE32 (PRACTICE, API Remote) · Renode · NXP MPC5777 · NXP S32K

## Auteure

**Nourhene Slimani**, élève ingénieure en Génie Mécatronique à l'ENICarthage
