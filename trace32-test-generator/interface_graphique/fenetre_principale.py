"""Fenêtre principale de l'application : assemble le formulaire de saisie,
le bouton de génération et la zone d'affichage du script généré (.cmm pour
le backend TRACE32, .resc pour le backend Renode).

Le bouton "Générer le script" appelle uniquement
coeur.moteur_generation.generer_script() et affiche le résultat (aucune
exécution). Les boutons "Exécuter sur TRACE32" / "Exécuter sur Renode",
chacun visible seulement pour son backend, écrivent ce script dans un
fichier temporaire et le font exécuter pour de vrai via
execution.pilote_trace32 / execution.pilote_renode (TRACE32 ou Renode
doit être lancé au préalable — voir ces modules pour le détail des
prérequis). Une fois le résultat PASS/FAIL obtenu, un rapport .log
horodaté est écrit automatiquement via reporting.generateur_rapport
(voir _generer_rapport()), pour les deux backends et y compris le cas
"valeurs limites" qui renvoie une liste de résultats.
"""

from __future__ import annotations

import tempfile
import tkinter as tk
from pathlib import Path

import ttkbootstrap as ttk
from ttkbootstrap.dialogs import Messagebox

from coeur.cible_abstraite import CibleEmbarquee
from coeur.modele_test import ScenarioTest, valider_parametres
from coeur.moteur_generation import EXTENSION_PAR_BACKEND, Backend, generer_script
from execution import pilote_renode
from execution.collecteur_resultats import ResultatTest, StatutTest
from execution.pilote_trace32 import ErreurPiloteTRACE32, PiloteTRACE32
from interface_graphique.formulaire_test import FormulaireTest
from reporting.generateur_rapport import generer_rapport

THEME = "flatly"
POLICE_MONOSPACE = ("Consolas", 10)


