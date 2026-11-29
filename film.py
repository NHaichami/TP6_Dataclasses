import json
import math
from collections.abc import Iterable
from dataclasses import asdict, dataclass

NOTE_MIN = 0.0
NOTE_MAX = 10.0
ANNEE_LIMITE_CLASSIQUE = 2000


def _verifier_texte(nom: str, valeur: object) -> None:
    """Vérifie qu'une valeur est une chaîne non vide."""
    if not isinstance(valeur, str):
        raise TypeError(f"{nom} doit être une chaîne de caractères.")
    if not valeur.strip():
        raise ValueError(f"{nom} ne peut pas être vide.")


@dataclass(frozen=True, slots=True)
class Film:
    """Film immuable, comparable (par note) et sérialisable en JSON."""

    titre: str
    realisateur: str
    annee: int
    note: float

    def __post_init__(self) -> None:
        _verifier_texte("titre", self.titre)
        _verifier_texte("realisateur", self.realisateur)
        if isinstance(self.annee, bool) or not isinstance(self.annee, int):
            raise TypeError("annee doit être un entier.")
        if self.annee <= 0:
            raise ValueError("annee doit être strictement positive.")
        if isinstance(self.note, bool) or not isinstance(self.note, (int, float)):
            raise TypeError("note doit être un nombre.")
        if not math.isfinite(self.note) or not NOTE_MIN <= self.note <= NOTE_MAX:
            raise ValueError(f"note doit être comprise entre {NOTE_MIN:g} et {NOTE_MAX:g}.")
        object.__setattr__(self, "note", float(self.note))

    def to_json(self) -> str:
        """Retourne la représentation JSON complète du film."""
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_dict(cls, donnees: object) -> "Film":
        """Construit un film depuis un dictionnaire (ValueError si ce n'en est pas un)."""
        if not isinstance(donnees, dict):
            raise ValueError("Un film doit être représenté par un objet JSON.")
        return cls(**donnees)

    @classmethod
    def from_json(cls, texte: str) -> "Film":
        """Reconstitue un film depuis une chaîne JSON."""
        return cls.from_dict(json.loads(texte))

    def est_classique(self) -> bool:
        """Retourne True si le film est sorti avant 2000."""
        return self.annee < ANNEE_LIMITE_CLASSIQUE

    def __lt__(self, autre: object) -> bool:
        """Ordre naturel : par note croissante."""
        if not isinstance(autre, Film):
            return NotImplemented
        return self.note < autre.note


class Favoris:
    """Liste de films favoris, sans doublon, sérialisable en JSON."""

    def __init__(self, films: Iterable[Film] = ()) -> None:
        self._films: list[Film] = []
        for film in films:
            self.ajouter(film)

    @property
    def films(self) -> tuple[Film, ...]:
        """Films favoris dans l'ordre d'ajout (lecture seule)."""
        return tuple(self._films)

    def ajouter(self, film: Film) -> None:
        if not isinstance(film, Film):
            raise TypeError("Seuls des objets Film peuvent être ajoutés aux favoris.")
        if film in self._films:
            raise ValueError("Ce film est déjà dans les favoris.")
        self._films.append(film)

    def retirer(self, film: Film) -> None:
        try:
            self._films.remove(film)
        except ValueError:
            raise ValueError("Ce film n'est pas dans les favoris.") from None

    def trier_par_note(self, decroissant: bool = False) -> list[Film]:
        """Retourne les films triés par note (croissante par défaut)."""
        return sorted(self._films, reverse=decroissant)

    def to_json(self) -> str:
        """Sérialise tous les favoris sous forme d'une liste JSON."""
        return json.dumps([asdict(film) for film in self._films], ensure_ascii=False)

    @classmethod
    def from_json(cls, texte: str) -> "Favoris":
        """Reconstitue les favoris depuis une liste JSON de films."""
        donnees = json.loads(texte)
        if not isinstance(donnees, list):
            raise ValueError("Le JSON doit représenter une liste de films.")
        return cls(Film.from_dict(element) for element in donnees)

    def __len__(self) -> int:
        return len(self._films)

    def __iter__(self):
        return iter(self._films)

    def __contains__(self, film: object) -> bool:
        return film in self._films


def main() -> None:
    film = Film("Pulp Fiction", "Quentin Tarantino", 1994, 8.9)
    print(film.to_json())
    print(film.est_classique())

    favoris = Favoris([film])
    favoris.ajouter(Film("Inception", "Christopher Nolan", 2010, 8.8))
    favoris.ajouter(Film("Casablanca", "Michael Curtiz", 1942, 8.5))
    for favori in favoris.trier_par_note(decroissant=True):
        print(f"{favori.note:.1f} - {favori.titre}")

    rechargés = Favoris.from_json(favoris.to_json())
    print(f"{len(rechargés)} favoris rechargés")


if __name__ == "__main__":
    main()