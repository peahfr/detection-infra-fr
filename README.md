# detection-infra-fr

[![CI](https://github.com/peahfr/detection-infra-fr/actions/workflows/ci.yml/badge.svg)](https://github.com/peahfr/detection-infra-fr/actions/workflows/ci.yml)

Catalogue de détection **défensif**, en français, pour une infrastructure
classique : **Active Directory, Microsoft Entra ID / Azure, Fortinet, VM Linux et
Windows**. Pour chaque phase d'une chaîne d'attaque interne (vocabulaire MITRE
ATT&CK), le signal que votre supervision devrait remonter et la règle prête à
l'emploi — dans le format qui correspond à votre collecte de logs.

> **But du dépôt.** S'auto-évaluer et vérifier que la détection existe, qu'elle
> est collectée en continu et qu'elle est corrélée — même avec un SOC
> externalisé. Rien ici ne sert à conduire une attaque ; tout sert à la voir
> passer. Les simulations d'adversaire doivent se faire sur un périmètre autorisé
> et documenté.

## Trois options, selon votre stack

| Vous avez… | Utilisez |
|---|---|
| Microsoft Sentinel / Defender XDR | `detections/kql/` (requêtes KQL) |
| Wazuh, Elastic, Graylog, Splunk… | `detections/sigma/` (règles Sigma, convertibles) |
| Pas de SIEM central | `journaux-bruts/sans-siem.md` (journaux natifs) |

Fortinet est traité à part dans `detections/fortinet/` (log IDs et filtres
syslog), valable quelle que soit l'option.

En option, `analyste-local/` ajoute une couche d'IA **locale** (un modèle open
source — Qwen2.5-14B par défaut, interchangeable — sur une carte 16 Go, servi par
vLLM) qui trie les alertes produites par les règles : verdict, mapping ATT&CK,
pistes de corrélation. Entièrement souverain, l'IA aide au triage mais ne décide
pas. Et `monitoring/` supervise cet analyste en continu (Prometheus + Grafana +
exporteur GPU) : débit, latence, tokens, charge et VRAM de la carte, avec
7 alertes prêtes à l'emploi.

## Contenu

```
mapping/        Table centrale phase ATT&CK -> signal -> source -> regle
detections/
  sigma/        9 regles Sigma (AD, Azure, VM) - agnostiques
  kql/          6 requetes KQL (Sentinel / Defender XDR)
  fortinet/     Log IDs et filtres syslog FortiGate
journaux-bruts/ Surveiller avec les journaux natifs, sans SIEM
analyste-local/ Triage des alertes par IA locale (Qwen2.5-14B / vLLM)
monitoring/     Superviser l'analyste local : Prometheus + Grafana + GPU
checklist-dsi.md  Sondes, retention, correlation, auto-evaluation
tools/ tests/   Verification du depot et tests du triage (CI)
```

## Convertir les règles Sigma vers votre SIEM

```bash
pip install sigma-cli
sigma convert -t <cible> detections/sigma/        # ex: splunk, elasticsearch, loki
```

## Couverture

Discovery (énumération AD), Credential Access (Kerberoasting, DCSync),
Privilege Escalation / Persistence (comptes, groupes sensibles, rôles Entra
privilégiés, consentement d'applications), Initial Access (connexions Entra
atypiques, admin Fortinet), Defense Evasion (changements de configuration
Fortinet), Lateral Movement et persistance côté VM.

## Vérifier le dépôt

```bash
pip install pyyaml
python3 tools/verifier.py            # structure des règles, YAML, JSON, KQL, mapping
python3 -m unittest discover -s tests
```

Ces deux commandes tournent à chaque push (`.github/workflows/ci.yml`). Elles
contrôlent la structure, pas le comportement sur un vrai SIEM : la conversion
pySigma et l'essai sur données réelles restent à faire dans votre environnement.

## Limites connues

- **Kerberoasting** : la règle cible le RC4 (`0x17`) avec les options de ticket
  les plus courantes. Un parc déjà en AES ou une demande faite avec d'autres
  options passe à côté. Complétez par une baseline par compte (première demande
  vue pour un service donné).
- **Énumération AD** : l'événement 4662 demande un audit SACL sur l'annuaire
  (absent par défaut) et il est bruyant ; le seuil de 200 est un point de départ.
  Avec Defender for Identity, préférez la requête KQL sur `IdentityQueryEvents`.
  La règle Sigma utilise l'ancienne syntaxe d'agrégation, que certains backends
  pySigma ne convertissent pas.
- **Groupes sensibles** : la règle compare des noms de groupes. Un groupe
  renommé ou imbriqué lui échappe ; les RID (`-512`, `-519`…) sont plus fiables.
- **Connexion à risque** : `RiskLevelDuringSignIn` suppose Entra ID P2. Sans
  cette licence, gardez le filtre par pays de la requête KQL.
- **Analyste local** : les champs d'une alerte viennent des journaux et peuvent
  être choisis par un attaquant. Le script les encadre par des balises à
  identifiant aléatoire et le prompt les traite comme des données. Cela réduit
  le risque d'injection, sans le supprimer : rien n'est fermé sans un humain.

## Avertissement de version

Les noms de tables et de champs évoluent (schéma Sentinel legacy vs AMA ;
`EntraIdSignInEvents` en préversion côté Defender XDR). **Vérifiez toujours le nom
de la table sur votre tenant avant de déployer.** Les seuils (`> 200`, etc.)
doivent être calibrés sur la baseline de votre environnement.

## Licences

- Contenu et documentation : **CC BY-SA 4.0**
- Règles et extraits de code : **MIT**

Fait pour la série « IA locale pour le support IT ». Dépôts liés :
[glpi-kb-fr](https://github.com/peahfr/glpi-kb-fr) ·
[monitoring-ia](https://github.com/peahfr/monitoring-ia)
