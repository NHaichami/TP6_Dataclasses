import json
import math
from collections import namedtuple
from dataclasses import asdict, dataclass, replace


def _verifier_texte(nom: str, valeur: object) -> None:
    """Vérifie qu'une valeur est une chaîne non vide."""
    if not isinstance(valeur, str):
        raise TypeError(f"{nom} doit être une chaîne de caractères.")
    if not valeur.strip():
        raise ValueError(f"{nom} ne peut pas être vide.")


@dataclass(frozen=True, slots=True)
class Livre:
    """Livre immuable, comparable (par prix) et sérialisable en JSON."""

    titre: str
    auteur: str
    annee: int
    prix: float

    def __post_init__(self) -> None:
        _verifier_texte("titre", self.titre)
        _verifier_texte("auteur", self.auteur)
        if isinstance(self.annee, bool) or not isinstance(self.annee, int):
            raise TypeError("annee doit être un entier.")
        if self.annee <= 0:
            raise ValueError("annee doit être strictement positive.")
        if isinstance(self.prix, bool) or not isinstance(self.prix, (int, float)):
            raise TypeError("prix doit être un nombre.")
        if not math.isfinite(self.prix) or self.prix < 0:
            raise ValueError("prix doit être un nombre positif ou nul.")
        # Normalisation du type : object.__setattr__ est la méthode standard
        # pour initialiser un champ d'une dataclass figée.
        object.__setattr__(self, "prix", float(self.prix))

    def to_json(self) -> str:
        """Retourne la représentation JSON du livre."""
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, texte: str) -> "Livre":
        """Reconstitue un livre depuis une chaîne JSON.

        Lève ValueError si le JSON est invalide ou n'est pas un objet,
        et TypeError si des champs manquent, sont inconnus ou mal typés.
        """
        donnees = json.loads(texte)
        if not isinstance(donnees, dict):
            raise ValueError("Le JSON doit représenter un objet.")
        return cls(**donnees)

    def promo(self, prix_reduit: float) -> "Livre":
        """Retourne un nouveau livre au prix modifié, sans toucher à l'original."""
        return replace(self, prix=prix_reduit)

    def __lt__(self, autre: object) -> bool:
        """Ordre naturel : par prix croissant."""
        if not isinstance(autre, Livre):
            return NotImplemented
        return self.prix < autre.prix


# Comparaison pédagogique : la même structure avec un namedtuple.
# Immuable lui aussi, mais sans validation, et comparé champ par champ.
LivreTuple = namedtuple("LivreTuple", ["titre", "auteur", "annee", "prix"])


def main() -> None:
    livre = Livre("1984", "George Orwell", 1949, 9.90)
    print(livre.to_json())

    reduit = livre.promo(5.5)
    print(reduit.to_json())
    print(livre.prix)
    print(Livre.from_json(livre.to_json()) == livre)

    catalogue = [
        Livre("Le Petit Prince", "Antoine de Saint-Exupéry", 1943, 12.5),
        livre,
        Livre("Dune", "Frank Herbert", 1965, 7.2),
    ]
    for exemplaire in sorted(catalogue):
        print(f"{exemplaire.prix:.2f} € - {exemplaire.titre}")

    print(f"Attribut __dict__ présent : {hasattr(livre, '__dict__')}")


if __name__ == "__main__":
    main()