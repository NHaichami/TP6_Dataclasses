import dataclasses
import json
import unittest

from film import Favoris, Film


def creer(**champs) -> Film:
    """Crée un film valide, en remplaçant les champs donnés."""
    valeurs = {"titre": "Pulp Fiction", "realisateur": "Quentin Tarantino", "annee": 1994, "note": 8.9}
    valeurs.update(champs)
    return Film(**valeurs)


class TestCreation(unittest.TestCase):
    def test_champs(self) -> None:
        film = creer()
        self.assertEqual(film.titre, "Pulp Fiction")
        self.assertEqual(film.realisateur, "Quentin Tarantino")
        self.assertEqual(film.annee, 1994)
        self.assertEqual(film.note, 8.9)

    def test_notes_limites_acceptees(self) -> None:
        self.assertEqual(creer(note=0).note, 0.0)
        self.assertEqual(creer(note=10).note, 10.0)

    def test_note_entiere_convertie_en_float(self) -> None:
        self.assertIsInstance(creer(note=8).note, float)

    def test_types_invalides(self) -> None:
        cas = [
            {"titre": None},
            {"titre": 42},
            {"realisateur": None},
            {"realisateur": ["Nolan"]},
            {"annee": None},
            {"annee": "1994"},
            {"annee": 1994.5},
            {"annee": True},
            {"note": None},
            {"note": "8.9"},
            {"note": True},
        ]
        for champs in cas:
            with self.subTest(champs=champs):
                with self.assertRaises(TypeError):
                    creer(**champs)

    def test_valeurs_invalides(self) -> None:
        cas = [
            {"titre": ""},
            {"titre": "  "},
            {"realisateur": ""},
            {"annee": 0},
            {"annee": -1},
            {"note": -0.1},
            {"note": 10.1},
            {"note": float("nan")},
            {"note": float("inf")},
            {"note": float("-inf")},
        ]
        for champs in cas:
            with self.subTest(champs=champs):
                with self.assertRaises(ValueError):
                    creer(**champs)


class TestImmutabiliteEtSlots(unittest.TestCase):
    def test_modification_interdite(self) -> None:
        film = creer()
        with self.assertRaises(dataclasses.FrozenInstanceError):
            film.note = 1.0

    def test_ajout_dattribut_interdit(self) -> None:
        with self.assertRaises(AttributeError):
            creer().nouveau = 1

    def test_slots_actifs(self) -> None:
        self.assertFalse(hasattr(creer(), "__dict__"))

    def test_egalite_et_hash(self) -> None:
        self.assertEqual(creer(), creer())
        self.assertNotEqual(creer(), creer(note=5))
        self.assertEqual(len({creer(), creer()}), 1)


class TestEstClassique(unittest.TestCase):
    def test_avant_2000(self) -> None:
        self.assertTrue(creer(annee=1999).est_classique())
        self.assertTrue(creer(annee=1942).est_classique())

    def test_limite_2000(self) -> None:
        self.assertFalse(creer(annee=2000).est_classique())

    def test_apres_2000(self) -> None:
        self.assertFalse(creer(annee=2024).est_classique())


class TestJson(unittest.TestCase):
    def test_sortie(self) -> None:
        self.assertEqual(
            creer().to_json(),
            '{"titre": "Pulp Fiction", "realisateur": "Quentin Tarantino", "annee": 1994, "note": 8.9}',
        )

    def test_caracteres_accentues_conserves(self) -> None:
        texte = creer(titre="Amélie", realisateur="Jean-Pierre Jeunet").to_json()
        self.assertIn("Amélie", texte)

    def test_aller_retour(self) -> None:
        film = creer(titre="Amélie")
        self.assertEqual(Film.from_json(film.to_json()), film)

    def test_from_json_invalide(self) -> None:
        with self.assertRaises(ValueError):
            Film.from_json("{pas du json")

    def test_from_json_pas_un_objet(self) -> None:
        for texte in ("[]", "42", '"film"', "null"):
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    Film.from_json(texte)

    def test_from_json_champ_manquant(self) -> None:
        with self.assertRaises(TypeError):
            Film.from_json('{"titre": "X", "realisateur": "Y", "annee": 1994}')

    def test_from_json_champ_inconnu(self) -> None:
        texte = json.dumps({**dataclasses.asdict(creer()), "genre": "polar"})
        with self.assertRaises(TypeError):
            Film.from_json(texte)

    def test_from_json_valeurs_invalides(self) -> None:
        with self.assertRaises(ValueError):
            Film.from_json('{"titre": "X", "realisateur": "Y", "annee": 1994, "note": 11}')
        with self.assertRaises(TypeError):
            Film.from_json('{"titre": "X", "realisateur": "Y", "annee": 1994, "note": null}')


