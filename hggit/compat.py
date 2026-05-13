import importlib

import mercurial.commands as _commands
from dulwich.object_store import PackBasedObjectStore


if hasattr(PackBasedObjectStore, 'delete_loose_object'):

    def delete_loose_object(object_store: PackBasedObjectStore, sha: bytes):
        object_store.delete_loose_object(sha)

else:

    def delete_loose_object(object_store: PackBasedObjectStore, sha: bytes):
        object_store._remove_loose_object(sha)


try:
    # dulwich >= 0.25.0
    from dulwich.protocol import PEELED_TAG_SUFFIX
except ImportError:
    # dulwich < 0.25.0
    from dulwich.refs import PEELED_TAG_SUFFIX

    assert PEELED_TAG_SUFFIX  # silence pyflakes

try:
    # hg >= 7.2
    from mercurial.bundle2_part_handlers import parthandler
except ImportError:
    from mercurial.bundle2 import parthandler

    assert parthandler  # silence pyflakes

try:
    # hg >= 7.2
    from mercurial.exchanges.peer import Peer
except ImportError:
    from mercurial.interfaces.repository import peer as Peer

    assert Peer  # silence pyflakes


def wrap_first_available_function(eh, function_refs):
    """Apply eh.wrapfunction() to first available function in list.

    Parameter function_refs takes a list of strings of form
    "module_name:function_name".
    """
    for function_ref in function_refs:
        module_name, function_name = function_ref.split(':')
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            continue
        try:
            getattr(module, function_name)
        except AttributeError:
            continue
        return eh.wrapfunction(module, function_name)
    else:
        msg = f"could not find any of the functions in {function_refs}"
        raise ValueError(msg)


if hasattr(_commands, "_init"):
    # hg >= 7.2
    #
    # Mercurial 7.2 introduced a new module initialization system that has
    # init() functions in many modules. The function in mercurial.commands
    # originally called init() before Mercurial 7.2 was renamed to _init().
    from mercurial.commands import _init as commands_init
else:
    from mercurial.commands import init as commands_init

    assert commands_init  # silence pyflakes
