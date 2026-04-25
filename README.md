# Inspire Rentals Stock Optimization Dashboard

## Overview
This repository contains the integrated executive dashboard for Inspire Rentals. It features a self-contained HTML presentation with live data injection from Excel/CSV sources.

## Features
- **Integrated Strategic Recovery**: A comprehensive view of inventory health and margin analysis.
- **Dynamic Data Injection**: Automated pipeline to sync Excel data into a searchable, paginated HTML dashboard.
- **Store-Specific Insights**: Dedicated slides for Cape Town and Johannesburg hubs.
- **Zero-Install Architecture**: Runs locally with a minimal Python bridge for advanced features.

## How to Use
1. **Refresh Data**: Run `Launch_Executive_Dashboard.bat` to sync the latest data from the Excel workbooks and launch the presentation.
2. **View Presentation**: Open `Inspire_Rentals_Presentation.html` in any modern browser.
3. **Lease Intelligence**: Keep `lease_bridge.py` running (automatically started by the .bat) to enable PDF intelligence features.

## Key Files
- `Inspire_Rentals_Presentation.html`: The main dashboard file.
- `embed_data.py`: The core engine that injects CSV data into the HTML markers.
- `Refresh_Dashboard_Data.py`: Orchestrates the data sync process.
- `Launch_Executive_Dashboard.bat`: The primary entry point for users.

## Project Status: Stable
The dashboard is currently in a "frozen" production state for executive presentation.
- Slide 6: Cape Town Liquidation Targets (Verified)
- Slide 8: Johannesburg Liquidation Targets (Verified)
