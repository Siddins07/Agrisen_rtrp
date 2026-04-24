Update and improve the AgriSen dashboard UI to make it more **farmer-friendly, intuitive, and simple to understand**.

The design should follow an **agriculture-themed interface with green tones, simple icons, and minimal complexity**, ensuring that even non-technical farmers can easily understand the information.

Implement the following improvements.

---

1. SIMPLIFIED SEASONAL CROP CALENDAR

Redesign the seasonal calendar to make it **much simpler and easier for farmers to understand**.

Avoid complex timeline bars or crowded visualizations.

Instead create a **Season-based crop calendar layout** with three clear sections:

Kharif Season
Rabi Season
Zaid Season

Each section should contain simple **crop cards** showing:

• Crop name
• Sowing months
• Harvesting months
• Small crop icon

Example card:

Rice 🌾
Sowing: June – July
Harvesting: October – November
Season: Kharif

Wheat 🌾
Sowing: October – November
Harvesting: March – April
Season: Rabi

Design the layout as **large readable cards arranged in rows**, instead of a complex month-by-month grid.

Use color coding:

Green → Kharif
Orange → Rabi
Blue → Zaid

Add a small **legend explaining the colors**.

The goal is to make the calendar **quickly understandable for farmers at a glance**.

---

2. LOCATION PERMISSION BEHAVIOR

Improve the location access flow for the application.

When the user first opens the platform, show a popup:

Title: Allow Location Access
Description: AgriSen needs your location to provide accurate crop recommendations.

Buttons:
• Allow Location
• Enter Location Manually

Behavior rules:

If the user clicks **Allow Location**:
• The system automatically detects location.
• The manual location input field in the farm details form should be **hidden or removed**.

If the user clicks **Enter Location Manually**:
• The manual location field should appear in the farm input section.

This ensures the UI does not show unnecessary fields and keeps the interface clean.

---

3. SMART LOCATION INPUT WITH AUTO-SUGGESTIONS

When the user chooses to **enter location manually**, the location input should be designed as an intelligent search field.

Design a text input box labeled:

Location / State

Behavior:

As the user types each character, a dropdown should appear showing **suggested states or regions that match the typed letters**.

Example interaction:

User types: A

Dropdown suggestions:
Andhra Pradesh
Arunachal Pradesh
Assam

User types: An

Dropdown suggestions:
Andhra Pradesh

User types: Ka

Dropdown suggestions:
Karnataka
Kerala

Each suggestion should appear in a **clean dropdown list** where the user can click to select the correct state.

Add a small **location pin icon inside the input field**.

The dropdown should appear below the input box and update dynamically as the user types.

This design should resemble **modern location search interfaces used in maps or travel apps**.

---

4. DESIGN STYLE

Ensure the improved UI follows these principles:

• farmer-friendly interface
• large readable text
• simple icons for crops and seasons
• clean layout with minimal clutter
• green agriculture-themed color palette
• rounded cards and soft shadows

The interface should feel like a **smart farming assistant platform designed for real farmers**, not a complex technical dashboard.
