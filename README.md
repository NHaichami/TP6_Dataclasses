# TP6_Dataclasses
# Lab : Dataclasses en Python

## Objectif pédagogique

Comprendre le décorateur `@dataclass` pour définir simplement des classes
d'enregistrement : immuabilité (`frozen=True`), optimisation mémoire
(`slots=True`), comparaison, validation, sérialisation JSON et comparaison avec
`namedtuple`.

## Structure du projet

```
lab_dataclasses/
├── livre.py         # Exercice 1 : Livre, LivreTuple (comparaison namedtuple)
├── test_livre.py    # Exercice 1 : tests
├── film.py          # Exercice 2 : Film, Favoris
├── test_film.py     # Exercice 2 : tests
└── README.md
```

## Prérequis

- Python 3.10 ou supérieur (`slots=True` n'existe pas avant)
- Aucune bibliothèque externe (modules standard uniquement)

## Exercice 1 : Catalogue de livres

**Fichiers :** `livre.py`, `test_livre.py`

### Conception

- `Livre` : `@dataclass(frozen=True, slots=True)` avec `titre`, `auteur`,
  `annee`, `prix`.
- `__post_init__` valide les champs : types (`TypeError`) et valeurs
  (`ValueError`) ; le prix est converti en `float`.
- `to_json()` utilise `asdict` et `ensure_ascii=False` pour conserver les accents.

### Extensions réalisées

1. `promo(prix_reduit)` : retourne un nouveau livre (via `dataclasses.replace`)
   sans modifier l'original.
2. `Livre.from_json(texte)` : reconstitue un livre depuis une chaîne JSON.
3. Ordre naturel par prix croissant : `__lt__` compare les prix, donc
   `sorted`, `min` et `max` fonctionnent. L'option `order=True` n'est pas
   utilisée car elle comparerait d'abord les titres.

### Dataclass ou namedtuple

| Critère                | `@dataclass(frozen=True, slots=True)` | `namedtuple`                          |
|------------------------|----------------------------------------|----------------------------------------|
| Immuabilité            | Oui                                    | Oui                                    |
| Validation des champs  | Oui (`__post_init__`)                  | Non                                    |
| Méthodes personnalisées| Naturel (dans la classe)               | Possible via une sous-classe           |
| Égalité                | Uniquement avec le même type           | Égal à n'importe quel tuple identique  |
| Comparaison par défaut | Choisie par le développeur             | Champ par champ (titre en premier)     |
| Mémoire                | Faible avec `slots=True`               | Faible (basé sur `tuple`)              |
| Dépaquetage / indexation| Non                                   | Oui                                    |

### Exécution

```
python livre.py
```

```
{"titre": "1984", "auteur": "George Orwell", "annee": 1949, "prix": 9.9}
```

(suivi de la démonstration des extensions)

## Exercice 2 : Classe Film

**Fichiers :** `film.py`, `test_film.py`

### Conception

- `Film` : `@dataclass(frozen=True, slots=True)` avec `titre`, `realisateur`,
  `annee`, `note` (float de 0 à 10, bornes incluses).
- `to_json()` : représentation JSON complète.
- `est_classique()` : `True` si l'année est strictement antérieure à 2000.

### Extensions réalisées

1. Ordre naturel par note croissante (`__lt__`).
2. `Film.from_json(texte)` (et `Film.from_dict`) pour recharger un film.
3. `Favoris` : liste sans doublon avec `ajouter`, `retirer`,
   `trier_par_note`, `to_json` et `from_json` pour plusieurs films.

### Exécution

```
python film.py
```

```
{"titre": "Pulp Fiction", "realisateur": "Quentin Tarantino", "annee": 1994, "note": 8.9}
True
8.9 - Pulp Fiction
8.8 - Inception
8.5 - Casablanca
3 favoris rechargés
```

## Validation et erreurs

| Cas                                                              | Exception    |
|------------------------------------------------------------------|--------------|
| Mauvais type (`None`, texte à la place d'un nombre, booléen...)  | `TypeError`  |
| Texte vide, année <= 0, prix < 0, note hors de [0, 10], NaN, inf | `ValueError` |
| JSON invalide ou qui n'est pas un objet / une liste              | `ValueError` |
| Champ manquant ou inconnu dans le JSON                           | `TypeError`  |
| Film en double dans les favoris                                  | `ValueError` |

## Tests

| Exercice | Commande                                  |
|----------|-------------------------------------------|
| 1        | `python -m unittest test_livre -v`        |
| 2        | `python -m unittest test_film -v`         |

Tous les tests d'un coup : `python -m unittest discover -p "test*.py" -v`

Les tests couvrent : la création, les types invalides et les valeurs nulles,
les valeurs limites (note 0 et 10, année 1999 et 2000), l'immuabilité, les
`slots`, l'égalité et le hash, la sérialisation et l'aller-retour JSON, la
comparaison, les favoris et la comparaison avec `namedtuple`.

## Choix de conception

- Les noms de classes et de méthodes de l'énoncé sont conservés.
- Les objets sont immuables : toute modification passe par un nouvel objet
  (`promo`).
- Les types sont vérifiés dans `__post_init__`, car les annotations de types
  ne sont pas contrôlées à l'exécution par Python.
- Les booléens sont refusés pour les champs numériques (`True` est un `int` en Python).
