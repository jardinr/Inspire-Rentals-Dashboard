import re

with open('Inspire_Rentals_Presentation.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix images
# Conference Chair CT
match = re.search(r'<img src="(data:image/jpeg;base64,[^"]+)" alt="Conference Chair Silver Grey">', content)
if match:
    b64_chair = match.group(1)
    content = re.sub(
        r'<img src="[^"]+" alt="Conference Chair Silver Grey CT">',
        f'<img src="{b64_chair}" alt="Conference Chair Silver Grey CT">',
        content
    )

# Stella Cafe Chair White
content = re.sub(
    r'<img src="[^"]+" alt="Stella Cafe Chair White JHB">',
    '<img src="https://images.unsplash.com/photo-1592078615290-033ee584e267?auto=format&fit=crop&w=400&h=160&q=80" alt="Stella Cafe Chair White JHB">',
    content
)

# Stella Cafe Chair Charcoal JHB
content = re.sub(
    r'<img src="[^"]+" alt="Stella Cafe Chair Charcoal JHB">',
    '<img src="https://images.unsplash.com/photo-1506439773649-6e0eb8cfb237?auto=format&fit=crop&w=400&h=160&q=80" alt="Stella Cafe Chair Charcoal JHB">',
    content
)

# Xavier Barstool Black CT
content = re.sub(
    r'<img src="[^"]+" alt="Xavier Barstool Black CT">',
    '<img src="https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&w=400&h=160&q=80" alt="Xavier Barstool Black CT">',
    content
)

# Cargo Barstool Black JHB
content = re.sub(
    r'<img src="[^"]+" alt="Cargo Barstool Black JHB">',
    '<img src="https://images.unsplash.com/photo-1505843490538-5133c6c7d0e1?auto=format&fit=crop&w=400&h=160&q=80" alt="Cargo Barstool Black JHB">',
    content
)

# Melville Dining Table CT
content = re.sub(
    r'<img src="[^"]+" alt="Melville Dining Table CT">',
    '<img src="https://images.unsplash.com/photo-1533090481720-856c6e3c1fdc?auto=format&fit=crop&w=400&h=160&q=80" alt="Melville Dining Table CT">',
    content
)

# 2. Modify Engine Panel
engine_panel_search = r'<div class="engine-label">CT Base Waste \(R\).*?</div>\s*<input type="number" id="ctWasteInput" class="engine-input" value="59320000" disabled>\s*<div class="engine-label">JHB Base Waste \(R\).*?</div>\s*<input type="number" id="jhbWasteInput" class="engine-input" value="90360000" disabled>'
engine_panel_replace = '''<div class="engine-label">CT Facility Area (m²)
                    <div class="engine-tooltip">Total usable square meters in Cape Town.</div>
                </div>
                <input type="number" id="ctSqmInput" class="engine-input" value="3000" oninput="recalculateAll()">
                
                <div class="engine-label">JHB Facility Area (m²)
                    <div class="engine-tooltip">Total usable square meters in Johannesburg.</div>
                </div>
                <input type="number" id="jhbSqmInput" class="engine-input" value="10000" oninput="recalculateAll()">'''
content = re.sub(engine_panel_search, engine_panel_replace, content, flags=re.DOTALL)

# 3. Rewrite Slide 4
slide_4_search = r'<!-- LEFT: stacking table -->.*?<!-- RIGHT: ideal sizing -->'
slide_4_replace = '''<!-- LEFT: Dead Stock Elimination -->
        <div>
            <div class="info-card" style="border-left:4px solid var(--danger); margin-bottom: 11px;">
                <div style="font-size:10.5px;font-weight:800;text-transform:uppercase;color:var(--danger);margin-bottom:9px;">Phase 1: Dead Stock Elimination</div>
                <p style="font-size:11px;color:var(--grey);line-height:1.5;margin-bottom:8px;">By clearing 100% of dead stock (zero rentals in 12+ months), we immediately reduce the required warehouse footprint. Items will be auctioned or sold through clearance channels.</p>
                <div style="display:flex; justify-content:space-between; background:var(--light-grey); padding: 8px; border-radius: 5px;">
                    <span style="font-size:10px;font-weight:700;color:var(--teal);">Target Space Freed:</span>
                    <span style="font-size:10px;font-weight:800;color:var(--danger);">~15-20% per facility</span>
                </div>
            </div>
            <div class="info-card" style="border-left:4px solid var(--gold);">
                <div style="font-size:10.5px;font-weight:800;text-transform:uppercase;color:var(--gold);margin-bottom:9px;">Phase 2: Underperforming Consolidation</div>
                <p style="font-size:11px;color:var(--grey);line-height:1.5;margin-bottom:8px;">Rightsizing underperforming categories (low utilization rates). Reducing stock depth to match actual peak demand curves frees up substantial space.</p>
                <div style="display:flex; justify-content:space-between; background:var(--light-grey); padding: 8px; border-radius: 5px;">
                    <span style="font-size:10px;font-weight:700;color:var(--teal);">Target Space Freed:</span>
                    <span style="font-size:10px;font-weight:800;color:var(--gold);">~25-30% per facility</span>
                </div>
            </div>
        </div>
        <!-- RIGHT: ideal sizing -->'''

content = re.sub(slide_4_search, slide_4_replace, content, flags=re.DOTALL)

# Update Slide 4 Header
content = re.sub(
    r'<div class="slide-label">Inventory Intelligence: Stacking &amp; Space</div>',
    '<div class="slide-label">Inventory Intelligence: Clearance &amp; Space</div>',
    content
)
content = re.sub(
    r'<p class="slide-sub">Applying category stacking factors to calculate minimum viable footprint for Inspire\'s active stock in each city after clearance.</p>',
    '<p class="slide-sub">Applying targeted dead stock elimination and underperforming stock consolidation to calculate minimum viable footprint for Inspire\'s active stock in each city.</p>',
    content
)

# Modify Slide 4 Storage Solution Recommendations
slide_4_ul_search = r'<div class="info-card" style="border-left:4px solid var\(--gold\);">\s*<div style="font-size:10\.5px;font-weight:800;text-transform:uppercase;color:var\(--gold\);margin-bottom:7px;">Storage Solution Recommendations</div>.*?</ul>\s*</div>'
slide_4_ul_replace = '''<div class="info-card" style="border-left:4px solid var(--teal);">
                <div style="font-size:10.5px;font-weight:800;text-transform:uppercase;color:var(--teal);margin-bottom:7px;">Footprint Reduction Strategy</div>
                <ul style="font-size:11px;color:var(--grey);line-height:1.8;padding-left:14px;">
                    <li><strong>Step 1</strong> — Isolate and extract all "Dead" flagged inventory</li>
                    <li><strong>Step 2</strong> — Right-size "Underperforming" bulk lines (e.g. Chairs)</li>
                    <li><strong>Step 3</strong> — Consolidate active stock into dense operational zones</li>
                    <li><strong>Step 4</strong> — Demarcate cleared space for sub-letting or downsizing</li>
                    <li><strong>Step 5</strong> — Liquidate extracted stock to recover working capital</li>
                </ul>
            </div>'''
content = re.sub(slide_4_ul_search, slide_4_ul_replace, content, flags=re.DOTALL)

# 4. Modify recalculateAll function
recalc_search = r'function recalculateAll\(\) \{.*?\}\n\n    function recalcPM'
recalc_replace = '''function recalculateAll() {
        const rentRate    = parseFloat(document.getElementById('rentInput').value)    || BASE_RATE;
        const subletRate  = parseFloat(document.getElementById('subletInput').value)  || 85;
        const recoveryPct = parseFloat(document.getElementById('recoveryInput').value)|| 35;
        
        const ctSqm       = parseFloat(document.getElementById('ctSqmInput') ? document.getElementById('ctSqmInput').value : 3000) || 3000;
        const jhbSqm      = parseFloat(document.getElementById('jhbSqmInput') ? document.getElementById('jhbSqmInput').value : 10000) || 10000;

        // Based on analysis, dead + underperforming accounts for ~40-45% of space.
        // We calculate waste based on the sqm input and rent rate!
        // Waste = (SQM * RentRate * 12) * WastePercentage
        const ctWastePct = 0.40;
        const jhbWastePct = 0.45;
        
        const ctWaste      = (ctSqm * rentRate * 12 * ctWastePct) / 1000000;   // R million
        const jhbWaste     = (jhbSqm * rentRate * 12 * jhbWastePct) / 1000000; // R million
        const totalWaste   = ctWaste + jhbWaste;             // R million

        // Phase targets: Phase 1 = CT total, Phase 2 = 60% JHB, Phase 3 = 40% JHB
        const phase1 = ctWaste;
        const phase2 = jhbWaste * 0.60;
        const phase3 = jhbWaste * 0.40;

        // Cash recovery (liquidation sales)
        const cashRecovery = totalWaste * recoveryPct / 100;

        // Sub-let opportunity: Space freed up.
        const ctSubletAnnual  = Math.round((ctSqm * ctWastePct) * subletRate * 12);
        const jhbSubletAnnual = Math.round((jhbSqm * jhbWastePct) * subletRate * 12);

        // ── UPDATE EVERY DISPLAY ──────────────────────────────────────
        // Slide 1 hero
        const el = id => document.getElementById(id);
        if (el('totalWasteHero'))    el('totalWasteHero').innerText    = fmt(totalWaste);

        // Slide 2 health strip
        if (el('totalWasteStrip'))   el('totalWasteStrip').innerText   = fmt(totalWaste);

        // Slide 5 — Cape Town
        if (el('ctRateDisplay'))     el('ctRateDisplay').innerText     = rentRate;
        if (el('ctWasteSub'))        el('ctWasteSub').innerText        = fmt(ctWaste);
        if (el('ctWasteDisplay'))    el('ctWasteDisplay').innerText    = fmt(ctWaste);

        // Slide 6 — JHB
        if (el('jhbRateDisplay'))    el('jhbRateDisplay').innerText    = rentRate;
        if (el('jhbWasteSub'))       el('jhbWasteSub').innerText       = fmt(jhbWaste);
        if (el('jhbWasteDisplay'))   el('jhbWasteDisplay').innerText   = fmt(jhbWaste);

        // Slide 7 — Roadmap
        if (el('roadmapRateDisplay')) el('roadmapRateDisplay').innerText = rentRate;
        if (el('totalWasteRoadmap')) el('totalWasteRoadmap').innerText  = fmt(totalWaste);
        if (el('totalWasteSummary')) el('totalWasteSummary').innerText  = fmt(totalWaste);
        if (el('phase1Target'))      el('phase1Target').innerText       = fmt(phase1);
        if (el('phase2Target'))      el('phase2Target').innerText       = fmt(phase2);
        if (el('phase3Target'))      el('phase3Target').innerText       = fmt(phase3);
        if (el('totalWasteFinal'))   el('totalWasteFinal').innerText    = fmt(totalWaste);
        if (el('cashRecoveryDisplay')) el('cashRecoveryDisplay').innerText = fmt(cashRecovery);
        if (el('recoveryPct'))       el('recoveryPct').innerText        = recoveryPct;

        // Slide 4 — sub-let displays
        document.querySelectorAll('.ct-sublet-display').forEach(e =>
            e.innerText = (ctSubletAnnual / 1000).toFixed(0) + 'K');
        document.querySelectorAll('.jhb-sublet-display').forEach(e =>
            e.innerText = (jhbSubletAnnual / 1000).toFixed(0) + 'K');
            
        // Also update Slide 3 health strip
        const slide3Health = document.querySelector('.health-strip .hp-val[style*="font-size:14px"]');
        if (slide3Health) {
            slide3Health.innerHTML = `6,128 flagged items &nbsp;&middot;&nbsp; CT: R${fmt(ctWaste)}M/yr wasted &nbsp;&middot;&nbsp; JHB: R${fmt(jhbWaste)}M/yr wasted`;
        }
    }

    function recalcPM'''
content = re.sub(recalc_search, recalc_replace, content, flags=re.DOTALL)

with open('Inspire_Rentals_Presentation.html', 'w', encoding='utf-8') as f:
    f.write(content)

with open('Inspire_Rentals_Presentation_CLEAN.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated HTML files successfully.")