class FenetrePrincipale(ttk.Window):
    """Fenêtre principale, point d'entrée visuel de l'application."""

    def __init__(self) -> None:
        super().__init__(title="Générateur de tests d'intégration TRACE32", themename=THEME)
        self.geometry("950x750")
        self.minsize(750, 550)

        conteneur = ttk.Frame(self, padding=15)
        conteneur.pack(fill="both", expand=True)

        self.formulaire = FormulaireTest(conteneur, on_backend_change=self._maj_visibilite_boutons_execution)
        self.formulaire.pack(fill="x")

        frame_boutons = ttk.Frame(conteneur)
        frame_boutons.pack(pady=15)

        ttk.Button(
            frame_boutons,
            text="Générer le script",
            command=self._generer_script,
            bootstyle="success",
            width=25,
        ).pack(side="left")

        self.bouton_executer_trace32 = ttk.Button(
            frame_boutons,
            text="Exécuter sur TRACE32",
            command=self._executer_sur_trace32,
            bootstyle="warning",
            width=25,
        )
        self.bouton_executer_renode = ttk.Button(
            frame_boutons,
            text="Exécuter sur Renode",
            command=self._executer_sur_renode,
            bootstyle="warning",
            width=25,
        )
        self._maj_visibilite_boutons_execution()

        self.var_label_resultat = tk.StringVar(value="Script .cmm généré :")
        ttk.Label(
            conteneur, textvariable=self.var_label_resultat, font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(0, 5))

        self.zone_resultat = ttk.ScrolledText(conteneur, wrap="none", height=25)
        self.zone_resultat.text.configure(font=POLICE_MONOSPACE)
        self.zone_resultat.pack(fill="both", expand=True)

    def _maj_visibilite_boutons_execution(self) -> None:
        backend = self.formulaire.obtenir_backend()

        if backend is Backend.TRACE32:
            self.bouton_executer_trace32.pack(side="left", padx=(10, 0))
        else:
            self.bouton_executer_trace32.pack_forget()

        if backend is Backend.RENODE:
            self.bouton_executer_renode.pack(side="left", padx=(10, 0))
        else:
            self.bouton_executer_renode.pack_forget()

    def _valider_et_generer(
        self,
    ) -> tuple[str, ScenarioTest, CibleEmbarquee, Backend] | None:
        """Valide la saisie et génère le script. Retourne
        (script, scenario, cible, backend), ou None (et affiche déjà
        l'erreur) si la saisie est invalide ou la génération échoue."""
        scenario = self.formulaire.obtenir_scenario()
        cible = self.formulaire.obtenir_cible()
        backend = self.formulaire.obtenir_backend()

        if not scenario.nom:
            Messagebox.show_error("Le nom du scénario est obligatoire.", "Saisie invalide")
            return None

        manquants = valider_parametres(scenario)
        if manquants:
            Messagebox.show_error(
                "Champs obligatoires non renseignés :\n- " + "\n- ".join(manquants),
                "Paramètres manquants",
            )
            return None

        try:
            script = generer_script(scenario, cible, backend)
        except Exception as exc:
            Messagebox.show_error(str(exc), "Erreur de génération")
            return None

        return script, scenario, cible, backend

    def _generer_script(self) -> None:
        resultat = self._valider_et_generer()
        if resultat is None:
            return
        script, _scenario, _cible, backend = resultat

        extension = EXTENSION_PAR_BACKEND[backend]
        self.var_label_resultat.set(f"Script .{extension} généré :")
        self.zone_resultat.text.delete("1.0", tk.END)
        self.zone_resultat.text.insert(tk.END, script)

    def _executer_sur_trace32(self) -> None:
        resultat = self._valider_et_generer()
        if resultat is None:
            return
        script, scenario, cible, backend = resultat
        nom_scenario = scenario.nom

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".cmm", prefix="trace32_test_", delete=False, encoding="utf-8"
        ) as fichier_temp:
            fichier_temp.write(script)
            chemin_script = Path(fichier_temp.name)

        try:
            resultat_test = PiloteTRACE32().executer_script(chemin_script, nom_scenario)
        except ErreurPiloteTRACE32 as exc:
            Messagebox.show_error(str(exc), "Échec de l'exécution sur TRACE32")
            return

        self._generer_rapport(scenario, cible, backend, [resultat_test])
        self._afficher_resultats(nom_scenario, [resultat_test])

    def _executer_sur_renode(self) -> None:
        resultat = self._valider_et_generer()
        if resultat is None:
            return
        script, scenario, cible, backend = resultat
        nom_scenario = scenario.nom

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".resc", prefix="renode_test_", delete=False, encoding="utf-8"
        ) as fichier_temp:
            fichier_temp.write(script)
            chemin_script = Path(fichier_temp.name)

        try:
            resultats_test = pilote_renode.executer_script(chemin_script, nom_scenario)
        except pilote_renode.ErreurPiloteRenode as exc:
            Messagebox.show_error(str(exc), "Échec de l'exécution sur Renode")
            return

        self._generer_rapport(scenario, cible, backend, resultats_test)
        self._afficher_resultats(nom_scenario, resultats_test)

    def _generer_rapport(
        self,
        scenario: ScenarioTest,
        cible: CibleEmbarquee,
        backend: Backend,
        resultats: list[ResultatTest],
    ) -> None:
        """Génère le rapport .log horodaté du scénario venant d'être exécuté
        (support à la fois du résultat unique de TRACE32 et de la liste de
        résultats de Renode/valeurs_limites). N'empêche pas l'affichage du
        résultat PASS/FAIL si l'écriture du rapport échoue elle-même."""
        try:
            generer_rapport(
                resultats,
                scenario.nom,
                cible=cible.nom_cible,
                type_scenario=scenario.type_scenario.value,
                backend=backend.value,
                parametres=scenario.parametres,
            )
        except Exception as exc:
            Messagebox.show_error(
                f"Le test s'est exécuté, mais le rapport .log n'a pas pu être "
                f"écrit : {exc}",
                "Échec de la génération du rapport",
            )

    def _afficher_resultats(self, nom_scenario: str, resultats: list[ResultatTest]) -> None:
        if not resultats:
            Messagebox.show_error(
                "Aucun résultat PASS:/FAIL: trouvé dans la sortie.", f"Résultat vide : {nom_scenario}"
            )
            return

        message = "\n".join(f"{r.statut.value}: {r.details}" for r in resultats)
        if all(r.statut is StatutTest.PASS for r in resultats):
            Messagebox.show_info(message, f"PASS : {nom_scenario}")
        else:
            Messagebox.show_error(message, f"FAIL : {nom_scenario}")


if __name__ == "__main__":
    FenetrePrincipale().mainloop()
