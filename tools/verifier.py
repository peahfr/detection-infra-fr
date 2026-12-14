#!/usr/bin/env python3
"""Verifie la structure du depot : regles Sigma, YAML, JSON et requetes KQL.

Usage : python3 tools/verifier.py   (code retour 0 si tout est correct)
Dependance : PyYAML.
"""
import glob
import json
import os
import re
import sys

import yaml

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
NIVEAUX = {"informational", "low", "medium", "high", "critical"}
erreurs = []


def chemin(*parties):
    return os.path.join(RACINE, *parties)


def verifier_sigma():
    ids = {}
    fichiers = sorted(glob.glob(chemin("detections", "sigma", "*.yml")))
    if not fichiers:
        erreurs.append("aucune regle Sigma trouvee")
    for f in fichiers:
        nom = os.path.basename(f)
        try:
            regle = yaml.safe_load(open(f, encoding="utf-8"))
        except yaml.YAMLError as e:
            erreurs.append(f"{nom} : YAML invalide ({e})")
            continue
        for champ in ("title", "id", "description", "logsource", "detection", "level", "tags"):
            if champ not in regle:
                erreurs.append(f"{nom} : champ manquant « {champ} »")
        if not UUID.match(str(regle.get("id", ""))):
            erreurs.append(f"{nom} : id qui n'est pas un UUID")
        if regle.get("id") in ids:
            erreurs.append(f"{nom} : id deja utilise par {ids[regle['id']]}")
        ids[regle.get("id")] = nom
        if regle.get("level") not in NIVEAUX:
            erreurs.append(f"{nom} : niveau inconnu « {regle.get('level')} »")
        detection = regle.get("detection") or {}
        if "condition" not in detection:
            erreurs.append(f"{nom} : detection sans condition")
        if not any(str(t).startswith("attack.t") for t in regle.get("tags", [])):
            erreurs.append(f"{nom} : aucune technique ATT&CK dans les tags")
    return len(fichiers)


def verifier_yaml_json():
    n = 0
    for f in glob.glob(chemin("monitoring", "**", "*.yml"), recursive=True):
        n += 1
        try:
            yaml.safe_load(open(f, encoding="utf-8"))
        except yaml.YAMLError as e:
            erreurs.append(f"{os.path.relpath(f, RACINE)} : YAML invalide ({e})")
    for f in glob.glob(chemin("**", "*.json"), recursive=True):
        n += 1
        try:
            json.load(open(f, encoding="utf-8"))
        except ValueError as e:
            erreurs.append(f"{os.path.relpath(f, RACINE)} : JSON invalide ({e})")
    return n


def verifier_alertes():
    regles = yaml.safe_load(open(chemin("monitoring", "prometheus", "alertes.yml"), encoding="utf-8"))
    n = 0
    for groupe in regles.get("groups", []):
        for r in groupe.get("rules", []):
            n += 1
            for champ in ("alert", "expr", "for"):
                if champ not in r:
                    erreurs.append(f"alertes.yml : regle sans « {champ} »")
    return n


def verifier_kql():
    fichiers = sorted(glob.glob(chemin("detections", "kql", "*.kql")))
    for f in fichiers:
        texte = open(f, encoding="utf-8").read()
        for ouvrant, fermant in ("()", "[]"):
            if texte.count(ouvrant) != texte.count(fermant):
                erreurs.append(f"{os.path.basename(f)} : « {ouvrant}{fermant} » desequilibres")
    return len(fichiers)


def verifier_mapping():
    texte = open(chemin("mapping", "mapping-attaque-detection.md"), encoding="utf-8").read()
    for ref in sorted(set(re.findall(r"`((?:sigma|kql|fortinet|journaux-bruts)/[^`]+)`", texte))):
        cible = chemin(ref) if ref.startswith("journaux-bruts/") else chemin("detections", ref)
        if not os.path.exists(cible):
            erreurs.append(f"mapping : fichier cite introuvable « {ref} »")


def main():
    sigma = verifier_sigma()
    fichiers = verifier_yaml_json()
    alertes = verifier_alertes()
    kql = verifier_kql()
    verifier_mapping()
    if erreurs:
        print("\n".join("ERREUR " + e for e in erreurs))
        return 1
    print(f"OK : {sigma} regles Sigma, {kql} requetes KQL, {alertes} alertes, {fichiers} fichiers YAML/JSON")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
