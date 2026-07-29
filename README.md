# Pipeline d'optimisation d'infrastructure technique

Petit pipeline en 5 étapes qui prend des logs d'infra au format JSON, calcule des
indicateurs dessus, repère les métriques qui dépassent des seuils, demande à un LLM
de proposer des actions correctives, et sort tout ça dans un `output.json` qui suit
le schéma imposé par l'énoncé.

## Comment ça marche

```
ingest → analyze → detect → recommend → export
```

Chaque étape est un nœud LangGraph (`nodes/ingest.py`, `nodes/analyze.py`,
`nodes/detect.py`, `nodes/recommend.py`, `nodes/export.py`), câblés dans
[graph.py](graph.py) via `StateGraph`. Le passage de données entre les nœuds se fait
par un seul état partagé, typé dans [state.py](state.py) (`TypedDict`) : chaque nœud
lit ce dont il a besoin et ajoute ses propres résultats dedans, sans jamais toucher à
ce que les nœuds précédents ont produit.

J'ai pris LangGraph plutôt que d'enchaîner 5 fonctions à la main surtout pour la
lisibilité du graphe (le pipeline est explicite d'un coup d'œil) et parce que ça
laisse la porte ouverte à des branches conditionnelles plus tard sans tout réécrire.

Ce que fait chaque nœud, en deux mots :

- **Ingestion** — lit `data/rapport.json`, vire les entrées où il manque un champ
  obligatoire (y compris dans `service_status`).
- **Analyse** — moyenne/min/max sur les métriques dont on a réellement besoin après
  (les 5 champs d'`insights` du schéma + `disk_usage`/`temperature_celsius` pour la
  détection). Pas de stats calculées pour rien sur des champs jamais utilisés.
- **Détection** — un dictionnaire de seuils, un point c'est tout :
  ```python
  THRESHOLDS = {
      "cpu_usage": 80, "memory_usage": 80, "latency_ms": 200,
      "disk_usage": 85, "error_rate": 0.05, "temperature_celsius": 75,
  }
  ```
  Si le max observé dépasse le seuil → anomalie. La sévérité vient d'un seul calcul
  générique (`valeur / seuil`) réutilisé pour toutes les métriques plutôt que 6 règles
  différentes.
- **Recommandation** — envoie les insights et les anomalies (en texte lisible, pas les
  500 logs bruts) à Gemini, qui répond en JSON avec une action par anomalie. Le prompt
  est dans `prompts/recommendation.txt`.
- **Export** — assemble les 5 clés du schéma et écrit `output.json`. Aucune logique
  métier ici, juste du formatage.

## Quelques choix qui méritent une explication

Détection par seuils plutôt que par ML : pour une PME, un système transparent et
explicable vaut mieux qu'un modèle entraîné qu'il faudrait justifier. Les seuils sont
faciles à ajuster si besoin.

Le `timestamp` du rapport et le `service_status_summary` sont basés sur l'entrée de
log la plus récente, pas sur une moyenne, ça représente un "état actuel", contrairement
aux `insights` qui eux sont bien agrégés sur les 500 entrées du fichier.

Le nœud LLM utilise Gemini (`gemini-flash-latest`, l'alias qui pointe vers le modèle
flash du moment pour éviter les dépréciations de version). `GEMINI_API_KEY` est requis,
clé gratuite sur [Google AI Studio](https://aistudio.google.com/apikey).

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

```bash
export GEMINI_API_KEY="..."
python app.py --input data/rapport.json --output output.json
```

## Format d'entrée / sortie

Entrée : `data/rapport.json`, un tableau de logs JSON (un objet par intervalle de
mesure, champs décrits dans l'énoncé).

Sortie : `output.json` conforme au schéma `timestamp / insights / anomalies /
recommendations / service_status_summary`.
