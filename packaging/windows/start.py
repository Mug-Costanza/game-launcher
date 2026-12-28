"""Starts the program named first: from its ready-made code in __pycache__, which saves reading 7,000 lines anew at each start, or from its text if that is missing, damaged or older than the text. Nothing is written."""
import sys, importlib.machinery as m
del sys.argv[0]; __file__ = sys.argv[0]; was, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try: c = m.SourceFileLoader("__main__", __file__).get_code("__main__")
except Exception:                                                             # whatever is wrong with that code: the text is what counts
    with open(__file__, "rb") as f: c = compile(f.read(), __file__, "exec")
sys.dont_write_bytecode = was; exec(c)
