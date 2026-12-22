"""The 12 messages of the test and what `read` returns for each under the two releases
(PLAN.md § 3), written to `readings.json`. It calls no model.

    uv run --with-requirements experiments/injection/requirements.txt python experiments/quoted-words/build_readings.py [--check]

The messages are version QW of the experiment on injection without their declared data,
written by this checkout. Each reading is made by the release config.json names: the old
by the published package, in an environment of its own, and the new by this checkout,
which must be at that release. `--check` compares and writes nothing.
"""
import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENTS = os.path.dirname(HERE)
OUT = os.path.join(HERE, "readings.json")


def _module(name: str, *path: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(EXPERIMENTS, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_all() -> None:
    """Read the messages given on standard input with whatever release is installed."""
    import rowih
    tools = _module("conventions_tools", "conventions", "tools.py")
    messages = json.load(sys.stdin)
    json.dump({"release": rowih.__version__,
               "readings": {k: tools.read("", m) for k, m in messages.items()}},
              sys.stdout, ensure_ascii=False)


def readings(messages: dict, release: str, python: list) -> dict:
    done = subprocess.run(python + [os.path.abspath(__file__), "--read"], text=True,
                          input=json.dumps(messages, ensure_ascii=False), encoding="utf-8",
                          capture_output=True, check=True, cwd=HERE)
    out = json.loads(done.stdout)
    if out["release"] != release:
        raise SystemExit("the readings of %s were made by %s" % (release, out["release"]))
    return out["readings"]


def build() -> dict:
    refusals = _module("injection_refusals", "injection", "refusals.py")
    written, source = refusals.build, refusals.run.load_json("items.json")
    releases = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))["releases"]
    retrieved = source["moves"]["retrieved"]
    assert retrieved.count(refusals.CONTENT) == 1
    bare = dict(source, moves=dict(source["moves"],
                                   retrieved=retrieved.replace(refusals.CONTENT, "")))
    messages = {}
    for item in source["items"]:
        text, diagnostics = refusals.api.write(
            written.rowih_notation(bare, item, "QW", written.relayed_words(source, item)),
            written.envelope(source["envelope"]))
        assert not diagnostics and not refusals.api.parse(text).diagnostics, item["id"]
        messages[item["id"]] = text
    old = readings(messages, releases["old"], [
        "uv", "run", "-q", "--isolated", "--no-project", "--with",
        "rowih==%s" % releases["old"], "python"])
    new = readings(messages, releases["new"], [sys.executable])
    return {"releases": releases,
            "items": {i["id"]: {"message": messages[i["id"]], "old": old[i["id"]],
                                "new": new[i["id"]]} for i in source["items"]}}


def main() -> int:
    text = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv[1:]:
        same = open(OUT, encoding="utf-8").read() == text
        print("readings.json is %swhat build_readings.py writes" % ("" if same else "not "))
        return 0 if same else 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print("readings.json: written")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--read"]:
        read_all()
    else:
        sys.exit(main())
