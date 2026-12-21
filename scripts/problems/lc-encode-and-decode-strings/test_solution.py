import random

from solution import (decode, decode_escape, decode_plain, encode, encode_escape, encode_plain,
                      trace_decode, trace_encode, trace_escape_decode)

RUNGS = [(encode_escape, decode_escape), (encode, decode)]
OURS = ["no", "a,b", "", "1#"]
SAFE = ["tea", "go", "sun"]


def round_trips(strs):
    # straight from the statement: decode(encode(list)) must give the same list back,
    # and decode sees nothing but the one text that encode returned
    for enc, dec in RUNGS:
        text = enc(list(strs))
        assert isinstance(text, str)
        assert dec(text) == list(strs), (enc.__name__, strs, text)
    return True


def test_official_examples():
    assert round_trips(["Hello", "World"])
    assert round_trips([""])


def test_our_examples():
    assert round_trips(SAFE)
    assert round_trips(OURS)


def test_empty_list_and_empty_strings():
    for strs in ([], [""], ["", ""], ["", "", ""], ["", "a", ""]):
        assert round_trips(strs)
    assert encode([]) == ""
    assert encode([""]) == "0#"
    assert encode(["", ""]) == "0#0#"
    assert decode("") == []
    assert decode("0#") == [""]
    # the two cases stay apart in the final rung and in the escape rung
    assert encode([]) != encode([""])
    assert encode_escape([]) != encode_escape([""])


def test_strings_that_look_like_the_format():
    assert round_trips(["3#abc"])
    assert round_trips(["3#abc", "2#", "#", "##", "9#9#9#"])
    assert round_trips(["12", "3", "123#"])
    assert round_trips(["0#"])
    assert round_trips(["5", "#"])


def test_long_strings_and_two_digit_lengths():
    assert round_trips(["x" * 10])
    assert round_trips(["x" * 12, "y" * 100, "z" * 199])
    assert encode(["x" * 12]) == "12#" + "x" * 12
    assert encode(["x" * 100]) == "100#" + "x" * 100
    assert round_trips(["," * 50, "\\" * 50, "#" * 50])


def test_any_character():
    # all 256 ASCII characters, plus some that are not ASCII, newlines and a zero character
    allc = "".join(chr(k) for k in range(256))
    assert round_trips([allc])
    assert round_trips([allc[:100], allc[100:], ""])
    assert round_trips(["é", "日本語", "😀", "a\nb", "tab\there", "\x00", "\\", ",\\,"])


def test_backslash_cases_for_the_escape_rung():
    assert round_trips(["\\"])
    assert round_trips(["\\,"])
    assert round_trips(["\\\\", ",", "\\"])
    assert encode_escape(["a,b"]) == "a\\,b,"
    assert encode_escape(["\\"]) == "\\\\,"
    assert encode_escape(["\\,"]) == "\\\\\\,,"


def test_plain_rung_is_wrong_exactly_when_a_string_holds_the_comma():
    # a comma after each string works while no string has a comma ...
    assert decode_plain(encode_plain(SAFE)) == SAFE
    assert decode_plain(encode_plain([])) == []
    assert decode_plain(encode_plain([""])) == [""]
    assert decode_plain(encode_plain(["", ""])) == ["", ""]
    # ... and breaks the moment one does: the one string reads as two
    assert encode_plain(OURS) == "no,a,b,,1#,"
    assert decode_plain(encode_plain(OURS)) == ["no", "a", "b", "", "1#"]
    assert decode_plain(encode_plain(["a,b"])) == ["a", "b"]
    assert decode_plain(encode_plain([","])) == ["", ""]
    # two different lists give the same text, so no reader could tell them apart
    assert encode_plain(["a,b"]) == encode_plain(["a", "b"])
    assert encode(["a,b"]) != encode(["a", "b"])


def test_the_hash_mark_search_must_start_at_the_pointer():
    # the bug on the watch-out card: splitting on every hash mark
    text = encode(OURS)
    assert text == "2#no3#a,b0#2#1#"
    assert text.split("#") == ["2", "no3", "a,b0", "2", "1", ""]
    assert decode(text) == OURS


def test_walk_trace_encode():
    rows = trace_encode(OURS)
    assert rows == [("no", 2, "2#no"), ("a,b", 3, "3#a,b"), ("", 0, "0#"), ("1#", 2, "2#1#")]
    assert "".join(r[2] for r in rows) == encode(OURS) == "2#no3#a,b0#2#1#"


def test_walk_trace_decode():
    text = encode(OURS)
    rows = trace_decode(text)
    # (start, hash mark position, length, string, next start)
    assert rows == [(0, 1, 2, "no", 4), (4, 5, 3, "a,b", 9), (9, 10, 0, "", 11), (11, 12, 2, "1#", 15)]
    assert [r[3] for r in rows] == OURS
    assert rows[-1][4] == len(text)
    # the second '#' of the last entry sits inside the string and is never looked at as a mark
    assert text[14] == "#" and rows[-1][1] < 14 < rows[-1][4]


def test_walk_trace_escape_decode():
    text = encode_escape(OURS)
    assert text == "no,a\\,b,,1#,"
    rows = trace_escape_decode(text)
    acts = [r[2] for r in rows]
    assert acts == ["add", "add", "end", "add", "esc", "lit", "add", "end", "end", "add", "add", "end"]
    assert rows[-1][4] == OURS
    assert rows[5][3] == "a,"      # the comma after the backslash was added, not treated as an end
    assert rows[7][4] == ["no", "a,b"]


def test_sizes_on_the_cost_card():
    # the cost card: 50 strings of 100 commas each, the worst case for escaping (every character needs a backslash)
    strs = ["," * 100 for _ in range(50)]
    assert sum(map(len, strs)) == 5_000
    assert len(encode_escape(strs)) == 2 * 5_000 + 50 == 10_050
    assert len(encode(strs)) == 5_000 + 50 * 4 == 5_200
    assert len(encode_plain(strs)) == 5_050
    # with lengths under 200 the count is at most three digits, so a string adds at most four characters
    for n in (0, 9, 10, 99, 100, 199):
        assert len(encode(["x" * n])) - n == len(str(n)) + 1 <= 4


def test_random_round_trips_all_rungs():
    rng = random.Random(271)
    alphabets = ["ab", "01#", "#,\\", "0123456789#", ",#\\1a", "a1#,\\é\n", "9#"]
    for _ in range(3000):
        al = rng.choice(alphabets)
        strs = ["".join(rng.choice(al) for _ in range(rng.choice([0, 0, 1, 2, 3, 5, 12, 30]))) for _ in range(rng.randint(0, 6))]
        round_trips(strs)
        # all rungs agree with each other on the decoded list
        assert decode(encode(strs)) == decode_escape(encode_escape(strs)) == strs


def test_random_plain_matches_a_brute_check():
    rng = random.Random(7)
    for _ in range(2000):
        strs = ["".join(rng.choice("ab,#") for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 5))]
        ok = decode_plain(encode_plain(strs)) == strs
        assert ok == all("," not in s for s in strs), strs


def test_decode_reads_only_the_text():
    # no shared state: decoding in a fresh call, with only the text, gives the list
    text = encode(OURS)
    assert decode(str(text)) == OURS
