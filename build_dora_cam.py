#!/usr/bin/env python3
"""dora-alerts v3: dropdown-driven. $alert picks, $caturl derives from
the catalog metric, alertlist filters natively. No click-links, no
textbox plumbing."""
import json

d = json.load(open("dora-alerts.json"))
roster = next(p for p in d["panels"] if p.get("id") == 3)
roster["gridPos"] = {"h": 11, "w": 24, "x": 0, "y": 20}

DS = {"type": "prometheus"}

fire = {
    "id": 2, "type": "table", "title": "Firing — pick one",
    "gridPos": {"h": 16, "w": 8, "x": 0, "y": 4}, "datasource": DS,
    "targets": [{"refId": "A", "instant": True, "range": False, "format": "table",
                 "expr": 'ALERTS{alertstate="firing"}'}],
    "transformations": [
        {"id": "labelsToFields", "options": {}},
        {"id": "organize", "options": {
            "excludeByName": {"Time": True, "__name__": True, "alertstate": True,
                              "alertgroup": True, "job": True, "location": True,
                              "mfg": True, "sensor": True, "size": True, "addr": True,
                              "Value": True, "Value #A": True, "category": True},
            "renameByName": {"alertname": "Alert", "severity": "Severity",
                             "instance": "Instance"},
            "indexByName": {"Alert": 0, "Severity": 1, "Instance": 2}}}],
    "fieldConfig": {"defaults": {"custom": {"align": "center",
                                            "cellOptions": {"type": "auto"}}},
        "overrides": [
            {"matcher": {"id": "byName", "options": "Alert"}, "properties": [
                {"id": "custom.width", "value": 230},
                {"id": "custom.align", "value": "left"},
                {"id": "links", "value": [{
                    "title": "Focus this alert",
                    "url": "/d/dora-alerts?var-alert=${__data.fields.Alert}"}]}]},
            {"matcher": {"id": "byName", "options": "Severity"}, "properties": [
                {"id": "custom.cellOptions", "value": {"type": "color-background"}},
                {"id": "mappings", "value": [{"type": "value", "options": {
                    "critical": {"color": "red", "index": 0, "text": "CRIT"},
                    "warning": {"color": "orange", "index": 1, "text": "WARN"},
                    "info": {"color": "blue", "index": 2, "text": "INFO"}}}]}]}]},
    "options": {"showHeader": True, "cellHeight": "sm",
                "footer": {"show": False, "reducer": [], "fields": "", "countRows": False}},
}


stat = {
    "id": 1, "type": "stat", "title": "Firing alerts",
    "gridPos": {"h": 3, "w": 24, "x": 0, "y": 0}, "datasource": DS,
    "targets": [{"refId": "A", "instant": True, "range": False,
                 "expr": 'count(ALERTS{alertstate="firing"}) or vector(0)'}],
    "fieldConfig": {"defaults": {
        "unit": "none", "color": {"mode": "thresholds"},
        "thresholds": {"mode": "absolute", "steps": [
            {"color": "green", "value": None},
            {"color": "orange", "value": 1},
            {"color": "red", "value": 3}]}}, "overrides": []},
    "options": {"reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False},
                "colorMode": "background", "graphMode": "none",
                "textMode": "value_and_name", "noValue": "0 — all clear"},
}

alertlist = {
    "id": 6, "type": "alertlist",
    "title": 'Alerts — $alert',
    "gridPos": {"h": 16, "w": 8, "x": 8, "y": 4}, "datasource": DS,
    "options": {"alertInstanceLabelFilter": '{alertname=~"$alert"}',
                "alertName": "", "dashboardAlert": False, "maxItems": 50,
                "minGroupHeight": 25, "sortOrder": "ascending"},
}

cat = {
    "id": 4, "type": "text", "title": "Dora, reporting",
    "gridPos": {"h": 16, "w": 8, "x": 16, "y": 4},
    "options": {"mode": "markdown", "content":
        '<div style="text-align:center">'
        '<img src="${caturl}" height="340" '
        'style="border-radius:18px;box-shadow:0 4px 28px rgba(0,0,0,.5)"><br>'
        '<span style="color:#9aa;font-size:13px">station: <b>$alert</b></span></div>'},
}

d["templating"] = {"list": [
    {"name": "alert", "label": "Alert", "type": "query", "datasource": DS,
     "query": {"query": 'label_values(ALERTS{alertstate="firing"}, alertname)',
               "refId": "PrometheusVariableQueryEditor-VariableQuery"},
     "refresh": 1, "includeAll": False, "multi": False, "sort": 1,
     "current": {"text": "AllClear", "value": "AllClear"}, "hide": 0},
    {"name": "caturl", "label": "Cat URL", "type": "query", "datasource": DS,
     "query": 'label_values(alert_catalog_info{alertname=~"$alert"}, dora)',
     "definition": 'label_values(alert_catalog_info{alertname=~"$alert"}, dora)',
     "refresh": 1, "includeAll": False, "multi": False, "regex": "",
     "current": {}, "hide": 2},
]}

d["panels"] = [stat, fire, alertlist, cat, roster]
json.dump(d, open("dora-alerts.json", "w"), indent=2)
print("v3 written")
