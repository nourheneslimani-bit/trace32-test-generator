"""Formulaire de saisie : choix de la cible, du type de scénario, et des
paramètres associés.

Les champs affichés s'adaptent dynamiquement au type de scénario choisi, en
réutilisant valider_parametres() : appelé sur un scénario dont les paramètres
sont vides, il renvoie justement la liste complète des champs obligatoires.
"""

from __future__ import annotations

import tkinter as tk
from typing import Callable

import ttkbootstrap as ttk

from coeur.cible_abstraite import CibleEmbarquee
from coeur.cible_mpc5777 import CibleMPC5777
from coeur.cible_s32k import CibleS32K
from coeur.modele_test import ScenarioTest, TypeScenario, valider_parametres
from coeur.moteur_generation import Backend

LIBELLE_TYPE_SCENARIO: dict[TypeScenario, str] = {
    TypeScenario.INJECTION_VALEUR: "Injection de valeur",
    TypeScenario.SURVEILLANCE_EVENEMENT: "Surveillance d'événement",
    TypeScenario.MESURE_TIMING: "Mesure de timing",
    TypeScenario.VALEURS_LIMITES: "Test de valeurs limites",
}
TYPE_SCENARIO_PAR_LIBELLE: dict[str, TypeScenario] = {
    libelle: type_ for type_, libelle in LIBELLE_TYPE_SCENARIO.items()
}

CIBLES_DISPONIBLES: dict[str, Callable[[], CibleEmbarquee]] = {
    "MPC5777": CibleMPC5777,
    "S32K": CibleS32K,
}

LIBELLE_BACKEND: dict[Backend, str] = {
    Backend.TRACE32: "TRACE32 (.cmm)",
    Backend.RENODE: "Renode (.resc)",
}
BACKEND_PAR_LIBELLE: dict[str, Backend] = {
    libelle: backend for backend, libelle in LIBELLE_BACKEND.items()
}

# Paramètres saisis comme une liste de valeurs séparées par des virgules.
CHAMPS_LISTE = {"liste_valeurs_limites", "comportement_attendu"}
# Paramètres saisis sous forme de case à cocher.
CHAMPS_BOOLEENS = {"doit_etre_atteinte"}
# Paramètres convertis en nombre (int puis float) quand c'est possible.
CHAMPS_NUMERIQUES = {"valeur_a_injecter", "valeur_attendue", "delai_maximum", "duree_max_ms"}

PADX = 8
PADY = 6


def _convertir_valeur(valeur: str) -> object:
    """Convertit une chaîne saisie en int/float si possible, sinon la laisse telle quelle."""
    try:
        return int(valeur)
    except ValueError:
        pass
    try:
        return float(valeur)
    except ValueError:
        return valeur


