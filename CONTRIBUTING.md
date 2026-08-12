# Contributing

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
pytest
```

Install `.[research,test]` only for changes that require the mesh or CAD stack.
PythonOCC is an additional conda dependency; see the main README.

## Code conventions

- Put reusable, side-effect-free calculations in `src/springback_compensation/`.
- Keep file-system, AutoForm, CAD, plotting, and GUI orchestration outside the
  numerical core.
- Use `pathlib.Path` and parameters instead of machine-specific absolute paths.
- Add type hints and concise docstrings to public functions.
- Validate array dimensions, units, and numerical ranges at API boundaries.
- Add focused unit tests for bug fixes and new numerical behaviour.
- Do not commit caches, generated intermediate grids, virtual environments, or
  licensed/confidential simulation inputs.

## Review checklist

1. Does the change preserve the physical sign and coordinate convention?
2. Are target, simulated-part, and tool surfaces represented in the same frame
   and unit?
3. Is control-point correspondence guaranteed rather than inferred by ordering?
4. Are target normals consistently oriented?
5. Are random or ensemble operations deterministic and documented?
6. Can the numerical logic be tested without opening a GUI or loading a large
   CAD file?
7. Does the documentation distinguish a case-study observation from a general
   claim?
