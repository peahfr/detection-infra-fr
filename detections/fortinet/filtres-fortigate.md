# Fortinet FortiGate — signaux à surveiller

Les événements d'administration et de configuration sont les plus utiles côté
défense. Attention : par défaut, le filtre syslog peut ne pas remonter les
événements d'administration — vérifiez `config log syslogd filter`.

## Log IDs à alerter

| logid | Signification | Phase |
|---|---|---|
| `0100032001` | Connexion administrateur réussie | Accès — à corréler avec la fenêtre de maintenance |
| `0100032002` | Connexion administrateur échouée | Accès / brute force |
| `32102` | Changement de configuration (général) | Defense Evasion |
| `32104` | Changement de configuration via la GUI | Defense Evasion |
| `32103` | Mise à jour / changement de firmware | Defense Evasion |
| `44544` | Changement de chemin de configuration | Defense Evasion |
| `44545` | Changement d'objet de configuration | Defense Evasion |
| `44546` | Changement d'attribut (global/système) | Defense Evasion |
| `44547` | Changement d'objet + attribut | Defense Evasion |
| `32565` | Restauration de configuration | Defense Evasion |

## Exemples de logs

```
date=... logid="0100032001" type="event" subtype="system" level="information"
  logdesc="Admin login successful" user="admin" ui="https(10.32.98.8)"
  action="login" status="success" profile="super_admin"
```

```
logid="0100044547" type="event" subtype="system" cfgpath="firewall.policy"
  cfgobj="8" cfgattr="dstintf[port1->port2]" msg="Edit firewall.policy 8"
```

## Ce qu'il faut capter en priorité

- **Connexion admin hors fenêtre de maintenance** (`0100032001`) : corréler
  `user`, `srcip` et l'heure. Une session admin la nuit mérite une alerte.
- **Rafale d'échecs** (`0100032002`) puis un succès : signature de brute force.
- **Modification de règle pare-feu** (famille `44544`–`44547`, `cfgpath` =
  `firewall.policy`) : toute règle « any/any » ou toute ouverture vers
  l'extérieur doit remonter immédiatement.
- **Nouveau tunnel VPN / IPsec** : surveiller la création d'interfaces VPN et les
  événements de phase 1/phase 2 — un canal d'exfiltration discret.
- **Changement de firmware** (`32103`) non planifié.

## Exemple de filtre syslog (remonter les événements système)

```
config log syslogd filter
    set severity information
    set forward-traffic enable
    set local-traffic enable
    set event enable
end
```

> Sans `set event enable`, les connexions administrateur et les changements de
> configuration peuvent ne jamais atteindre votre SIEM — c'est le trou le plus
> fréquent.
