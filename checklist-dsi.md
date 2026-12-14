# Checklist DSI — surveillance continue d'un SI

À utiliser en auto-évaluation, même (surtout) avec un SOC externalisé. Le SOC
traite les signaux que vous lui envoyez ; leur existence, leur collecte et leur
rétention restent de votre responsabilité.

## 1. Quelles sondes ?

- [ ] Contrôleurs de domaine : audit avancé activé par GPO (Kerberos, gestion
      des comptes et des groupes, accès annuaire).
- [ ] Entra ID : `SigninLogs` + `AuditLogs` (et non-interactifs) exportés vers un
      espace Log Analytics ou un Event Hub.
- [ ] Fortinet : syslog avec `set event enable` (sinon pas d'admin ni de config).
- [ ] VM Windows : journaux Système + Sécurité remontés (au moins les DC et les
      serveurs sensibles).
- [ ] VM Linux : `auth.log`/`secure` + `auditd` sur les machines exposées.
- [ ] Réseau : au moins les journaux du pare-feu interne pour l'est-ouest.

## 2. Quelle rétention ?

- [ ] Logs de sécurité conservés **au minimum 90 jours** en ligne, 1 an archivés
      (un Kerberoasting discret peut précéder l'incident de plusieurs semaines).
- [ ] Rétention vérifiée côté SOC **et** côté interne (double conservation).
- [ ] Horloges synchronisées (NTP) sur toute l'infra — sans quoi la corrélation
      est faussée.

## 3. Quoi corréler ?

- [ ] Connexion admin Fortinet **+** changement de règle dans la foulée.
- [ ] Énumération AD **+** Kerberoasting **+** ajout à un groupe sensible (chaîne
      d'élévation classique).
- [ ] Connexion Entra ID à risque **+** attribution de rôle privilégié.
- [ ] Création de compte **+** ajout immédiat à un groupe d'administration.

## 4. Quoi garder en interne vs externaliser au SOC ?

- [ ] Le SOC reçoit les signaux normalisés et corrélés ; vous gardez la **source
      brute** et la main sur les sondes.
- [ ] Vous définissez les fenêtres de maintenance et les listes blanches (comptes
      de service, applications legacy en RC4, scanners de conformité).
- [ ] Vous testez régulièrement que le signal arrive vraiment jusqu'au SOC
      (injection d'un événement témoin, et vérification de sa remontée).

## 5. S'auto-évaluer

- [ ] Simulation d'adversaire périodique (Atomic Red Team pour générer les
      techniques, en périmètre autorisé) pour valider que chaque règle de ce
      dépôt déclenche bien.
- [ ] Après chaque test : « quelles commandes ont été passées, et lesquelles
      a-t-on vues ? » Les trous de visibilité sont le vrai livrable.
- [ ] Revue trimestrielle des règles : les noms de tables et de champs changent
      d'une version à l'autre.
