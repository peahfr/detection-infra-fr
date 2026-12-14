# Sans SIEM central — surveiller avec les journaux natifs

Beaucoup de DSI n'ont pas (encore) de SIEM centralisé. On peut déjà voir
l'essentiel avec les journaux natifs, à condition qu'ils soient **activés,
conservés assez longtemps et consultés**. Ce volet liste quoi activer et quoi
regarder, sans aucun outil payant.

## Windows / Active Directory

Les événements ci-dessous sont dans le journal **Sécurité** des contrôleurs de
domaine (ou des serveurs concernés). Activez l'audit avancé par GPO.

| Event ID | Journal | Signification | À surveiller |
|---|---|---|---|
| 4768 | Sécurité (DC) | Ticket Kerberos (TGT) demandé | Volume anormal, RC4 |
| 4769 | Sécurité (DC) | Ticket de service (TGS) demandé | **RC4 `0x17`** → Kerberoasting |
| 4771 | Sécurité (DC) | Échec de pré-authentification Kerberos | Rafales → spraying |
| 4720 | Sécurité (DC) | Compte créé | Hors process RH |
| 4728 / 4732 / 4756 | Sécurité (DC) | Ajout à un groupe (global / local / universel) | Groupes à privilège |
| 4662 | Sécurité (DC) | Accès à un objet d'annuaire | DCSync, énumération massive |
| 4624 (type 3) | Sécurité | Ouverture de session réseau | Trafic est-ouest inhabituel |
| 4625 | Sécurité | Échec d'ouverture de session | Brute force / spraying |
| 7045 | Système | Nouveau service installé | Persistance / latéral |
| 4697 | Sécurité | Service installé (audité) | Persistance |
| 4698 | Sécurité | Tâche planifiée créée | Persistance |

### Repérer le Kerberoasting à la main (PowerShell sur un DC)

```powershell
Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4769} -MaxEvents 5000 |
  Where-Object { $_.Message -match 'Type de chiffrement\s*:\s*0x17' -and
                 $_.Message -notmatch '\$@' } |
  Select-Object TimeCreated,
    @{n='Compte';e={ ($_.Message -split "`n" | Select-String 'Nom du compte').ToString() }}
```

> Les libellés varient selon la langue de l'OS (« Type de chiffrement » /
> « Ticket Encryption Type »). Adaptez le motif à votre installation.

## Linux (VM)

Sans agent, surveillez :

- `/var/log/auth.log` ou `/var/log/secure` : échecs SSH, `sudo`, nouvelles clés
  autorisées.
- `journalctl -u ssh` et `last` / `lastb` : connexions et échecs.
- `auditd` (si installé) : exécutions, modifications de `/etc/passwd`,
  `/etc/sudoers`, nouveaux services systemd.
- `crontab -l` par utilisateur et `/etc/cron.*` : persistance.

```bash
# Rafale d'echecs SSH par IP source (derniere journee)
grep "Failed password" /var/log/auth.log | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn | head
```

## Fortinet

Voir `../detections/fortinet/filtres-fortigate.md`. Sans SIEM, un simple serveur
syslog (rsyslog) qui archive les logid d'administration et de configuration suffit
à garder une trace consultable.

## Déplacement latéral est-ouest

C'est le plus difficile à voir sans outil réseau. Deux approches gratuites :

- journaux pare-feu interne / micro-segmentation : toute connexion entre deux VM
  qui ne se parlent jamais en temps normal ;
- Windows 4624 type 3 : ouvertures de session réseau entre postes/serveurs
  inhabituelles.

> Le point clé : établir d'abord une **baseline** de ce qui est normal. Sans
> référence, aucune de ces sources ne « saute aux yeux ».
