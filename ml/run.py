"""Azure ML code-root adapter: allows uploading ONLY ml/, not the repository."""
import importlib.util
from pathlib import Path
import runpy
import sys

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ml", root / "__init__.py", submodule_search_locations=[str(root)])
package = importlib.util.module_from_spec(spec)
sys.modules["ml"] = package
spec.loader.exec_module(package)
runpy.run_module("ml.pipeline", run_name="__main__")