class FormulaireTest(ttk.Frame):
    """Formulaire de saisie d'un ScenarioTest et de la cible associée."""

    def __init__(self, parent: tk.Misc, on_backend_change: Callable[[], None] | None = None) -> None:
        super().__init__(parent, padding=15)

        self._widgets_parametres: dict[str, tk.StringVar] = {}
        self._var_parametres_bool: dict[str, tk.BooleanVar] = {}
        self._on_backend_change = on_backend_change

        self.var_nom = ttk.StringVar(value="MON_SCENARIO")
        self.var_cible = ttk.StringVar(value="MPC5777")
        self.var_type_scenario = ttk.StringVar(
            value=LIBELLE_TYPE_SCENARIO[TypeScenario.INJECTION_VALEUR]
        )
        self.var_backend = ttk.StringVar(value=LIBELLE_BACKEND[Backend.TRACE32])

        self._construire_entete()

        self.frame_parametres = ttk.Labelframe(
            self, text="Paramètres du scénario", padding=12, bootstyle="info"
        )
        self.frame_parametres.grid(row=1, column=0, sticky="ew", pady=(15, 0))
        self.frame_parametres.columnconfigure(1, weight=1)

        self.columnconfigure(0, weight=1)

        self._reconstruire_champs_parametres()

    def _construire_entete(self) -> None:
        entete = ttk.Labelframe(self, text="Scénario", padding=12, bootstyle="secondary")
        entete.grid(row=0, column=0, sticky="ew")
        entete.columnconfigure(1, weight=1)

        ttk.Label(entete, text="Nom du scénario :").grid(
            row=0, column=0, sticky="w", padx=(0, PADX), pady=PADY
        )
        ttk.Entry(entete, textvariable=self.var_nom).grid(
            row=0, column=1, columnspan=2, sticky="ew", pady=PADY
        )

        ttk.Label(entete, text="Cible :").grid(
            row=1, column=0, sticky="w", padx=(0, PADX), pady=PADY
        )
        ttk.Combobox(
            entete,
            textvariable=self.var_cible,
            values=list(CIBLES_DISPONIBLES),
            state="readonly",
        ).grid(row=1, column=1, sticky="ew", pady=PADY)

        ttk.Label(entete, text="Type de scénario :").grid(
            row=2, column=0, sticky="w", padx=(0, PADX), pady=PADY
        )
        combo_type = ttk.Combobox(
            entete,
            textvariable=self.var_type_scenario,
            values=list(LIBELLE_TYPE_SCENARIO.values()),
            state="readonly",
        )
        combo_type.grid(row=2, column=1, sticky="ew", pady=PADY)
        combo_type.bind("<<ComboboxSelected>>", lambda _evt: self._reconstruire_champs_parametres())

        ttk.Label(entete, text="Backend :").grid(
            row=3, column=0, sticky="w", padx=(0, PADX), pady=PADY
        )
        combo_backend = ttk.Combobox(
            entete,
            textvariable=self.var_backend,
            values=list(LIBELLE_BACKEND.values()),
            state="readonly",
        )
        combo_backend.grid(row=3, column=1, sticky="ew", pady=PADY)
        if self._on_backend_change is not None:
            combo_backend.bind("<<ComboboxSelected>>", lambda _evt: self._on_backend_change())

    def _type_scenario_selectionne(self) -> TypeScenario:
        return TYPE_SCENARIO_PAR_LIBELLE[self.var_type_scenario.get()]

    def obtenir_backend(self) -> Backend:
        return BACKEND_PAR_LIBELLE[self.var_backend.get()]

    def _reconstruire_champs_parametres(self) -> None:
        for widget in self.frame_parametres.winfo_children():
            widget.destroy()
        self._widgets_parametres.clear()
        self._var_parametres_bool.clear()

        type_scenario = self._type_scenario_selectionne()
        scenario_vide = ScenarioTest(nom="", cible="", type_scenario=type_scenario, parametres={})
        champs_requis = valider_parametres(scenario_vide)

        for ligne, nom_champ in enumerate(champs_requis):
            ttk.Label(self.frame_parametres, text=f"{nom_champ} :").grid(
                row=ligne, column=0, sticky="w", padx=(0, PADX), pady=PADY
            )

            if nom_champ in CHAMPS_BOOLEENS:
                variable_bool = tk.BooleanVar(value=True)
                ttk.Checkbutton(
                    self.frame_parametres,
                    variable=variable_bool,
                    bootstyle="success-round-toggle",
                ).grid(row=ligne, column=1, sticky="w", pady=PADY)
                self._var_parametres_bool[nom_champ] = variable_bool
                continue

            variable = tk.StringVar()
            ttk.Entry(self.frame_parametres, textvariable=variable).grid(
                row=ligne, column=1, sticky="ew", pady=PADY
            )
            if nom_champ in CHAMPS_LISTE:
                ttk.Label(
                    self.frame_parametres,
                    text="(valeurs séparées par des virgules)",
                    bootstyle="secondary",
                ).grid(row=ligne, column=2, sticky="w", padx=(PADX, 0))
            self._widgets_parametres[nom_champ] = variable

    def obtenir_cible(self) -> CibleEmbarquee:
        return CIBLES_DISPONIBLES[self.var_cible.get()]()

    def obtenir_scenario(self) -> ScenarioTest:
        parametres: dict[str, object] = {}

        for nom_champ, variable in self._widgets_parametres.items():
            valeur_brute = variable.get().strip()
            if not valeur_brute:
                # Champ laissé vide : on ne le déclare pas dans parametres,
                # pour que valider_parametres() le signale comme manquant.
                continue
            if nom_champ in CHAMPS_LISTE:
                parametres[nom_champ] = [
                    _convertir_valeur(v.strip()) for v in valeur_brute.split(",") if v.strip()
                ]
            elif nom_champ in CHAMPS_NUMERIQUES:
                parametres[nom_champ] = _convertir_valeur(valeur_brute)
            else:
                parametres[nom_champ] = valeur_brute

        for nom_champ, variable_bool in self._var_parametres_bool.items():
            parametres[nom_champ] = variable_bool.get()

        return ScenarioTest(
            nom=self.var_nom.get().strip(),
            cible=self.var_cible.get(),
            type_scenario=self._type_scenario_selectionne(),
            parametres=parametres,
        )
