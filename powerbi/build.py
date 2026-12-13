"""Regenerate the local Desktop project from the reviewed M and DAX sources."""

import hashlib
import json
import re
from pathlib import Path

base = Path(__file__).resolve().parent
output = base / "generated"
report = output / "Marketing.Report"
semantic = output / "Marketing.SemanticModel"
definition = report / "definition"
prefix = "https://developer.microsoft.com/json-schemas/fabric/"


def save(path, data, schema=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if schema:
        data = {"$schema": prefix + schema + "/schema.json", **data}
    path.write_text(json.dumps(data, indent=2), encoding="utf8")


def uid(name):
    return hashlib.sha256(name.encode()).hexdigest()[:20]


save(
    output / "Marketing.pbip",
    dict(
        version="1.0",
        artifacts=[dict(report=dict(path=report.name))],
        settings=dict(enableAutoRecovery=True),
    ),
    "pbip/pbipProperties/1.0.0",
)
save(
    semantic / "definition.pbism",
    dict(version="1.0", settings={}),
    "item/semanticModel/definitionProperties/1.0.0",
)
save(
    report / "definition.pbir",
    dict(version="4.0", datasetReference=dict(byPath=dict(path="../" + semantic.name))),
    "item/report/definitionProperties/2.0.0",
)
m = (base / "power_query.m").read_text()
cols = {
    name: dict(re.findall(r'\{"(\w+)", ([\w. ]+)\}', types))
    for name, types in re.findall(r'= Read\("(\w+)", (.*)\)', m)
}
cols["customer_profiles"].update(
    month="type text", month_number="Int64.Type", segment="Int64.Type", name="type text"
)
sources = dict(
    Profiles="customer_profiles",
    Campaign="campaign_performance",
    Predictions="customer_predictions",
    Simulation="marketing_simulation",
    Metrics="model_metrics",
    Importance="feature_importance",
    Segments="cluster_profiles",
)
tables = {}
for table, source in sources.items():
    columns = [
        dict(
            name=c,
            sourceColumn=c,
            dataType={"type text": "string", "type number": "double", "Int64.Type": "int64"}[
                kind
            ],
            summarizeBy="none",
        )
        for c, kind in cols[source].items()
    ]
    if table == "Profiles":
        next(c for c in columns if c["name"] == "month")["sortByColumn"] = "month_number"
    tables[table] = dict(
        name=table,
        columns=columns,
        partitions=[
            dict(name=table, mode="import", source=dict(type="m", expression=f"Bank[{table}]"))
        ],
    )
measures = {}


def measure(table, name, expression, fmt):
    tables[table].setdefault("measures", []).append(
        dict(name=name, expression=expression, formatString=fmt)
    )
    measures[name] = table


for line in (base / "dax_measures.txt").read_text().splitlines():
    if not line:
        continue
    name, expr = line.split(" = ", 1)
    fmt = (
        "0.00%"
        if any(
            s in name
            for s in [
                "Rate",
                "Share",
                "ROI",
                "Improvement",
                "Response",
                "Precision",
                "Recall",
                "Propensity",
            ]
        )
        else "0.000"
        if name in ["Test F1", "Test AUC", "Conversion Lift"]
        else "#,0.00"
        if any(s in name for s in ["Cost", "Contribution", "Balance", "Profit"])
        else "#,0"
    )
    measure("Profiles", name, expr, fmt)
measure(
    "Metrics",
    "Validation AUC",
    'CALCULATE(MAX(Metrics[roc_auc]), Metrics[period] = "Validation")',
    "0.000",
)
measure("Importance", "AUC decrease", "MAX(Importance[auc_drop])", "0.0000")
tables["Predictions"]["columns"].append(
    dict(
        type="calculated",
        name="Score band",
        dataType="double",
        expression="ROUNDDOWN(Predictions[probability]*20,0)/20",
        formatString="0%",
        summarizeBy="none",
    )
)
rels = [
    dict(
        name=f"{src}_{dst}",
        fromTable=src,
        fromColumn=key,
        toTable=dst,
        toColumn=key,
        crossFilteringBehavior="oneDirection",
    )
    for src, dst, key in [
        ("Profiles", "Segments", "segment"),
        ("Campaign", "Profiles", "record_id"),
        ("Predictions", "Profiles", "record_id"),
    ]
]
expressions = [
    dict(
        name="DataFolder",
        kind="m",
        expression='"'
        + str(base.parent / "data/powerbi")
        + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
    ),
    dict(name="Bank", kind="m", expression=m.splitlines()),
]
save(
    semantic / "model.bim",
    dict(
        compatibilityLevel=1600,
        model=dict(
            culture="en-US",
            defaultPowerBIDataSourceVersion="powerBI_V3",
            expressions=expressions,
            tables=list(tables.values()),
            relationships=rels,
        ),
    ),
)


def emit(file, kind, data, version="1.0.0"):
    save(definition / file, data, "item/report/definition/" + kind + "/" + version)


emit("version.json", "versionMetadata", dict(version="2.0.0"))
emit(
    "report.json",
    "report",
    dict(
        themeCollection=dict(
            baseTheme=dict(
                name="CY24SU10", reportVersionAtImport="5.59", type="SharedResources"
            )
        ),
        resourcePackages=[
            dict(
                name="SharedResources",
                type="SharedResources",
                items=[
                    dict(name="CY24SU10", path="BaseThemes/CY24SU10.json", type="BaseTheme")
                ],
            )
        ],
    ),
    "2.1.0",
)
pages = []


def field(label):
    if label in measures:
        table, key, kind = measures[label], label, "Measure"
    else:
        table, key = label.split(".")
        assert key in [c["name"] for c in tables[table]["columns"]]
        kind = "Column"
    return dict(
        field={kind: dict(Expression=dict(SourceRef=dict(Entity=table)), Property=key)},
        queryRef=table + "." + key,
    )


def visual(kind, title, x, y, w, h, **roles):
    global index
    index += 1
    name = uid(page + str(index))
    state = {
        role: dict(projections=[field(v) for v in labels]) for role, labels in roles.items()
    }
    config = dict(visualType=kind, query=dict(queryState=state), drillFilterOtherVisuals=True)
    config["visualContainerObjects"] = dict(
        title=[
            dict(
                properties=dict(
                    show=dict(expr=dict(Literal=dict(Value="true"))),
                    text=dict(expr=dict(Literal=dict(Value="'" + title + "'"))),
                )
            )
        ]
    )
    emit(
        f"pages/{page}/visuals/{name}/visual.json",
        "visualContainer",
        dict(
            name=name,
            position=dict(x=x, y=y, width=w, height=h, z=index * 1000, tabOrder=index * 1000),
            visual=config,
        ),
        "2.1.0",
    )


def dashboard(title, cards, charts, slicers):
    global page, index
    page = uid(title)
    pages.append(page)
    index = 0
    emit(
        f"pages/{page}/page.json",
        "page",
        dict(name=page, displayName=title, displayOption="FitToPage", width=1440, height=900),
    )
    for i, (caption, fieldname) in enumerate(slicers):
        height = 870 // len(slicers)
        visual("slicer", caption, 12, 12 + i * height, 210, height - 8, Values=[fieldname])
    width = 1190 // len(cards)
    for i, card in enumerate(cards):
        visual("card", card, 236 + i * width, 12, width - 8, 130, Values=[card])
    for i, (kind, caption, axis, values) in enumerate(charts):
        roles = dict(Values=values) if kind == "tableEx" else dict(Category=[axis], Y=values)
        if title == "Marketing Strategy & ROI" and kind != "tableEx":
            roles.update(Category=["Simulation.fraction"], Series=["Simulation.strategy"])
        visual(kind, caption, 236 + 596 * (i % 2), 154 + 370 * (i // 2), 584, 355, **roles)


filters = [
    ("Age", "Profiles.age_group"),
    ("Occupation", "Profiles.job"),
    ("Education", "Profiles.education"),
    ("Month", "Profiles.month"),
    ("Segment", "Profiles.name"),
    ("Personal loan", "Profiles.loan"),
]
dashboard(
    "Executive Overview",
    ["Records", "Subscriptions", "Conversion Rate", "Mean Balance", "Campaign Contacts"],
    [
        ("lineChart", "Subscription share by month", "Profiles.month", ["Conversion Rate"]),
        (
            "clusteredColumnChart",
            "Monthly volume",
            "Profiles.month",
            ["Records", "Subscriptions"],
        ),
        ("clusteredBarChart", "Response by occupation", "Profiles.job", ["Conversion Rate"]),
        (
            "tableEx",
            "Hypothetical economics in EUR",
            None,
            [
                "Profiles.month",
                "Historical Cost EUR",
                "Historical Contribution EUR",
                "Historical ROI",
            ],
        ),
    ],
    filters,
)
dashboard(
    "Customer Segmentation",
    ["Records", "Conversion Rate", "Mean Balance", "Personal Loan Share", "Housing Share"],
    [
        ("clusteredBarChart", "Segment population", "Profiles.name", ["Records"]),
        ("clusteredBarChart", "Segment conversion", "Profiles.name", ["Conversion Rate"]),
        (
            "clusteredColumnChart",
            "Loan shares by age",
            "Profiles.age_group",
            ["Housing Share", "Personal Loan Share"],
        ),
        (
            "tableEx",
            "Profiles and proposed messages",
            None,
            ["Segments.name", "Segments.action", "Mean Balance", "Records"],
        ),
    ],
    filters,
)
dashboard(
    "Predictive Analytics",
    ["Test AUC", "Test Precision", "Test Recall", "Test F1", "Scored Records"],
    [
        ("clusteredBarChart", "Validation ROC-AUC", "Metrics.model", ["Validation AUC"]),
        (
            "clusteredColumnChart",
            "Score distribution",
            "Predictions.Score band",
            ["Scored Records"],
        ),
        ("lineChart", "Observed response by decile", "Predictions.decile", ["Decile Response"]),
        ("clusteredBarChart", "Permutation importance", "Importance.feature", ["AUC decrease"]),
    ],
    filters,
)
dashboard(
    "Marketing Strategy & ROI",
    ["Contacts Selected", "Simulated Rate", "Estimated Profit", "Estimated ROI"],
    [
        ("clusteredBarChart", "ROI by strategy", "Simulation.strategy", ["Estimated ROI"]),
        (
            "clusteredColumnChart",
            "Relative change vs random",
            "Simulation.strategy",
            ["Conversion Improvement"],
        ),
        (
            "clusteredColumnChart",
            "Cost per acquisition in EUR",
            "Simulation.strategy",
            ["Acquisition Cost"],
        ),
        (
            "tableEx",
            "Historical simulation | select one budget and strategy for cards",
            None,
            [
                "Simulation.strategy",
                "Simulation.fraction",
                "Simulated Rate",
                "Estimated Profit",
                "Estimated ROI",
            ],
        ),
    ],
    [
        ("Contact fraction", "Simulation.fraction"),
        ("Targeting strategy", "Simulation.strategy"),
    ],
)
emit("pages/pages.json", "pagesMetadata", dict(pageOrder=pages, activePageName=pages[0]))
