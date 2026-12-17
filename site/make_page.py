"""Fill site/template.html from a bot's page config and write that bot's showcase page.
Usage: python3 site/make_page.py site/mk3_page.py      (Unskinny Mk III -> showcase/index.html)
       python3 site/make_page.py h60/site/page.py      (Unskinny H60   -> h60/showcase/index.html)
Every number on the page comes from the bot's params, CAD report and simulation, so the page can't drift from the code."""
import importlib.util, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main(cfg_path):
    spec = importlib.util.spec_from_file_location("page_cfg", os.path.join(ROOT, cfg_path))
    cfg = importlib.util.module_from_spec(spec); spec.loader.exec_module(cfg)
    c = cfg.config()
    s = open(os.path.join(ROOT, "site", "template.html")).read()
    c["BOT_JSON"] = json.dumps(c.pop("bot"), separators=(",", ":"))
    for k, v in c.items():
        if k == "out":
            continue
        assert "{{" + k + "}}" in s, k
        s = s.replace("{{" + k + "}}", str(v))
    assert "{{" not in s, s[s.index("{{"):s.index("{{") + 40]
    out = os.path.join(ROOT, c["out"])
    open(out, "w").write(s)
    print("wrote", os.path.relpath(out, ROOT), len(s) // 1024, "KB")

if __name__ == "__main__":
    main(sys.argv[1])
