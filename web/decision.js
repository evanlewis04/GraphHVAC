/* The desk parses a bounded fixture workflow; it never executes an order. */
(() => {
 "use strict";
 const form = document.querySelector("#decision-form"), out = document.querySelector("#output");
 const badge = document.querySelector("#tag"), run = form.querySelector("button");
 const choices = [...document.querySelectorAll("[data-case]")];
 const cases = {ready:[3,"2026-06-15","080A"],short:[15,"2026-06-15","080A"],
                early:[3,"2026-05-28","080A"],sibling:[3,"2026-06-15","080B"]};
 const states = {
  fill_possible:["Ready for human review","The snapshot covers the requested units."],
  insufficient_stock:["Stock shortfall","The snapshot does not cover the requested units."],
  insufficient_evidence:["Hold for more evidence","At least one required record is missing, ambiguous, or outside the date cutoff."],
 };
 const titles = {inventory:"Branch inventory",agreement:"Executed agreement",amendment:"Signed amendment"};
 function el(tag, cls, value) {
  const node = document.createElement(tag); if (cls) node.className = cls;
  if (value != null) node.textContent = value; return node;
 }
 const USD = new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"});
 function metric(caption,value){
  const tile=el("div","metric");tile.append(el("b","",value),el("span","",caption));return tile;
 }
 choices.forEach(button => button.addEventListener("click", () => {
  const [quantity, asOf, suffix] = cases[button.dataset.case];
  form.elements.sku.value="MER-0001-"+suffix;
  form.elements.branch.value="Branch 0001 North";
  form.elements.quantity.value=quantity;
  form.elements.as_of.value=asOf;
  choices.forEach(other=>other.setAttribute("aria-pressed",String(other===button)));
  if (!run.disabled) form.requestSubmit();
 }));
 form.addEventListener("input",()=>choices.forEach(other=>other.setAttribute("aria-pressed","false")));
 form.addEventListener("submit", async (event) => {
  event.preventDefault(); if(run.disabled) return;
  const request={sku:form.elements.sku.value.trim(),branch:form.elements.branch.value.trim(),
                 quantity:Number(form.elements.quantity.value),as_of:form.elements.as_of.value};
  run.disabled=true;choices.forEach(b=>{b.disabled=true;});out.setAttribute("aria-busy","true");
  badge.textContent="CHECKING";delete badge.dataset.s;
  out.replaceChildren(el("p","empty","Checking eligible catalog, inventory, and supplier records…"));
  try {
   const res=await fetch("/decision",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(request)});
   if (!res.ok) throw new Error(res.status===422 ?
      "Use a full lab part number, a lab branch, and a valid date and quantity." :
      "The verified lab index is unavailable. Follow the local setup instructions to build it.");
   const data=await res.json(), copy=states[data.status] || states.insufficient_evidence;
   badge.textContent=copy[0].toUpperCase();badge.dataset.s=data.status;
   const heading=el("h3","headline",copy[1]), strip=el("div","metrics");
   const us=data.unit_price_usd;
   strip.append(metric(`Units available · ${data.stock?.snapshot_date || "no eligible snapshot"}`,data.available_units ?? "Unknown"),
                metric("Signed cost per unit",us == null ? "Unknown" : USD.format(Number(us))),
                metric("Payment term",data.payment_days == null ? "Unknown" : `Net ${data.payment_days}`));
   const notes=el("div","notice"), list=el("ul");
   notes.append(el("strong","","What a reviewer should know"));
   for(const msg of data.limitations || []) list.append(el("li","",msg));
   notes.append(list);out.replaceChildren(heading,strip,notes);
   for(const src of data.evidence || []){
    const details=el("details",""), id=src.source_id;
    const page=src.page ?? src.page_range?.[0] ?? "?";
    details.append(el("summary","",`${titles[src.kind]||"Supporting record"} · ${id} · p. ${page}`),
                   el("p","",src.text));
    if (/^\/compare\/source\/M-\d+-(CAT|AGR|AMD|INV|SOP)\?sha=[a-f0-9]{64}#page=[1-9][0-9]*$/.test(src.pdf_url || "")){
     const link=el("a","","Open the original PDF page ↗");link.href=src.pdf_url;link.target="_blank";link.rel="noopener";details.append(link);
    }
    out.append(details);
   }
  } catch(error) {
   badge.textContent="NOT CHECKED";out.replaceChildren(el("p","empty",error.message));
  } finally {
   run.disabled=false;choices.forEach(b=>{b.disabled=false;});out.setAttribute("aria-busy","false");
  }
 });
})();
