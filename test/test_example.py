def test_equal_or_not_equal():
    assert 3==3
    assert 2!=3

def test_instance():
    assert isinstance("Hello world", str)
    assert not isinstance("10", int)

def test_boolean():
    validated = True
    assert validated is True
    assert ('hello' == 'world') is False

def test_type():
    assert type("Hello world" is str)
    assert type("10" is not int)

def test_greater_than_or_less_than():
    assert 10>4
    assert 4<10

def test_list():
    num_list = [1,2,3,4,5]
    any_list = [False, False]
    assert 1 in num_list
    assert 6 not in num_list
    assert not any(any_list)
