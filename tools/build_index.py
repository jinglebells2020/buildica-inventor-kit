"""Generate the offline, searchable parts index and its GitHub Markdown equivalent."""
from html import escape
from pathlib import Path
import csv
from itertools import groupby

ROOT=Path(__file__).resolve().parents[1]
COMP=ROOT/"components"


def csv_rows(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def source(k):
    if k in ("P01","P02","P06","P08","P09","P10","P11","P12","P13","P14","P20","P21","P33","P34","P35","P36"):
        return "boards.py"
    if k in ("P03","P04","P05","P24","P25","P26","P38a","P38b"):
        return "motion.py"
    if k in ("P15","P16","P17a","P17b","P17c","P19","P22","P37"):
        return "wiring.py"
    return "electronics.py"


def main():
    records=csv_rows(COMP/"index.csv")
    bill={r["Model file"]:r for r in csv_rows(ROOT/"design/Components/Manifest.csv")}
    out=["# Component library", "",
         "Open the [FreeCAD library](../assemblies/Components.FCStd) or the [STEP library](../assemblies/Components.step) for one example per row. Open [Browse.html](Browse.html) from a local checkout to search by pocket, model or part name.",
         "", "Each STEP file represents one mechanical reference in millimetres. Each [individual FreeCAD file](freecad) lets you move constituent solids separately. The [individual Blender scenes](blender) retain editable details inside a parent collection. Quantities apply to the whole kit. A GLB may show several examples or a colour assortment. [index.csv](index.csv) lists envelopes and modeling assumptions. [Placements.csv](../assemblies/Placements.csv) lists actual kit positions.",
         "", "Use the **model key** when looking up an item. P17, P31 and P38 each have more than one model. The last eight additions are P39 through P46.",
         "", "The [servo horn and screws](subparts/P03_horn.step) travel in D. The [servo lead](subparts/P03_cord.step) sits beside the servo in E. The provisional P23 set has separate [buffer](subparts/P23_chip.step), [disc](subparts/P23-disc.step) and [resistor](subparts/P23-resistor.step) models for the two small cases.",
         "", "## Editing a model", "",
         "Start with the source link in the part row. Adjust the example geometry there, then run the following from the repository root with the [Python dependencies](../requirements.txt) installed. Replace P09 with the required key.",
         "", "```sh", "python tools/build_library.py P09", "```", "",
         "To update assemblies and retest the pack, follow [Rebuilding and checking](../docs/engineering.md). Supplier part numbers, hole patterns, cable flexibility and electrical behavior require separate validation."]
    cards=[]
    for category,group in groupby(records,lambda a:bill[a["Model"]]["Category"]):
        out+=["","## "+category,"","| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |",
              "|---|---|---|---:|---|---|---|"]
        for row in group:
            k=row["Model"]
            qty=row["Qty"]
            unit=row["Unit"]
            count=qty+" "+unit+("s" if int(qty)!=1 else "")
            name=row["Item"]
            pocket=row["Storage"]
            dims=" × ".join(f"{float(row[axis+' mm']):g}" for axis in "XYZ")
            thumb="../design/Components/Renders/"+k+".jpg"
            step=row["CAD"]
            glb=row["Visual"]
            src=source(k)
            out.append(f'| <img src="{thumb}" width="96" alt="{k}"> | [{k}]({step}) | {name} | {count} | {pocket} | {dims} | [STEP]({step}) · [FreeCAD](freecad/{k}.FCStd) · [Blender](blender/{k}.blend) · [GLB]({glb}) · [Source]({src}) |')
            terms=" ".join([k,name,pocket,category,bill[k]["Specification and packing notes"]])
            cards.append(f"""<article data-search="{escape(terms)}" data-zone="{escape(pocket)}">
<a class="img" href="{thumb}"><img src="{thumb}" loading="lazy" alt="{escape(name)}"></a>
<section><div class="code"><b>{k}</b><span>{escape(pocket)}</span></div>
<h2>{escape(name)}</h2><p>{count} &nbsp; / &nbsp; {dims} mm</p>
<p class="note">{escape(row['CAD assumptions'])}</p></section>
<footer><a href="{step}" download>STEP ↓</a><a href="freecad/{k}.FCStd" download>FreeCAD</a><a href="blender/{k}.blend" download>Blender</a><a href="{glb}" download>GLB</a><a href="{src}">Source</a></footer></article>""")
    (COMP/"README.md").write_text("\n".join(out)+"\n")
    template=(ROOT/"tools/index-template.html").read_text()
    (COMP/"Browse.html").write_text(template.replace("<!-- cards -->","\n".join(cards)))


if __name__=="__main__":
    main()
