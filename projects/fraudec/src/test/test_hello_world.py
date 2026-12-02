from src.main.hello_world import return_hello_world
def test_return_hello_world():
    assert return_hello_world() == 'hello world'