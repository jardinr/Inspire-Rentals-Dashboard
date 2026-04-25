import re, sys
sys.stdout.reconfigure(encoding="utf-8")

with open("Inspire_Rentals_Presentation.html", encoding="utf-8") as f:
    html = f.read()

# ── 1. Required element IDs ──────────────────────────────────────────
REQUIRED_IDS = [
    "totalWasteHero", "totalWasteStrip",
    "ctRateDisplay", "ctWasteSub", "ctWasteDisplay",
    "jhbRateDisplay", "jhbWasteSub", "jhbWasteDisplay",
    "roadmapRateDisplay", "totalWasteRoadmap", "totalWasteSummary",
    "phase1Target", "phase2Target", "phase3Target",
    "totalWasteFinal", "cashRecoveryDisplay", "recoveryPct",
    "rentInput", "subletInput", "pmInput", "recoveryInput",
    "pmBudgetDisplay", "pmTotalDisplay", "pmTotalDisplay2",
    "btnBack", "btnNext", "progress", "slideLabel", "ep",
]

missing = [i for i in REQUIRED_IDS if f'id="{i}"' not in html]
print(f"[IDs]  {len(REQUIRED_IDS) - len(missing)}/{len(REQUIRED_IDS)} present", end="")
if missing:
    print(f"  MISSING: {missing}")
else:
    print("  -- ALL OK")

# ── 2. JS engine checks ──────────────────────────────────────────────
checks = {
    "rentInput in JS":  "rentInput",
    "BASE_RATE const":  "BASE_RATE",
    "scaleFactor":      "scaleFactor",
    "CT_BASE_WASTE":    "CT_BASE_WASTE",
    "JHB_BASE_WASTE":   "JHB_BASE_WASTE",
    "fmt() helper":     "function fmt",
    "recalculateAll":   "function recalculateAll",
    "recalcPM":         "function recalcPM",
    "updateSlide":      "function updateSlide",
}
for label, token in checks.items():
    status = "OK" if token in html else "MISSING"
    print(f"[JS]   {label}: {status}")

# ── 3. Input defaults ────────────────────────────────────────────────
rent_default  = re.search(r'id="rentInput"[^>]*value="(\d+)"',     html)
sub_default   = re.search(r'id="subletInput"[^>]*value="(\d+)"',   html)
pm_default    = re.search(r'id="pmInput"[^>]*value="(\d+)"',       html)
rec_default   = re.search(r'id="recoveryInput"[^>]*value="(\d+)"', html)
print(f"[VARS] Rent default: R{rent_default.group(1) if rent_default else 'NOT FOUND'}/m2/pm")
print(f"[VARS] Sub-let default: R{sub_default.group(1) if sub_default else 'NOT FOUND'}/m2/pm")
print(f"[VARS] PM budget default: R{pm_default.group(1) if pm_default else 'NOT FOUND'}/month")
print(f"[VARS] Recovery default: {rec_default.group(1) if rec_default else 'NOT FOUND'}%")

# ── 4. File summary ──────────────────────────────────────────────────
lines = html.count("\n")
print(f"[FILE] {len(html):,} bytes, {lines:,} lines")
print("[DONE] Validation complete.")
