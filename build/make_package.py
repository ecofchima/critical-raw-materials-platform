"""Write the folder and the zip that go to a server with PHP and MySQL: python3 build/make_package.py OUT https://ADDRESS [NAME=VALUE ...] [--no-comparison]
--no-comparison leaves out every figure that comes from UN Comtrade.
NAME=VALUE fills in a setting, such as contact=me@example.org. Never pass a password.
The site is copied with the log in switched on. api/config.php is written without any password."""
import re, shutil, sys
from pathlib import Path

root, out, address = Path(__file__).resolve().parent.parent, Path(sys.argv[1]), sys.argv[2].rstrip("/")
pack = out / "crmp-hostinger"
if pack.exists():
    shutil.rmtree(pack)
shutil.copytree(root / "site", pack)
shutil.copytree(root / "server/api", pack / "api", ignore=shutil.ignore_patterns("config.php"))
shutil.copy(root / "server/htaccess-site", pack / ".htaccess")
conf = pack / "js/config.js"
text, n = re.subn(r"api:''", "api:'api/'", conf.read_text())
assert n == 1
conf.write_text(text)
example = (pack / "api/config.example.php").read_text()
settings, n = re.subn(r"'site'( +)=> '[^']*'", lambda m: f"'site'{m[1]}=> '{address}'", example)
assert n == 1
if "--no-comparison" in sys.argv:
    text, n = re.subn("comparison:true", "comparison:false", conf.read_text())
    assert n == 1
    conf.write_text(text)
    for f in (pack / "data").glob("comparison_*.csv"):
        f.unlink()
for pair in (a for a in sys.argv[3:] if not a.startswith("--")):
    name, value = pair.split("=", 1)
    assert "password" not in name and "'" not in value and "\\" not in value
    settings, n = re.subn(rf"('{name}' *=> )'',( *// )<<< ?", lambda m: f"{m[1]}'{value}',{m[2]}", settings)
    assert n == 1, name
(pack / "api/config.php").write_text(settings)
(pack / "api/config.example.php").unlink()
print(shutil.make_archive(str(pack), "zip", pack))
