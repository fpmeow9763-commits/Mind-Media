"""Run from project root to check that the modules compile."""
import compileall
ok = compileall.compile_dir(".", quiet=1)
print("Python compilation:", "OK" if ok else "FAILED")
