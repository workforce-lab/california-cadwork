"""The project file of a wall-form design: every value that belongs to one wall of one model.

The scripts of this skill hold the method. A project file, a JSON file kept at the root of the
repository in the output's folder, holds the specifics: the files, the elements of the model, where
the pour unit sits, the design values and the labels. rebuild.py passes its path to every step in the
environment variable WALL_FORMS_PROJECT.

Keys:
    name             short name of the design, used in messages
    source_ifc       the model the wall is read from (read as text, never written)
    output_ifc       the IFC of the forms that the rebuild writes
    output_dir       folder of the design note and the figures
    figures          file names {"section": ..., "view3d": ...}
    elements         entity numbers in source_ifc {"stem": .., "footing": .., "ground": ..}
    date             date written into the IFC header and owner history, "YYYY-MM-DDTHH:MM:SS"
    site             where the pour unit sits on the wall (see forms.py, geo.py, design.geometry)
    design           design values of this wall; they override the typical values in design.TYPICAL
    labels           names written into the IFC and the figures
    figures_text     labels and notes of the two figures, as format strings
    note             project passages of the design note, as format strings

Format strings use Python's str.format with the values each script gives; see report.py and draw.py.
"""
import json, os

ENV = "WALL_FORMS_PROJECT"


def path():
    return os.environ.get(ENV)


def load(p=None):
    p = p or path()
    if not p:
        return None
    with open(p, encoding="utf-8") as fh:
        prj = json.load(fh)
    prj["_path"] = os.path.abspath(p)
    return prj


def need():
    prj = load()
    if prj is None:
        raise SystemExit("No project file. Run rebuild.py with --project PATH, or set %s." % ENV)
    return prj
