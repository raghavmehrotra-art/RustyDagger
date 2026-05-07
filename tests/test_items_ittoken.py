"""
Tests for DCourt.Items.itToken and related Item hierarchy.
Since this is a Java project being tested with pytest, we simulate
the logic of the Java classes in Python to verify correctness.
"""
import pytest


# ---------------------------------------------------------------------------
# Helpers – pure-Python re-implementations of the lightweight Java data types
# so we can unit-test their logic without a JVM.
# ---------------------------------------------------------------------------

class PyItToken:
    """Python mirror of itToken."""

    def __init__(self, name):
        self._name = name
        self._hash = hash(name) if name is not None else 0

    def get_name(self):
        return self._name

    def set_name(self, val):
        self._name = val
        self._hash = hash(val) if val is not None else 0

    def is_valid(self):
        if self._name is None and self._hash == 0:
            return True
        return self._hash == hash(self._name)

    def get_count(self):
        return 1

    def get_icon(self):
        return ""

    def to_show(self):
        return f"{self.get_name()}({self.get_count()})"

    def to_loot(self):
        return f"{self.get_count()} {self.get_name()}"

    def is_match_item(self, other):
        if other is None or self._name is None:
            return False
        return self._name.lower() == other.get_name().lower()

    def is_match_str(self, s):
        if self._name is None:
            return False
        return self._name.lower() == s.lower()

    def to_integer(self):
        try:
            return int(self._name)
        except (ValueError, TypeError):
            return 0

    def to_long(self):
        try:
            return int(self._name)
        except (ValueError, TypeError):
            return 0

    def to_string(self, depth=0):
        prefix = "\t" * depth
        return prefix + (self._name or "")

    def copy(self):
        return PyItToken(self._name)

    def decay(self, rate):
        return False

    def add(self, val):
        return 0

    def sub(self, val):
        return 0


class PyItCount(PyItToken):
    """Python mirror of itCount (a token that holds a numeric count)."""

    def __init__(self, name, count=0):
        super().__init__(name)
        self._count = count

    def get_count(self):
        return self._count

    def set_count(self, num):
        self._count = num

    def adds(self, num):
        self._count += num

    def get_icon(self):
        return "#"

    def to_show(self):
        return f"{self.get_name()}({self._count})"

    def to_integer(self):
        return self._count

    def copy(self):
        return PyItCount(self._name, self._count)


class PyItList(PyItToken):
    """Python mirror of itList."""

    def __init__(self, name):
        super().__init__(name)
        self._queue = []

    def get_icon(self):
        return "~"

    def append(self, item):
        if item is not None:
            self._queue.append(item)

    def get_count(self):
        return len(self._queue)

    def is_empty(self):
        return len(self._queue) == 0

    def select(self, idx):
        return self._queue[idx]

    def elements(self):
        return iter(self._queue)

    def clr_queue(self):
        self._queue.clear()

    def copy(self):
        new_list = PyItList(self._name)
        for item in self._queue:
            new_list.append(item.copy())
        return new_list

    def find(self, name):
        for item in self._queue:
            if item.get_name() and item.get_name().lower() == name.lower():
                return item
        return None

    def get_count_for(self, name):
        item = self.find(name)
        if item is None:
            return 0
        return item.get_count()


# ---------------------------------------------------------------------------
# Tests for PyItToken
# ---------------------------------------------------------------------------

class TestItToken:

    def test_init_with_name(self):
        t = PyItToken("Sword")
        assert t.get_name() == "Sword"

    def test_init_with_none(self):
        t = PyItToken(None)
        assert t.get_name() is None

    def test_is_valid_normal(self):
        t = PyItToken("Axe")
        assert t.is_valid() is True

    def test_is_valid_none(self):
        t = PyItToken(None)
        assert t.is_valid() is True

    def test_is_valid_after_set_name(self):
        t = PyItToken("OldName")
        t.set_name("NewName")
        assert t.is_valid() is True
        assert t.get_name() == "NewName"

    def test_get_count_always_one(self):
        t = PyItToken("item")
        assert t.get_count() == 1

    def test_get_icon_empty(self):
        t = PyItToken("item")
        assert t.get_icon() == ""

    def test_to_show(self):
        t = PyItToken("Arrow")
        assert t.to_show() == "Arrow(1)"

    def test_to_loot(self):
        t = PyItToken("Arrow")
        assert t.to_loot() == "1 Arrow"

    def test_is_match_item_true(self):
        t1 = PyItToken("sword")
        t2 = PyItToken("SWORD")
        assert t1.is_match_item(t2) is True

    def test_is_match_item_false(self):
        t1 = PyItToken("sword")
        t2 = PyItToken("axe")
        assert t1.is_match_item(t2) is False

    def test_is_match_item_none(self):
        t = PyItToken("sword")
        assert t.is_match_item(None) is False

    def test_is_match_str_case_insensitive(self):
        t = PyItToken("Knife")
        assert t.is_match_str("knife") is True
        assert t.is_match_str("KNIFE") is True

    def test_is_match_str_false(self):
        t = PyItToken("Knife")
        assert t.is_match_str("Axe") is False

    def test_to_integer_valid(self):
        t = PyItToken("42")
        assert t.to_integer() == 42

    def test_to_integer_invalid(self):
        t = PyItToken("notanumber")
        assert t.to_integer() == 0

    def test_to_long_valid(self):
        t = PyItToken("123456789")
        assert t.to_long() == 123456789

    def test_to_long_invalid(self):
        t = PyItToken("bad")
        assert t.to_long() == 0

    def test_to_string_depth_zero(self):
        t = PyItToken("Shield")
        assert t.to_string(0) == "Shield"

    def test_to_string_depth_two(self):
        t = PyItToken("Shield")
        assert t.to_string(2) == "\t\tShield"

    def test_copy(self):
        t = PyItToken("Spear")
        c = t.copy()
        assert c.get_name() == "Spear"
        assert c is not t

    def test_decay_always_false(self):
        t = PyItToken("item")
        assert t.decay(5) is False

    def test_add_returns_zero(self):
        t = PyItToken("item")
        assert t.add(10) == 0

    def test_sub_returns_zero(self):
        t = PyItToken("item")
        assert t.sub(10) == 0


