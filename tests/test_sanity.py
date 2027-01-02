def test_sanity_string_upper():
    assert "abc".upper() == "ABC"

def test_sanity_list_length():
    assert len([1, 2, 3]) == 3

def test_sanity_string_upper_1213():
    assert "abc".upper() == "ABC"

def test_sanity_dict_keys_1214():
    assert sorted({"b": 2, "a": 1}.keys()) == ["a", "b"]




def test_sanity_set_length_1215():
    assert len({1, 2, 3}) == 3


def test_sanity_tuple_length_1216():
    assert len((1, 2, 3, 4)) == 4




def test_sanity_range_length_1217():
    assert len(range(5)) == 5



def test_sanity_sorted_numbers_1218():
    assert sorted([3, 1, 2]) == [1, 2, 3]

def test_sanity_reversed_list_1220():
                assert list(reversed([1, 2, 3])) == [3, 2, 1]


def test_sanity_string_lower_1221():
    assert "ABC".lower() == "abc"


def test_sanity_string_strip_1222():
    assert "  abc  ".strip() == "abc"




def test_sanity_string_split_1223():
    assert "a b c".split() == ["a", "b", "c"]




def test_sanity_string_join_1224():
    assert "-".join(["a", "b", "c"]) == "a-b-c"



def test_sanity_string_replace_1225():
    assert "abc".replace("b", "x") == "axc"


def test_sanity_string_startswith_1226():
    assert "pytest".startswith("py")


def test_sanity_string_endswith_1227():
    assert "pytest".endswith("est")


def test_sanity_string_count_1228():
    assert "banana".count("a") == 3


def test_sanity_string_title_1229():
    assert "hello world".title() == "Hello World"


def test_sanity_string_capitalize_1230():
    assert "hello".capitalize() == "Hello"


def test_sanity_string_swapcase_1231():
    assert "Hello".swapcase() == "hELLO"


def test_sanity_string_casefold_0101():
    assert "Hello".casefold() == "hello"
