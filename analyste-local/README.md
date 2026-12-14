# Analyste local — triage défensif par IA locale

Une couche d'analyse qui tourne **en local sur une carte 16 Go** (type RTX 5060
Ti) et sert d'analyste SOC de niveau 1 : elle lit une alerte, la classe, la mappe
sur MITRE ATT&CK, propose des pistes de corrélation et des actions de
vérification. Aucune donnée ne sort de l'infrastructure.

## Le modèle : interchangeable, Qwen2.5 par défaut

Le script parle à n'importe quel endpoint OpenAI-compatible : le modèle est un
choix, pas une dépendance. Par défaut on utilise **Qwen2.5-14B-Instruct**
(Alibaba), sous licence **Apache 2.0**, open-weight et sans restriction d'usage.
Il produit un JSON fiable, ce qui convient au triage structuré.

Important pour la souveraineté : le modèle tourne **en local, hors ligne**. Sa
provenance ne change rien à la confidentialité des données, puisque rien ne
quitte l'infrastructure — les poids sont des fichiers, ils ne « téléphonent »
pas.

Alternatives, toutes en Apache 2.0 et tenant sur 16 Go (quantifiées) :
- **Ministral 3 14B** (Mistral, 🇫🇷/🇪🇺) — multilingue français, GGUF officiels.
- **Mistral Small 3.2 24B** (🇫🇷/🇪🇺) — plus costaud, ~13,4 Go en Q4, ça serre.
- Un modèle **spécialisé cybersécurité** si vous l'acceptez malgré sa base Llama
  (licence communautaire Meta, pas purement open source).

Pour en changer, il suffit de pointer `LLM_MODELE` sur un autre nom servi par
votre endpoint.

## Servir le modèle avec vLLM

Dans la continuité du reste de la série (même moteur que l'assistant GLPI). Sur
16 Go, on sert une version quantifiée 4 bits (AWQ) ; le FP16 demanderait ~28 Go.

```bash
export VLLM_API_KEY="une-cle-longue-et-aleatoire"
vllm serve Qwen/Qwen2.5-14B-Instruct-AWQ \
  --port 8000 \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90
```

> La clé d'API de vLLM ne protège pas `/metrics` ni `/invocations` : c'est le
> pare-feu qui restreint l'accès au port, machine par machine (voir
> `../checklist-dsi.md` et le dépôt monitoring-ia).

## Lancer un triage

```bash
export LLM_BASE_URL="http://127.0.0.1:8000/v1"
export LLM_MODELE="Qwen/Qwen2.5-14B-Instruct-AWQ"
export LLM_API_KEY="une-cle-longue-et-aleatoire"

python3 triage.py exemple-alerte.json
# ou en flux : une alerte Sigma/KQL convertie en JSON, envoyee sur stdin
cat alerte.json | python3 triage.py -
```

`--dry-run` affiche le prompt sans appeler le modèle (utile pour vérifier ce qui
est envoyé). Le script n'a **aucune dépendance** (bibliothèque standard Python).

## Où ça se branche

```
Journaux ─▶ Règles (Sigma / KQL)  ─▶  alertes candidates (JSON)
                                         │
                                         ▼
                              analyste-local (Qwen2.5-14B, local)
                                         │  triage + ATT&CK + pistes
                                         ▼
                              analyste humain ─▶ SOC / remédiation
```

Les règles de `../detections/` produisent les alertes ; ce composant les trie
avant l'humain.

## Limites, honnêtement

- **L'IA ne détecte pas, elle trie.** La détection reste assurée par les règles
  et les statistiques. Le LLM ajoute du contexte et priorise ; il ne remplace ni
  les sondes ni l'analyste.
- **Pas de LLM sur chaque ligne de log.** On envoie au modèle des *alertes
  candidates*, pas le flux brut — sinon ni la carte ni le budget ne suivent.
- **Un modèle peut se tromper ou halluciner.** Le prompt lui interdit d'inventer,
  mais la validation humaine reste obligatoire. Rien n'est fermé automatiquement.
- **Squelette.** `triage.py` est un point de départ à adapter à vos formats
  d'alerte et à vos règles de corrélation.
