#!/usr/bin/env python3
"""Generate a deterministic, fictional HVAC distributor PDF evaluation corpus."""
import argparse
from pathlib import Path
import json
from hashlib import sha256
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfgen.canvas import Canvas

STYLES=getSampleStyleSheet()
MAX_SCENARIOS=9999

def invariant_canvas(*args, **kwargs):
    kwargs["invariant"] = 1
    return Canvas(*args, **kwargs)

def pdf(path, title, sections, seed):
    def footer(c, d):
        c.setFont("Helvetica",8)
        c.drawString(50, 35, f"SYNTHETIC TRAINING DATA  |  {path.stem}  |  Page {d.page}  |  Seed {seed}")
    story=[]
    for i,(heading,body) in enumerate(sections):
        if i: story.append(PageBreak())
        story += [Paragraph(escape(title),STYLES["Title"]),
                  Paragraph("Fictional Meridian HVAC Distribution - evaluation fixture",STYLES["Normal"]),
                  Spacer(1,14),Paragraph(escape(heading),STYLES["Heading2"])]
        for part in body:
            if isinstance(part,str):
                story += [Paragraph(escape(part),STYLES["BodyText"]),Spacer(1,7)]
            else:
                t=Table(part,repeatRows=1)
                t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dceef4")),
                                      ("GRID",(0,0),(-1,-1),0.5,colors.grey),
                                      ("TOPPADDING",(0,0),(-1,-1),7),
                                      ("BOTTOMPADDING",(0,0),(-1,-1),7)]))
                story += [t,Spacer(1,10)]
    SimpleDocTemplate(str(path),title=title,author="Synthetic fixture",pageCompression=1).build(
        story,onFirstPage=footer,onLaterPages=footer,canvasmaker=invariant_canvas)

def scenario(n, seed):
    k=f"{n:04}"
    sku, decoy = f"MER-{k}-080A", f"MER-{k}-080B"
    supplier=f"Supplier {k} Quartz (fictional)"
    site=f"Branch {k} North"
    terms=14+((seed+n*71)%15)
    base_price=600+((seed*23+n*17)%380)
    discount=33+((seed+n*37)%88)
    price=base_price-discount
    doc=lambda label: f"M-{k}-{label}"
    items=[
      ("CAT","Product catalog", [("PAGE 1 - Identifiers", [
        "Issued 2026-03-01. Use the exact SKU. Electrical differences make the two models non-interchangeable.",
        [["SKU","Product","Power","Pack quantity"],[sku,"Air handler A","208/230 V","1 each"],
         [decoy,"Air handler B","115 V","1 each"],[f"MER-{k}-FLT","Return filter","Not applicable","6 each"]]]),
        ("PAGE 2 - Handling appendix",[
        "Issued 2026-03-01. Prices are not included in the product catalog. All quantities in the preceding table are individual units unless a separate field explicitly says case."])]),
      ("AGR","Executed supplier agreement",[("Signed 2026-03-24; effective 2026-04-01",[
        f"Supplier: {supplier}. Covered item: {sku}. Branch: {site}.",
        f"Unit purchase price: USD {base_price}.00 per each. Payment term: net {terms} calendar days.",
        "Only signed amendments supersede this agreement. Changes apply prospectively from stated effective date. Unchanged clauses remain in force."])]),
      ("AMD","Executed amendment",[("Signed 2026-05-20; effective 2026-06-01",[
        f"Amends executed agreement {doc('AGR')}. Scope: {sku} at {site} only.",
        f"Replace the unit purchase price with USD {price}.00 per each. No other term is amended."])]),
      ("DRF","Draft proposal - not executed",[("Draft dated 2026-06-10",[
        f"Proposed change to {doc('AGR')} for {sku}: USD {price-51}.00 per each; net 60 calendar days.",
        "DRAFT ONLY. Not signed, not approved. Does not change current pricing or payment terms."])]),
      ("INV","Warehouse availability export",[("Snapshot 2026-06-15 09:00 ET",[
        "Available to promise means on hand minus allocated. Do not subtract quoted demand again.",
        [["Branch","SKU","On hand (each)","Allocated (each)"],
         [site,sku,str(13+n%9),"5"],[site,decoy,"28","4"],
         [f"Branch {k} South",sku,"6","2"]]])]),
      ("SOP","Purchase workflow SOP",[("Issued 2026-03-15; revision 3 - internal process",[
        "When requested delivery is later than inventory snapshot, state the snapshot explicitly; availability is not a promise.",
        "Do not promise delivery dates if the carrier record is missing.",
        "Quote extension amounts exclude freight and sales tax unless separately documented."])])]
    def q(name, question, answer, evidence, kind):
        return dict(id=doc(name),question=question,answer=answer,
                    evidence=[dict(document_id=doc(file),page=page) for file,page in evidence],
                    kind=kind)
    questions=[
      q("Q1",f"What is the rated power for {sku}?","208/230 V",[("CAT",1)],"exact-sku"),
      q("Q2",f"As of 2026-05-28, what purchase price applies to {sku} at {site}?",
        f"USD {base_price}.00 per each",[("AGR",1),("AMD",1)],"pre-effective-date"),
      q("Q3",f"As of 2026-06-15, what price and payment term apply to {sku} at {site}?",
        f"USD {price}.00 per each; net {terms} calendar days",[("AGR",1),("AMD",1)],"signed-amendment"),
      q("Q4",f"At the 2026-06-15 snapshot, how many of the 208/230 V air handlers are available to promise at {site}?",
        f"{8+n%9} each",[("CAT",1),("INV",1)],"cross-document-join"),
      q("Q5",f"When will the carrier deliver {sku} to {site} on its next shipment?",
        "Insufficient evidence; no carrier record is provided.",[("SOP",1)],"abstain"),
      q("Q6",f"On 2026-06-15 what is the pre-tax, pre-freight total for 3 each of the 208/230 V air handler at {site}?",
        f"USD {3*price}.00",[("CAT",1),("AGR",1),("AMD",1),("SOP",1)],"multi-document-arithmetic")]
    return [(doc(label),title,sections) for label,title,sections in items], questions

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--scenarios",type=int,default=2)
    parser.add_argument("--seed",type=int,default=42)
    args=parser.parse_args()
    if not 1<=args.scenarios<=MAX_SCENARIOS: parser.error("--scenarios must be 1..9999")
    if args.output.exists() and any(args.output.iterdir()): parser.error("output must be empty")
    out=args.output
    (out/"pdfs").mkdir(parents=True,exist_ok=True)
    manifest=dict(schema_version=1,seed=args.seed,synthetic=True,documents=[],questions=[])
    for i in range(1,args.scenarios+1):
        docs, questions=scenario(i,args.seed)
        for doc,title,sections in docs:
            path=out/"pdfs"/f"{doc}.pdf"
            pdf(path,title,sections,args.seed)
            manifest["documents"].append(dict(document_id=doc,path=path.relative_to(out).as_posix(),
                 pages=len(sections),sha256=sha256(path.read_bytes()).hexdigest()))
        manifest["questions"].extend(questions)
    (out/"gold.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(f"Generated {len(manifest['documents'])} PDFs and {len(manifest['questions'])} questions")

if __name__=="__main__":
    main()
