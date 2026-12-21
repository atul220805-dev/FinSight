"""Regenerate the two fictional PDFs with the runtime dependencies."""
from pathlib import Path
import pymupdf

for name, pages in {
    "Cedar": [
        "Revenue rose from INR 800 crore in FY2023 to INR 920 crore in FY2024 and INR 1058 crore in FY2025.",
        "Operating margin fell from 20% to 18% in FY2025. The decline was driven by higher freight costs and warehouse rent.",
        "Risk factors include supplier concentration. Two suppliers account for 62% of components.",
        "Management plans to expand distribution in western India through regional partners."
    ],
    "Lumen": [
        "Revenue rose from INR 500 crore in FY2023 to INR 605 crore in FY2025.",
        "Operating margin reached 22% in FY2025 as automation reduced processing costs.",
        "Foreign exchange volatility is a risk because export contracts are denominated in euros.",
        "Management expects to open a design centre in Pune next year."
    ]
}.items():
    with pymupdf.open() as doc:
        for i,body in enumerate(pages,1):
            pg = doc.new_page()
            pg.insert_text((60,80), name+"   /   FY2025 annual review", fontsize=22)
            pg.insert_textbox((60,130,520,600),body,fontsize=16)
            pg.insert_text((60,740),f"FICTIONAL DEMO     /     {i}")
        doc.save(Path(__file__).with_name(name+".pdf"))