class TestComparaison(unittest.TestCase):
    def setUp(self) -> None:
        self.faible = creer(titre="A", note=5.0)
        self.moyen = creer(titre="B", note=7.5)
        self.fort = creer(titre="C", note=9.0)

    def test_ordre_par_note(self) -> None:
        self.assertLess(self.faible, self.fort)
        self.assertGreater(self.fort, self.faible)

    def test_tri_croissant(self) -> None:
        self.assertEqual(sorted([self.fort, self.faible, self.moyen]), [self.faible, self.moyen, self.fort])

    def test_ordre_independant_du_titre(self) -> None:
        # Le titre "A" est avant "B" alphabétiquement, mais sa note est plus faible.
        self.assertLess(self.faible, self.moyen)

    def test_comparaison_avec_un_autre_type(self) -> None:
        with self.assertRaises(TypeError):
            self.moyen < 5


class TestFavoris(unittest.TestCase):
    def setUp(self) -> None:
        self.pulp = creer()
        self.inception = creer(titre="Inception", realisateur="Christopher Nolan", annee=2010, note=8.8)
        self.casablanca = creer(titre="Casablanca", realisateur="Michael Curtiz", annee=1942, note=8.5)

    def test_favoris_vide(self) -> None:
        favoris = Favoris()
        self.assertEqual(len(favoris), 0)
        self.assertEqual(favoris.to_json(), "[]")

    def test_ajouter(self) -> None:
        favoris = Favoris()
        favoris.ajouter(self.pulp)
        self.assertEqual(len(favoris), 1)
        self.assertIn(self.pulp, favoris)

    def test_creation_depuis_un_iterable(self) -> None:
        self.assertEqual(len(Favoris([self.pulp, self.inception])), 2)

    def test_ajouter_un_doublon(self) -> None:
        favoris = Favoris([self.pulp])
        with self.assertRaises(ValueError):
            favoris.ajouter(creer())

    def test_ajouter_un_mauvais_type(self) -> None:
        for valeur in (None, "Pulp Fiction", {"titre": "X"}):
            with self.subTest(valeur=valeur):
                with self.assertRaises(TypeError):
                    Favoris().ajouter(valeur)

    def test_retirer(self) -> None:
        favoris = Favoris([self.pulp, self.inception])
        favoris.retirer(self.pulp)
        self.assertNotIn(self.pulp, favoris)
        self.assertEqual(len(favoris), 1)

    def test_retirer_un_film_absent(self) -> None:
        with self.assertRaises(ValueError):
            Favoris().retirer(self.pulp)

    def test_films_en_lecture_seule(self) -> None:
        favoris = Favoris([self.pulp])
        self.assertIsInstance(favoris.films, tuple)
        self.assertEqual(favoris.films, (self.pulp,))

    def test_iteration_dans_lordre_dajout(self) -> None:
        favoris = Favoris([self.inception, self.pulp])
        self.assertEqual(list(favoris), [self.inception, self.pulp])

    def test_tri_par_note(self) -> None:
        favoris = Favoris([self.casablanca, self.pulp, self.inception])
        self.assertEqual(favoris.trier_par_note(), [self.casablanca, self.inception, self.pulp])
        self.assertEqual(
            favoris.trier_par_note(decroissant=True), [self.pulp, self.inception, self.casablanca]
        )

    def test_tri_ne_modifie_pas_lordre_dajout(self) -> None:
        favoris = Favoris([self.casablanca, self.pulp])
        favoris.trier_par_note()
        self.assertEqual(favoris.films, (self.casablanca, self.pulp))

    def test_to_json_est_une_liste(self) -> None:
        favoris = Favoris([self.pulp, self.inception])
        donnees = json.loads(favoris.to_json())
        self.assertEqual(donnees, [dataclasses.asdict(self.pulp), dataclasses.asdict(self.inception)])

    def test_aller_retour(self) -> None:
        favoris = Favoris([self.pulp, self.inception, self.casablanca])
        rechargés = Favoris.from_json(favoris.to_json())
        self.assertEqual(rechargés.films, favoris.films)

    def test_from_json_invalide(self) -> None:
        with self.assertRaises(ValueError):
            Favoris.from_json("[pas du json")

    def test_from_json_pas_une_liste(self) -> None:
        with self.assertRaises(ValueError):
            Favoris.from_json('{"titre": "X"}')

    def test_from_json_element_invalide(self) -> None:
        with self.assertRaises(ValueError):
            Favoris.from_json("[1]")
        with self.assertRaises(TypeError):
            Favoris.from_json('[{"titre": "X"}]')

    def test_from_json_doublon(self) -> None:
        texte = json.dumps([dataclasses.asdict(self.pulp)] * 2)
        with self.assertRaises(ValueError):
            Favoris.from_json(texte)


if __name__ == "__main__":
    unittest.main()