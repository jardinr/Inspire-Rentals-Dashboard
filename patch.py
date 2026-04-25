import os

with open('Inspire_Rentals_Presentation_CLEAN.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_slide = """<!-- ══════════════════════════════════════════════════════════════════
     SLIDE 4 — FOOTPRINT REDUCTION
════════════════════════════════════════════════════════════════════ -->
<div class="slide" style="background:var(--light-grey);">
    <div class="slide-label">Inventory Intelligence: Right-Sizing</div>
    <h2 class="slide-title">Footprint Reduction via Stock Liquidation</h2>
    <p class="slide-sub">Eliminating dead and underperforming stock directly correlates to a reduced square meterage requirement, allowing for significant sub-letting revenue or facility downsizing.</p>
    
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:26px;">
        <!-- LEFT: Liquidation Impact -->
        <div>
            <div class="stats-box" style="padding:20px;">
                <h3 style="font-size:14px;color:var(--teal);margin-bottom:15px;text-transform:uppercase;">Volume Reduction Strategy</h3>
                
                <div style="margin-bottom:15px;">
                    <div style="display:flex;justify-content:space-between;margin-bottom:5px;">
                        <span style="font-size:12px;font-weight:700;">1. Eliminate Dead Stock</span>
                        <span style="font-size:12px;color:var(--danger);font-weight:800;">-17% Volume</span>
                    </div>
                    <div style="height:8px;background:#e0e0e0;border-radius:4px;overflow:hidden;">
                        <div style="width:17%;height:100%;background:var(--danger);"></div>
                    </div>
                    <div style="font-size:9px;color:var(--grey);margin-top:3px;">Immediate shedding of 1,282 non-moving SKUs.</div>
                </div>

                <div style="margin-bottom:15px;">
                    <div style="display:flex;justify-content:space-between;margin-bottom:5px;">
                        <span style="font-size:12px;font-weight:700;">2. Cull Underperforming</span>
                        <span style="font-size:12px;color:var(--gold);font-weight:800;">-41% Volume</span>
                    </div>
                    <div style="height:8px;background:#e0e0e0;border-radius:4px;overflow:hidden;">
                        <div style="width:41%;height:100%;background:var(--gold);"></div>
                    </div>
                    <div style="font-size:9px;color:var(--grey);margin-top:3px;">Aggressive clearance of 4,846 low-margin/low-rotation items.</div>
                </div>
                
                <div>
                    <div style="display:flex;justify-content:space-between;margin-bottom:5px;">
                        <span style="font-size:12px;font-weight:700;">3. Retain Healthy Core</span>
                        <span style="font-size:12px;color:var(--success);font-weight:800;">42% Retained</span>
                    </div>
                    <div style="height:8px;background:#e0e0e0;border-radius:4px;overflow:hidden;">
                        <div style="width:42%;height:100%;background:var(--success);"></div>
                    </div>
                    <div style="font-size:9px;color:var(--grey);margin-top:3px;">1,146 high-performing SKUs retained for core operations.</div>
                </div>
            </div>
            <div class="info-card" style="border-left:4px solid var(--gold);padding:15px;">
                <div style="font-size:10.5px;font-weight:800;text-transform:uppercase;color:var(--gold);margin-bottom:7px;">Strategic Real Estate Shift</div>
                <p style="font-size:10.5px;color:var(--grey);line-height:1.5;">
                    By shifting focus from speculative stacking efficiency to <strong>data-driven volume eradication</strong>, removing 58% of aggregate dead/underperforming inventory directly frees up an equivalent percentage of warehouse footprint, generating massive operational cash flow.
                </p>
            </div>
        </div>

        <!-- RIGHT: ideal sizing -->
        <div>
            <div class="info-card" style="margin-bottom:11px;border-left:4px solid var(--teal);">
                <div style="font-size:10.5px;font-weight:800;text-transform:uppercase;color:var(--teal);margin-bottom:9px;">Ideal Facility Size — Post Clearance</div>
                <div style="display:grid;grid-template-columns:1fr;gap:11px;">
                    <div style="background:var(--light-grey);border-radius:8px;padding:15px;">
                        <div class="metric-label">Cape Town (Current: <span id="ctSqmDisplay">3,000</span> m²)</div>
                        <div style="display:flex;justify-content:space-between;align-items:baseline;">
                            <div style="font-size:24px;font-weight:900;color:var(--teal);margin:4px 0;"><span id="ctIdealFull">1,260</span> m²</div>
                            <div style="font-size:11px;color:var(--success);font-weight:700;">Target Reduction: <span id="ctSubletSqm">1,740</span> m²</div>
                        </div>
                        <div style="font-size:9.5px;color:var(--grey);">Target footprint based on retaining 42% of volume (Healthy Core).</div>
                        <div style="margin-top:7px;font-size:10.5px;color:var(--success);font-weight:800;background:rgba(16,185,129,0.1);padding:5px 8px;border-radius:4px;display:inline-block;">Sub-let revenue potential: R<span class="ct-sublet-display">1.77M</span>/yr</div>
                    </div>
                    <div style="background:var(--light-grey);border-radius:8px;padding:15px;">
                        <div class="metric-label">Johannesburg (Current: <span id="jhbSqmDisplay">10,000</span> m²)</div>
                        <div style="display:flex;justify-content:space-between;align-items:baseline;">
                            <div style="font-size:24px;font-weight:900;color:var(--teal);margin:4px 0;"><span id="jhbIdealFull">4,200</span> m²</div>
                            <div style="font-size:11px;color:var(--success);font-weight:700;">Target Reduction: <span id="jhbSubletSqm">5,800</span> m²</div>
                        </div>
                        <div style="font-size:9.5px;color:var(--grey);">Target footprint based on retaining 42% of volume (Healthy Core).</div>
                        <div style="margin-top:7px;font-size:10.5px;color:var(--success);font-weight:800;background:rgba(16,185,129,0.1);padding:5px 8px;border-radius:4px;display:inline-block;">Sub-let revenue potential: R<span class="jhb-sublet-display">5.91M</span>/yr</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
"""

new_lines = lines[:349] + [new_slide] + lines[413:]

with open('Inspire_Rentals_Presentation_CLEAN.html', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print('Patch applied successfully')
