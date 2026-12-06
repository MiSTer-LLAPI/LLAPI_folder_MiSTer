#!/usr/bin/env python3
"""Group Enhanced MRAs using the Insert Coin system and publisher folder names."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Folder names: funkycochise/Insert-Coin, names.py at 70556310.
SYSTEMS = {
    "_Capcom-Mitchell": "jt1941 jt1942 jt1943 jtbiocom jtbtiger jtcawing jtcommnd jtexed jtgng jtgunsmk jtpang jtrumble jtsarms jtsectnz jttora jttrojan",
    "_Taito": "jtflstory",
    "_CPS1": "jtcps1",
    "_CPS15": "jtcps15",
    "_CPS2": "jtcps2 jt1944",
    "_Konami Twin16": "jttwin16",
    "_Sega-Outrun": "jtoutrun",
    "_Sega-System-16": "jts16 jts16b jts16b_multi jtaltbeast jtgoldnaxe",
    "_Sega-System-18": "jts18",
    "_Sega-System-32": "s32_ga2",
    "_Sega-X Board": "jtshanon",
    "_Namco-System-1": "jtshouse",
    "_Pacman": "pacman",
    "_Toaplan": "jtktiger jtwardnr",
    "_Technos": "jtdd jtdd2 jtkunio jtblkout jtwwfss",
    "_DataEast-Deco": "jtcop jtkarnov jtkchamp jtmidres jtninja jtpktgal jtslyspy",
    "_Seta": "jtarblst jtcal50",
    "_Tehkan-Tecmo": "jtgaiden jtwc pinballaction",
    "_Nintendo": "donkeykong",
    "_Upl": "ninjakun",
    "_Williams": "jtnarc",
    "_Irem": "jtvigil",
    "_Tad Corp": "jttoki",
}
CATEGORY_BY_CORE = {
    core: folder for folder, cores in SYSTEMS.items() for core in cores.split()
}
PUBLISHERS = {
    "Capcom": "_Capcom-Mitchell",
    "Konami": "_Konami",
    "Taito": "_Taito",
    "Namco": "_Namco",
    "Gaelco": "_Gaelco",
    "Kaneko": "_Kaneko",
    "Sega": "_Sega",
}


def destinations(arcade):
    for path in sorted(arcade.rglob("*.mra")):
        relative = path.relative_to(arcade)
        if len(relative.parts) > 1 and relative.parts[0] != "_alternatives":
            continue
        mra = ET.parse(path).getroot()
        rbf = mra.findtext("rbf", "").strip().lower()
        if not rbf:
            raise ValueError(f"Missing RBF in {path}")
        core = re.split(r"_llapi", rbf, maxsplit=1)[0]
        manufacturer = mra.findtext("manufacturer", "").strip()
        folder = CATEGORY_BY_CORE.get(core)
        if folder is None:
            folder = next((name for publisher, name in PUBLISHERS.items()
                           if manufacturer.startswith(publisher)), "_Other")
        yield path, arcade / folder / relative


def main(root):
    arcade = root / "_SNAC+LLAPI Enhanced" / "_Arcade"
    moves = list(destinations(arcade))
    seen = set()
    for source, target in moves:
        key = str(target).casefold()
        if key in seen or target.exists():
            raise ValueError(f"Arcade path collision: {source} -> {target}")
        seen.add(key)
    for source, target in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        source.rename(target)
    print(f"Organized {len(moves)} Enhanced Arcade MRAs")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
