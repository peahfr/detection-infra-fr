# Monitoring — superviser l'analyste local (vLLM + GPU)

Prometheus + Grafana pour surveiller en continu l'IA locale de triage
(`analyste-local/`, Qwen2.5-14B servi par vLLM) et la carte graphique qui la
porte. Même approche que le dépôt
[monitoring-ia](https://github.com/peahfr/monitoring-ia) : budget zéro licence,
tout en local, aucune donnée de ticket ni de prompt dans les métriques (ce sont
des compteurs et des durées).

## Démarrer

```bash
cp .env.example .env   # définir GRAFANA_ADMIN_PASSWORD
docker compose up -d
```

- Grafana : http://127.0.0.1:3000 (tableau de bord « Analyste local » provisionné)
- Prometheus : http://127.0.0.1:9090

> Les ports sont publiés sur `127.0.0.1` uniquement. Sous Docker, les ports
> publiés contournent UFW : exposez-les machine par machine via le pare-feu si
> Grafana doit être accessible depuis un poste de supervision.

## Ce qu'on collecte

vLLM expose déjà ses métriques sur `/metrics` — rien à installer côté modèle.
Prometheus les récupère toutes les 15 s ; un exporteur ajoute la carte graphique.

| Source | Métriques utilisées |
|---|---|
| vLLM (`vllm:`) | `num_requests_running`, `num_requests_waiting`, `time_to_first_token_seconds`, `prompt_tokens_total`, `generation_tokens_total`, `request_success_total`, `num_preemptions_total` |
| GPU (`nvidia_smi_`) | `utilization_gpu_ratio`, `memory_used_bytes`, `memory_total_bytes`, `power_draw_watts`, `temperature_gpu` |

## Le tableau de bord

Requêtes en cours et en file d'attente, débit (requêtes/min), délai avant le
premier token (p50/p95), tokens lus et générés par seconde, et côté carte :
charge, VRAM, température, puissance.

## Les 7 alertes (`prometheus/alertes.yml`)

- **vLLMInjoignable** — l'analyste ne répond plus.
- **FileAttenteElevee** — plus de 5 requêtes en attente → décaler les traitements de masse hors heures ouvrées.
- **LatenceTTFTElevee** — TTFT p95 > 5 s → prompts trop longs, profiter du cache.
- **GpuSature** — charge GPU > 95 %.
- **VramElevee** — VRAM > 90 % → risque d'OOM.
- **GpuChaud** — carte > 85 °C.
- **PreemptionsActives** — pression sur le cache KV.

## À adapter

- Dans `prometheus/prometheus.yml`, remplacez `host.docker.internal:8000` par
  l'adresse de votre serveur vLLM, et `:9835` par celle de l'exporteur GPU.
- Selon la version de vLLM, la métrique de cache KV peut s'appeler
  `vllm:gpu_cache_usage_perc` ou `vllm:kv_cache_usage_perc` : vérifiez sur votre
  `/metrics`. Les noms de métriques évoluent d'une version à l'autre.
- L'exporteur GPU (`utkuozdemir/nvidia_gpu_exporter`) s'installe le plus souvent
  directement sur l'hôte qui porte la carte ; le service Docker fourni suppose un
  déploiement tout-en-un avec accès GPU.
