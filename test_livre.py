import dataclasses
import json
import unittest

from livre import Livre, LivreTuple


def creer(**champs) -> Livre:
    """Crée un livre valide, en remplaçant les champs donnés."""
    valeurs = {"titre": "1984", "auteur": "George Orwell", "annee": 1949, "prix": 9.90}
    valeurs.update(champs)
    return Livre(**valeurs)


class TestCreation(unittest.TestCase):
    def test_champs(self) -> None:
        livre = creer()
        self.assertEqual(livre.titre, "1984")
        self.assertEqual(livre.auteur, "George Orwell")
        self.assertEqual(livre.annee, 1949)
        self.assertEqual(livre.prix, 9.90)

    def test_prix_entier_converti_en_float(self) -> None:
        self.assertIsInstance(creer(prix=10).prix, float)

    def test_prix_zero_accepte(self) -> None:
        self.assertEqual(creer(prix=0).prix, 0.0)

    def test_types_invalides(self) -> None:
        cas = [
            {"titre": None},
            {"titre": 123},
            {"auteur": None},
            {"annee": "1949"},
            {"annee": 1949.5},
            {"annee": True},
            {"annee": None},
            {"prix": "9.9"},
            {"prix": None},
            {"prix": True},
        ]
        for champs in cas:
            with self.subTest(champs=champs):
                with self.assertRaises(TypeError):
                    creer(**champs)

    def test_valeurs_invalides(self) -> None:
        cas = [
            {"titre": ""},
            {"titre": "   "},
            {"auteur": ""},
            {"annee": 0},
            {"annee": -5},
            {"prix": -1},
            {"prix": float("nan")},
            {"prix": float("inf")},
        ]
        for champs in cas:
            with self.subTest(champs=champs):
                with self.assertRaises(ValueError):
                    creer(**champs)


class TestImmutabiliteEtSlots(unittest.TestCase):
    def test_modification_interdite(self) -> None:
        livre = creer()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            livre.prix = 1.0

    def test_ajout_dattribut_interdit(self) -> None:
        with self.assertRaises(AttributeError):
            creer().nouveau = 1

    def test_slots_actifs(self) -> None:
        livre = creer()
        self.assertFalse(hasattr(livre, "__dict__"))
        self.assertIn("prix", Livre.__slots__)


class TestEgaliteEtHash(unittest.TestCase):
    def test_egalite(self) -> None:
        self.assertEqual(creer(), creer())
        self.assertNotEqual(creer(), creer(prix=5))

    def test_hashable(self) -> None:
        self.assertEqual(len({creer(), creer()}), 1)

    def test_different_dun_tuple(self) -> None:
        self.assertNotEqual(creer(), ("1984", "George Orwell", 1949, 9.90))


class TestJson(unittest.TestCase):
    def test_sortie_attendue(self) -> None:
        self.assertEqual(
            creer().to_json(),
            '{"titre": "1984", "auteur": "George Orwell", "annee": 1949, "prix": 9.9}',
        )

    def test_caracteres_accentues_conserves(self) -> None:
        texte = creer(auteur="Antoine de Saint-Exupéry").to_json()
        self.assertIn("Saint-Exupéry", texte)
        self.assertNotIn("\\u00e9", texte)

    def test_coherent_avec_asdict(self) -> None:
        livre = creer()
        self.assertEqual(json.loads(livre.to_json()), dataclasses.asdict(livre))

    def test_aller_retour(self) -> None:
        livre = creer(auteur="Antoine de Saint-Exupéry")
        self.assertEqual(Livre.from_json(livre.to_json()), livre)

    def test_from_json_json_invalide(self) -> None:
        with self.assertRaises(ValueError):
            Livre.from_json("{pas du json")

    def test_from_json_pas_un_objet(self) -> None:
        for texte in ("[1, 2]", '"texte"', "42", "null"):
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    Livre.from_json(texte)

    def test_from_json_champ_manquant(self) -> None:
        with self.assertRaises(TypeError):
            Livre.from_json('{"titre": "1984", "auteur": "George Orwell", "annee": 1949}')

    def test_from_json_champ_inconnu(self) -> None:
        texte = json.dumps({**dataclasses.asdict(creer()), "isbn": "123"})
        with self.assertRaises(TypeError):
            Livre.from_json(texte)

    def test_from_json_type_invalide(self) -> None:
        texte = '{"titre": "1984", "auteur": "G", "annee": "1949", "prix": 9.9}'
        with self.assertRaises(TypeError):
            Livre.from_json(texte)

    def test_from_json_valeur_nulle(self) -> None:
        texte = '{"titre": "1984", "auteur": "G", "annee": 1949, "prix": null}'
        with self.assertRaises(TypeError):
            Livre.from_json(texte)


class TestPromo(unittest.TestCase):
    def test_nouveau_livre_retourne(self) -> None:
        original = creer()
        reduit = original.promo(5.5)
        self.assertIsNot(reduit, original)
        self.assertEqual(reduit.prix, 5.5)

    def test_original_inchange(self) -> None:
        original = creer()
        original.promo(5.5)
        self.assertEqual(original.prix, 9.90)

    def test_autres_champs_conserves(self) -> None:
        reduit = creer().promo(5.5)
        self.assertEqual((reduit.titre, reduit.auteur, reduit.annee), ("1984", "George Orwell", 1949))

    def test_prix_invalide(self) -> None:
        with self.assertRaises(ValueError):
            creer().promo(-1)
        with self.assertRaises(TypeError):
            creer().promo("gratuit")


class TestComparaison(unittest.TestCase):
    def setUp(self) -> None:
        self.bon_marche = creer(titre="Dune", prix=7.2)
        self.moyen = creer(prix=9.9)
        self.cher = creer(titre="Le Petit Prince", prix=12.5)

    def test_plus_petit_plus_grand(self) -> None:
        self.assertLess(self.bon_marche, self.cher)
        self.assertGreater(self.cher, self.bon_marche)

    def test_tri_par_prix_croissant(self) -> None:
        self.assertEqual(
            sorted([self.cher, self.bon_marche, self.moyen]),
            [self.bon_marche, self.moyen, self.cher],
        )

    def test_min_max(self) -> None:
        livres = [self.cher, self.bon_marche, self.moyen]
        self.assertEqual(min(livres), self.bon_marche)
        self.assertEqual(max(livres), self.cher)

    def test_comparaison_avec_un_autre_type(self) -> None:
        with self.assertRaises(TypeError):
            self.moyen < 5


class TestComparaisonAvecNamedTuple(unittest.TestCase):
    def test_namedtuple_sans_validation(self) -> None:
        absurde = LivreTuple("", "", -1, -5.0)
        self.assertEqual(absurde.prix, -5.0)
        with self.assertRaises(ValueError):
            creer(titre="")

    def test_namedtuple_compare_par_premier_champ(self) -> None:
        a = LivreTuple("A", "x", 2000, 50.0)
        b = LivreTuple("B", "x", 1900, 1.0)
        self.assertLess(a, b)  # "A" < "B", sans tenir compte du prix

    def test_namedtuple_egal_a_un_tuple_simple(self) -> None:
        self.assertEqual(LivreTuple("1984", "G", 1949, 9.9), ("1984", "G", 1949, 9.9))


if __name__ == "__main__":
    unittest.main()