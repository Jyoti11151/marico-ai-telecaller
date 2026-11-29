"""Write a self-contained snapshot of the dashboard (opens by double-click, no server): outputs/dashboard.html"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from marico_agent import dashboard, config
html = open(os.path.join(config.ROOT, "web", "dashboard.html"), encoding="utf-8").read()
data = json.dumps(dashboard.payload(), ensure_ascii=False, default=str).replace("</", "<\\/")
open(os.path.join(config.OUT, "dashboard.html"), "w", encoding="utf-8").write(html.replace("<script>\nconst $=", f"<script>window.__DATA__={data};</script>\n<script>\nconst $=", 1))
print("outputs/dashboard.html written")
