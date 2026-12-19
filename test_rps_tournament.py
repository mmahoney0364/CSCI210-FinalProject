import sys
import unittest

import rps_tournament as rps


#Cover:
#Include a screenshot of the test output in the Results section.
class MyTestCase(unittest.TestCase):
    def test_merge(self):
        self.assertEqual(rps.mergesort([1, 5, 4, 2, 3, 6, 0], lambda x: x), sorted([1, 5, 4, 2, 3, 6, 0]))

    def test_saveload(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"):
            m = torn.add_player(i)
            m.score = len(i)
        torn.save("test_rps_tournament.json")
        torn.add_player("Berries")  #added after the save, so doesn't exist after the load
        torn.load("test_rps_tournament.json")
        self.assertEqual(torn.challengers[0], "EGG")
        self.assertRaises(ValueError, torn.find_player, "Berries")

    def test_adderror(self):
        torn = rps.Tournament()
        torn.add_player("Cheese")
        self.assertRaises(ValueError, torn.add_player, "Cheese")

    def test_boardviews(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"):
            m = torn.add_player(i)
            m.score = len(i)
        assertlist = ["Cheese", "Bread", "Sauce", "Meat", "Egg"]
        for i in range(5):
            self.assertEqual(torn.by_score()[i].name, assertlist[i])
        assertlist = ["Bread", "Cheese", "Egg", "Meat", "Sauce"]
        for i in range(5):
            self.assertEqual(torn.by_name()[i].name, assertlist[i])

    def test_topk(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"):
            m = torn.add_player(i)
            m.score = len(i)
        assertlist = ["Cheese", "Bread", "Sauce", "Meat", "Egg"]
        for i in range(5):
            self.assertEqual(torn.top_k(5)[i].name, assertlist[i])
        for i in range(5):
            self.assertEqual(torn.top_k(i + 1)[-1].name, assertlist[i])

    def test_find(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"): torn.add_player(i)
        self.assertEqual(torn.find_player("Cheese").name, "Cheese")
        self.assertRaises(ValueError, torn.find_player, "Berries")

    def test_undo(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"): torn.add_player(i)
        torn.start_game()
        torn.play_round("R", "S")
        self.assertEqual(torn.p1.volatile_score, 1)
        torn.undo_last_round()
        self.assertEqual(torn.p1.volatile_score, 0)
        self.assertRaises(IndexError, torn.undo_last_round)

    def test_1win(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"): torn.add_player(i)
        torn.start_game()
        self.assertEqual(torn.p1.name, "Egg")
        self.assertEqual(torn.p2.name, "Bread")
        torn.end_game(True, False)
        self.assertEqual(torn.p1.name, "Egg")
        self.assertIsNone(torn.p2)
        self.assertEqual(torn.challengers[-1], "BREAD")

    def test_2win(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"): torn.add_player(i)
        torn.start_game()
        self.assertEqual(torn.p1.name, "Egg")
        self.assertEqual(torn.p2.name, "Bread")
        torn.end_game(False, False)
        self.assertEqual(torn.p2.name, "Bread")
        self.assertIsNone(torn.p1)
        self.assertEqual(torn.challengers[-1], "EGG")

    def test_tie(self):
        torn = rps.Tournament()
        for i in ("Egg", "Bread", "Cheese", "Sauce", "Meat"): torn.add_player(i)
        torn.start_game()
        self.assertEqual(torn.p1.name, "Egg")
        self.assertEqual(torn.p2.name, "Bread")
        torn.end_game(True, True)
        self.assertEqual(torn.p1.name, "Egg")
        self.assertIsNone(torn.p2)
        self.assertEqual(torn.challengers[-1], "BREAD")

    def test_moves(self):
        self.assertEqual(rps.round_winner('R', 'R'), 0)
        self.assertEqual(rps.round_winner('R', 'P'), 2)
        self.assertEqual(rps.round_winner('R', 'S'), 1)
        self.assertEqual(rps.round_winner('P', 'R'), 1)
        self.assertEqual(rps.round_winner('P', 'P'), 0)
        self.assertEqual(rps.round_winner('P', 'S'), 2)
        self.assertEqual(rps.round_winner('S', 'R'), 2)
        self.assertEqual(rps.round_winner('S', 'P'), 1)
        self.assertEqual(rps.round_winner('S', 'S'), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