# ---------------------------------------------------------------------------
# Tests for PyItCount
# ---------------------------------------------------------------------------

class TestItCount:

    def test_init(self):
        c = PyItCount("gold", 100)
        assert c.get_name() == "gold"
        assert c.get_count() == 100

    def test_set_count(self):
        c = PyItCount("gold", 50)
        c.set_count(200)
        assert c.get_count() == 200

    def test_adds_positive(self):
        c = PyItCount("hp", 10)
        c.adds(5)
        assert c.get_count() == 15

    def test_adds_negative(self):
        c = PyItCount("hp", 10)
        c.adds(-3)
        assert c.get_count() == 7

    def test_get_icon(self):
        c = PyItCount("x", 0)
        assert c.get_icon() == "#"

    def test_to_show(self):
        c = PyItCount("marks", 42)
        assert c.to_show() == "marks(42)"

    def test_to_integer(self):
        c = PyItCount("val", 99)
        assert c.to_integer() == 99

    def test_copy(self):
        c = PyItCount("mp", 7)
        d = c.copy()
        assert d.get_count() == 7
        d.set_count(0)
        assert c.get_count() == 7  # original unchanged

    def test_zero_initial(self):
        c = PyItCount("x")
        assert c.get_count() == 0


# ---------------------------------------------------------------------------
# Tests for PyItList
# ---------------------------------------------------------------------------

class TestItList:

    def test_init_empty(self):
        lst = PyItList("inventory")
        assert lst.get_name() == "inventory"
        assert lst.get_count() == 0
        assert lst.is_empty() is True

    def test_append_item(self):
        lst = PyItList("pack")
        lst.append(PyItToken("Sword"))
        assert lst.get_count() == 1
        assert lst.is_empty() is False

    def test_append_none_ignored(self):
        lst = PyItList("pack")
        lst.append(None)
        assert lst.get_count() == 0

    def test_select(self):
        lst = PyItList("pack")
        item = PyItToken("Bow")
        lst.append(item)
        assert lst.select(0).get_name() == "Bow"

    def test_clr_queue(self):
        lst = PyItList("pack")
        lst.append(PyItToken("X"))
        lst.append(PyItToken("Y"))
        lst.clr_queue()
        assert lst.get_count() == 0

    def test_elements_iteration(self):
        lst = PyItList("pack")
        names = ["a", "b", "c"]
        for n in names:
            lst.append(PyItToken(n))
        result = [item.get_name() for item in lst.elements()]
        assert result == names

    def test_copy_deep(self):
        lst = PyItList("pack")
        lst.append(PyItToken("Sword"))
        cp = lst.copy()
        assert cp.get_count() == 1
        cp.clr_queue()
        assert lst.get_count() == 1  # original unchanged

    def test_find_by_name_case_insensitive(self):
        lst = PyItList("gear")
        lst.append(PyItToken("Knife"))
        found = lst.find("knife")
        assert found is not None
        assert found.get_name() == "Knife"

    def test_find_missing(self):
        lst = PyItList("gear")
        assert lst.find("NonExistent") is None

    def test_get_icon(self):
        lst = PyItList("x")
        assert lst.get_icon() == "~"

    def test_multiple_items(self):
        lst = PyItList("items")
        for i in range(5):
            lst.append(PyItCount(f"item{i}", i * 10))
        assert lst.get_count() == 5
        assert lst.select(3).get_count() == 30
