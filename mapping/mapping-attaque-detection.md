# Mapping attaque → détection

Pour chaque phase d'une chaîne d'attaque interne (vocabulaire MITRE ATT&CK), le
signal que votre supervision devrait remonter, la source de log qui le porte, et
l'emplacement de la règle prête à l'emploi dans ce dépôt.

> L'objectif est **défensif** : s'auto-évaluer et vérifier que la détection
> existe, qu'elle est collectée en continu et qu'elle est corrélée. Rien ici ne
> sert à conduire une attaque ; tout sert à la voir passer.

## Active Directory (cœur du SI)

| Phase ATT&CK | Signal attendu | Source de log | Règle |
|---|---|---|---|
| Reconnaissance / Discovery (T1087, T1069) | Énumération massive d'objets AD (utilisateurs, groupes, SPN) — typique de BloodHound/SharpHound | DC : 4662 ; Defender for Identity : `IdentityQueryEvents` | `sigma/ad-enumeration.yml`, `kql/ad-enumeration.kql` |
| Credential Access (T1558.003) | Kerberoasting : demandes de tickets TGS en chiffrement RC4 (`0x17`) | DC : 4769 | `sigma/ad-kerberoasting.yml`, `kql/ad-kerberoasting.kql` |
| Persistence / Priv. Esc. (T1098, T1136) | Création de compte, ajout à un groupe sensible (Domain Admins, Enterprise Admins…) | DC : 4720, 4728, 4732, 4756 | `sigma/ad-compte-cree.yml`, `sigma/ad-groupe-sensible.yml`, `kql/ad-groupe-sensible.kql` |
| Credential Access (T1003.006) | Réplication DCSync demandée par un principal non-DC | DC : 4662 (GUID de réplication) | `sigma/ad-dcsync.yml` |

## Microsoft Entra ID / Azure (plan d'identité)

| Phase ATT&CK | Signal attendu | Source de log | Règle |
|---|---|---|---|
| Initial Access (T1078.004) | Connexion depuis une localisation/un horaire atypique, voyage impossible | `SigninLogs`, `AADNonInteractiveUserSignInLogs` | `sigma/azure-connexion-anormale.yml`, `kql/azure-connexion-anormale.kql` |
| Privilege Escalation (T1098.003) | Attribution d'un rôle privilégié (y compris PIM, y compris à un service principal) | `AuditLogs` | `sigma/azure-role-privilegie.yml`, `kql/azure-role-privilegie.kql` |
| Persistence (T1098.001, T1528) | Consentement à une application / ajout de credentials sur un service principal | `AuditLogs` | `sigma/azure-consentement-application.yml`, `kql/azure-consentement-application.kql` |

## Fortinet (périmètre)

| Phase ATT&CK | Signal attendu | Source de log | Règle |
|---|---|---|---|
| Initial Access / Defense Evasion (T1190, T1562) | Connexion administrateur, surtout hors fenêtre de maintenance | logid `0100032001` (succès), `0100032002` (échec) | `fortinet/filtres-fortigate.md` |
| Defense Evasion (T1562.004) | Modification de règle / d'objet de configuration | logid `44544`–`44547`, `32102`, `32104` | `fortinet/filtres-fortigate.md` |
| Command & Control (T1572) | Nouveau tunnel VPN / IPsec, nouvel accès distant | logid VPN (`0101…`) | `fortinet/filtres-fortigate.md` |

## VM Linux / Windows (rebonds)

| Phase ATT&CK | Signal attendu | Source de log | Règle |
|---|---|---|---|
| Execution / Persistence (T1543, T1053) | Nouveau service, nouvelle tâche planifiée | Windows : 7045, 4697, 4698 ; Linux : systemd, cron, auditd | `sigma/vm-service-cree.yml` |
| Lateral Movement (T1021) | Trafic est-ouest inhabituel entre machines qui ne communiquent jamais | NetFlow / pare-feu interne / 4624 type 3 | `journaux-bruts/sans-siem.md` |

## Note de version

Les noms de tables et de champs évoluent. Sous Sentinel, le schéma dépend du
connecteur (legacy vs AMA) : `TicketEncryptionType` peut devoir être extrait de
`EventData`. Sous Defender XDR, `EntraIdSignInEvents` (préversion, successeur de
`AADSignInEventsBeta`) coexiste avec l'ancienne table. Vérifiez toujours le nom
de la table sur votre tenant avant de déployer une règle.
