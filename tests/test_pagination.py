import unittest

from shipwell.models import ApiError
from shipwell.pagination import paginate, parse_page_args


class PaginationTests(unittest.TestCase):
    def test_page_two_starts_after_page_one(self):
        result = paginate(list(range(1, 8)), page=2, per_page=3)
        self.assertEqual(result["items"][:3], [4, 5, 6])

    def test_page_holds_at_most_per_page_items(self):
        result = paginate(list(range(1, 11)), page=1, per_page=4)
        self.assertEqual(result["items"], [1, 2, 3, 4])

    def test_page_count_rounds_up(self):
        result = paginate(list(range(10)), page=1, per_page=4)
        self.assertEqual(result["pages"], 3)
        self.assertTrue(result["has_next"])

    def test_last_page_has_no_next(self):
        result = paginate(list(range(10)), page=3, per_page=4)
        self.assertFalse(result["has_next"])

    def test_empty_list_has_one_page(self):
        result = paginate([], page=1, per_page=10)
        self.assertEqual((result["items"], result["pages"], result["total"]), ([], 1, 0))

    def test_page_past_the_end_is_empty(self):
        self.assertEqual(paginate([1, 2], page=5, per_page=2)["items"], [])

    def test_parse_defaults(self):
        self.assertEqual(parse_page_args({}), (1, 10))

    def test_parse_rejects_bad_values(self):
        for query in ({"page": "0"}, {"per_page": "101"}, {"page": "x"}):
            with self.assertRaises(ApiError):
                parse_page_args(query)


if __name__ == "__main__":
    unittest.main()
