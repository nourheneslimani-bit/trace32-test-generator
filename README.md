\# TRACE32 Test Generator



Application Python de \*\*génération et d'exécution automatisées de tests d'intégration\*\* pour cibles embarquées \*\*NXP MPC5777\*\* et \*\*NXP S32K\*\*, avec deux backends d'exécution : \*\*Lauterbach TRACE32\*\* et le simulateur \*\*Renode\*\*.



À partir d'un formulaire graphique, l'application génère des scripts de test (PRACTICE `.cmm` pour TRACE32, `.resc` pour Renode) à partir de templates Jinja2, les exécute sur la cible, collecte les résultats et produit un rapport.



\## Fonctionnalités



\- \*\*4 types de tests d'intégration\*\* :

&#x20; - injection de valeur ;

&#x20; - mesure de timing ;

&#x20; - surveillance d'événement ;

&#x20; - valeurs limites.

\- \*\*2 cibles\*\* : MPC5777 et S32K, via une abstraction commune (`cible\_abstraite.py`) qui facilite l'ajout de nouvelles cibles.

\- \*\*Génération de scripts par templates Jinja2\*\* :

&#x20; - `.cmm` (TRACE32 PRACTICE) ;

&#x20; - `.resc` (Renode) ;

&#x20; - `.txt` (version texte, indépendante du simulateur).

\- \*\*Exécution pilotée\*\* :

&#x20; - TRACE32 via l'API Remote (`lauterbach-trace32-rcl`, UDP) ;

&#x20; - Renode en backend alternatif.

\- \*\*Collecte des résultats et génération de rapports\*\* horodatés.

\- \*\*Interface graphique\*\* (ttkbootstrap).



\## Architecture



```

trace32-test-generator/

├── coeur/                  # Modèle de test, cibles (MPC5777, S32K), moteur de génération

├── execution/              # Pilotes TRACE32 et Renode, collecte des résultats

├── reporting/              # Génération des rapports

├── interface\_graphique/    # Fenêtre principale et formulaire de test

├── templates\_cmm/          # Templates Jinja2 → scripts TRACE32 (.cmm)

├── templates\_resc/         # Templates Jinja2 → scripts Renode (.resc)

├── templates\_txt/          # Templates Jinja2 → version texte

├── exemples\_generes/       # Exemples de scripts .cmm générés

├── exemples\_generes\_txt/   # Exemples générés en texte

├── config.py               # Chemins et paramètres de connexion

├── lancer\_application.py   # Point d'entrée

└── lancer.bat              # Lancement rapide sous Windows

```



\## Prérequis



\- Python 3.10+

\- Pour l'exécution réelle : \*\*TRACE32\*\* (avec l'API Remote activée) et/ou \*\*Renode\*\*

\- La génération de scripts fonctionne sans TRACE32 ni Renode



\## Installation



```bash

git clone https://github.com/nourheneslimani-bit/trace32-test-generator.git

cd trace32-test-generator/trace32-test-generator

python -m venv .venv

.venv\\Scripts\\activate

pip install -r requirements.txt

```



\## Configuration



Les paramètres se trouvent dans `config.py` :



\- \*\*TRACE32\*\* : lancer TRACE32 au préalable avec l'API Remote activée dans `config.t32` :

&#x20; ```

&#x20; RCL=NETASSIST

&#x20; PORT=20000

&#x20; ```

&#x20; Connexion en UDP sur `localhost:20000` (`TRACE32\_PROTOCOL = "UDP"`).

\- \*\*Renode\*\* : adapter `RENODE\_EXECUTABLE` si Renode n'est pas installé dans `C:\\Program Files\\Renode\\`.



\## Utilisation



```bash

python lancer\_application.py

```

ou double-cliquer sur `lancer.bat`.



1\. Choisir la cible (MPC5777 ou S32K) et le type de test.

2\. Renseigner les paramètres dans le formulaire.

3\. Générer le script (`.cmm`, `.resc` ou `.txt`).

4\. Lancer l'exécution sur TRACE32 ou Renode.

5\. Consulter le rapport généré dans `rapports/`.



Des exemples de scripts générés sont disponibles dans `exemples\_generes/`.



\## Technologies



Python · Jinja2 · ttkbootstrap · Lauterbach TRACE32 (PRACTICE, API Remote) · Renode · NXP MPC5777 · NXP S32K



\## Auteure



\*\*Nourhene Slimani\*\*, élève ingénieure en Génie Mécatronique à l'ENICarthage

