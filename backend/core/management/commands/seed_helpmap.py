import json
import re
from pathlib import Path
from django.core.management.base import BaseCommand
from core.models import District, HelpCategory

class Command(BaseCommand):
    help = "Load Bangladesh district centers and default HelpMap categories from bundled GeoJSON."
    def handle(self, *args, **options):
        path = Path(__file__).resolve().parents[4] / "data" / "bangladesh" / "districts.geojson"
        data = json.loads(path.read_text(encoding="utf-8"))
        aliases = {"Brahamanbaria":"Brahmanbaria", "Bogra":"Bogura", "Barisal":"Barishal", "Chittagong":"Chattogram", "Comilla":"Cumilla", "Jessore":"Jashore", "Khagrachari":"Khagrachhari"}
        def points(coords):
            if not coords: return []
            if isinstance(coords[0], (int, float)): return [coords]
            return [p for part in coords for p in points(part)]
        for feature in data["features"]:
            props = feature["properties"]
            source_name = props.get("shapeName") or props.get("ADM2_EN")
            name = aliases.get(source_name, source_name)
            pts = points(feature["geometry"]["coordinates"])
            # A stable interior-ish marker is approximated with the geometry's coordinate bounds center.
            lat = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
            lon = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
            defaults = {"name_en":name,"name_bn":"","division":"","center_latitude":lat,"center_longitude":lon,"active":True}
            existing = District.objects.filter(name_en__in=[source_name, name]).first()
            if existing:
                for field, value in defaults.items(): setattr(existing, field, value)
                existing.code = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
                existing.save()
            else:
                code = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
                District.objects.update_or_create(code=code, defaults=defaults)
        for order, (slug, en, bn) in enumerate([("food","Food and essentials","খাদ্য ও প্রয়োজনীয় সামগ্রী"),("health","Health and medical","স্বাস্থ্য ও চিকিৎসা"),("shelter","Shelter","আশ্রয়"),("education","Education","শিক্ষা"),("transport","Transport","যাতায়াত"),("other","Other assistance","অন্যান্য সহায়তা")]):
            HelpCategory.objects.update_or_create(slug=slug, defaults={"name_en":en,"name_bn":bn,"sort_order":order,"active":True})
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(data['features'])} district boundaries and 6 categories."))
