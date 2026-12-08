"""Offline tests for term sets, matching and scoring. Run: python -m unittest discover -s hot_items/tests -t ."""
import unittest
from datetime import datetime, timezone

from hot_items import match as M, score as S
from hot_items.collectors.base import sig
from hot_items.terms import term_set

AT = datetime(2026, 12, 4, 11, 17, tzinfo=timezone.utc)


def item(title, board="BK3", cb=303, d="2026-12-07"):
    it = {"item_id": f"{board.lower()}-{d}-t", "board": board, "cb": cb, "meeting_date": d, "title": title,
          "committee": "Full Board", "kw": [], "generic": False}
    return M.prepare([it])[0]


def bsky(text, day="2026-12-02", likes=5, handle="a"):
    return sig("bluesky", f"https://bsky.app/profile/{handle}/post/{hash(text)}", None, text, f"{day}T12:00:00Z", "Bluesky",
               author="bsky:" + handle, scope="social", engagement={"likes": likes, "reposts": 1, "replies": 1})


def news(title, outlet="Streetsblog NYC", scope="citywide", districts="all", day="2026-12-02"):
    return sig("news", f"https://example.org/{abs(hash(title))}", title, title, f"{day}T12:00:00Z", outlet,
               districts=districts, scope=scope)


class Terms(unittest.TestCase):
    def test_streets_and_aliases(self):
        t = term_set({"title": "DeKalb Ave / Lafayette Ave protected bike lane and bus lane proposal"})
        self.assertEqual(set(t["places"]), {"dekalb ave", "lafayette ave"})
        self.assertIn("de kalb avenue", t["places"]["dekalb ave"])
        self.assertIn("bike lane", t["nouns"])
        self.assertEqual(t["level"], "high")

    def test_intersection_and_park(self):
        self.assertEqual(set(term_set({"title": "DOT update on DeKalb/Lafayette bike lanes"})["places"]), {"dekalb", "lafayette"})
        self.assertIn("mccarran park", term_set({"title": "NYC Parks: McCarren Park plan"})["places"]["mccarren park"])

    def test_committee_names_are_not_places(self):
        t = term_set({"title": "Parks, Recreation & Environment Committee: Public Safety & Consumer Affairs report"})
        self.assertEqual(t["places"], {})

    def test_low_nouns_set_level_only(self):
        t = term_set({"title": "Liquor license renewal: 123 Bedford Ave"})
        self.assertNotIn("renewal", t["nouns"])
        self.assertEqual(t["level"], "medium")


class Matching(unittest.TestCase):
    def setUp(self):
        self.it = item("NYC DOT presentation: DeKalb Ave / Lafayette Ave protected bike lane and bus lane redesign")

    def run_one(self, s, items=None):
        M.match([s], items or [self.it], at=AT)
        return s["item"]

    def test_cooccurring_places_match(self):
        self.assertEqual(self.run_one(bsky("The redesign adds protected bike lanes on DeKalb and Lafayette")), self.it["item_id"])

    def test_single_stem_without_nyc_context_rejected(self):
        self.assertIsNone(self.run_one(bsky("New bike lane on DeKalb is amazing")))

    def test_citywide_needs_topic(self):
        self.assertIsNone(self.run_one(news("Restaurant opens on DeKalb Avenue in Fort Greene")))
        self.assertEqual(self.run_one(news("Bus lanes coming to DeKalb Avenue")), self.it["item_id"])

    def test_local_outlet_for_other_district_rejected(self):
        s = news("Bike lane fight on DeKalb Ave", outlet="Greenpointers", scope="local", districts=["BK1"])
        self.assertIsNone(self.run_one(s))

    def test_after_meeting_ignored(self):
        self.assertIsNone(self.run_one(bsky("DeKalb and Lafayette bike lane", day="2026-12-09")))

    def test_neighborhood_name_is_not_a_place(self):
        it = item("Renewal notices received in Tribeca, the Financial District, Battery Park City", board="MN1", cb=101)
        self.assertFalse(M.matchable(it))


class Scoring(unittest.TestCase):
    def test_hot_needs_more_than_one_source_type(self):
        it = item("DeKalb Ave / Lafayette Ave bike lane redesign")
        posts = [bsky(f"DeKalb and Lafayette bike lane post {i}", day="2026-12-03", likes=40, handle=f"h{i}") for i in range(30)]
        one = S.score(it, posts, AT)
        self.assertNotEqual(one["level"], "hot")
        mixed = posts + [news("Bus and bike lanes on DeKalb and Lafayette avenues", day="2026-12-03"),
                         sig("mobilize", "https://mobilize.us/e/1", "Show up for DeKalb bike lanes at CB3", "", "2026-12-01T00:00:00Z",
                             "Mobilize: X", author="mobilize:1", districts=["BK3"])]
        r = S.score(it, mixed, AT)
        self.assertEqual(r["level"], "hot")
        self.assertLessEqual(len(r["reasons"]), 3)

    def test_cta_posts_are_never_linked(self):
        it = item("DeKalb Ave bike lane")
        cta = bsky("Pack the meeting! Show up for the DeKalb bike lane at CB3", handle="org")
        r = S.score(it, [cta, news("DeKalb Avenue bus lanes", day="2026-12-03")], AT)
        links = [u for x in r["reasons"] for u in x["links"]]
        self.assertNotIn(cta["url"], links)

    def test_sticky_hot(self):
        levels = {}
        r = S.sticky({"level": "hot"}, "x", AT, levels, None)
        r2 = S.sticky({"level": "warming"}, "x", AT, levels, None)
        self.assertEqual(r2["level"], "hot")
        self.assertIsNone(S.sticky({"level": None}, "x", AT, levels, None)["level"])


if __name__ == "__main__":
    unittest.main()
