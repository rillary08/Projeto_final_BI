"""Apply the executive CAGED layout to the PBIR report and its theme."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "dashboard" / "projeto_final.Report"
PAGE_ID = "5c326c2a40349d629468"
PAGE_DIR = REPORT / "definition" / "pages" / PAGE_ID
VIS_DIR = PAGE_DIR / "visuals"
THEME = REPORT / "StaticResources" / "RegisteredResources" / "Frontier7686350416779972.json"
MODEL_DIR = ROOT / "dashboard" / "projeto_final.SemanticModel" / "definition" / "tables"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def expr(value):
    return {"expr": {"Literal": {"Value": value}}}

def col(entity, prop, label=None):
    label = label or prop
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": label, "displayName": label}

def measure(prefix, label=None):
    text = (MODEL_DIR / "Medidas.tmdl").read_text(encoding="utf-8")
    candidates = re.findall(r"^\s*measure '([^']+)'", text, flags=re.MULTILINE)
    prop = next((item for item in candidates if item.replace("\ufffd", "").startswith(prefix)), None)
    if not prop:
        raise ValueError(f"Não encontrei a medida iniciada por {prefix!r}")
    label = label or prop
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": prop}},
            "queryRef": f"Medidas.{prop}", "nativeQueryRef": label, "displayName": label}

def update_age_dimension():
    path = MODEL_DIR / "dim_faixa_etaria.tmdl"
    text = path.read_text(encoding="utf-8")
    start = text.index("\tpartition dim_faixa_etaria = m")
    end = text.index("\n\tannotation PBI_NavigationStepName", start)
    partition = '''\tpartition dim_faixa_etaria = m
\t\tmode: import
\t\tsource =
\t\t\t\t#table(
\t\t\t\t\ttype table [id_faixa_etaria = Int64.Type, faixa_etaria = text],
\t\t\t\t\t{
\t\t\t\t\t\t{1, "< 18 anos"}, {2, "18 a 24 anos"}, {3, "25 a 29 anos"},
\t\t\t\t\t\t{4, "30 a 39 anos"}, {5, "40 a 49 anos"}, {6, "50 a 59 anos"},
\t\t\t\t\t\t{7, "60+ anos"}, {8, "Não informado"}
\t\t\t\t\t}
\t\t\t\t)
'''
    path.write_text(text[:start] + partition + text[end:], encoding="utf-8")

def update_salary_unit_labels():
    path = MODEL_DIR / "fato_movimentacoes.tmdl"
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if '"descricao_unidade_salarial"' in line and "Table.AddColumn" in line:
            lines[i] = '\t\t\t\t    #"Personalização Adicionada3" = Table.AddColumn(#"Tipo Alterado2", "descricao_unidade_salarial", each if [unidadesalariocodigo] = 1 then "Hora" else if [unidadesalariocodigo] = 2 then "Dia" else if [unidadesalariocodigo] = 3 then "Semana" else if [unidadesalariocodigo] = 4 then "Quinzena" else if [unidadesalariocodigo] = 5 then "Mês" else if [unidadesalariocodigo] = 6 then "Tarefa" else if [unidadesalariocodigo] = 7 then "Variável" else if [unidadesalariocodigo] = 99 then "Não identificado" else "Código desconhecido")'
            break
    else:
        raise ValueError("Não encontrei a coluna descricao_unidade_salarial na consulta da fato")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def visual_file(name):
    return VIS_DIR / name / "visual.json"

def container(title=None, background="#FFFFFF", text_color="#1E1B4B"):
    objects = {
        "background": [{"properties": {"show": expr("true"), "color": {"solid": {"color": expr(f"'{background}'")}}, "transparency": expr("0D")}}],
        "border": [{"properties": {"show": expr("true"), "color": {"solid": {"color": expr("'#E2E8F0'")}}, "radius": expr("8L")}}],
        "dropShadow": [{"properties": {"show": expr("true")}}]
    }
    if title:
        objects["title"] = [{"properties": {"show": expr("true"), "text": expr("'" + title.replace("'", "''") + "'"), "fontSize": expr("14D"), "fontColor": {"solid": {"color": expr(f"'{text_color}'")}}}}]
    return objects

def project(visual, role, projections):
    visual.setdefault("query", {}).setdefault("queryState", {})[role] = {"projections": projections}

def write_visual(name, visual_type, pos, roles=None, title=None, objects=None):
    path = visual_file(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json",
            "name": name, "position": dict(zip(("x", "y", "z", "width", "height", "tabOrder"), (*pos, 0))),
            "visual": {"visualType": visual_type, "query": {"queryState": {role: {"projections": projections} for role, projections in (roles or {}).items()}},
                       "visualContainerObjects": container(title), "drillFilterOtherVisuals": True}}
    if objects:
        data["visual"]["objects"] = objects
    save(path, data)

def main():
    VIS_DIR.mkdir(parents=True, exist_ok=True)
    existing = {p.name: load(p / "visual.json") for p in VIS_DIR.iterdir() if p.is_dir() and (p / "visual.json").exists()}

    # KPI row: the container title is the only label source.
    kpis = [
        ("cb2143cb9a2ef53abaf6", "Total Movimenta", "Movimentações", 30),
        ("1621bc251209cc4fe4c5", "Total Admiss", "Admissões", 406),
        ("ae438cecad2f4dc20af3", "Total Desligamentos", "Desligamentos", 782),
        ("ec6a09453fe2e7bf2827", "Saldo de Empregos", "Saldo líquido", 1158),
        ("78a1ed230cae4cf1b757", "Sal", "Salário médio válido", 1534),
    ]
    for name, prop, title, x in kpis:
        data = existing[name]
        data["position"].update({"x": x, "y": 130, "z": 2000, "width": 356, "height": 150, "tabOrder": x})
        data["visual"]["visualContainerObjects"] = container(title)
        data["visual"].setdefault("objects", {})["categoryLabels"] = [{"properties": {"show": expr("false")}}]
        data["visual"]["objects"]["label"] = [{"properties": {"show": expr("false")}}]
        save(visual_file(name), data)

    # Three balanced analyses: monthly flows, age profile, and salary payment unit.
    trend = existing["9f5f372a36c74c3b6f60"]
    trend["position"].update({"x": 30, "y": 315, "z": 5000, "width": 900, "height": 405, "tabOrder": 5000})
    trend["visual"]["visualContainerObjects"] = container("Admissões e desligamentos | evolução mensal")
    trend["visual"].setdefault("objects", {})["lineStyles"] = [{"properties": {"strokeWidth": expr("3D"), "lineChartType": expr("'smooth'"), "showMarker": expr("true")}}]
    trend["visual"]["objects"]["legend"] = [{"properties": {"show": expr("true"), "position": expr("'Bottom'")}}]
    trend["visual"]["objects"]["categoryAxis"] = [{"properties": {"gridlineShow": expr("false")}}]
    trend["visual"]["objects"]["valueAxis"] = [{"properties": {"gridlineShow": expr("false")}}]
    save(visual_file("9f5f372a36c74c3b6f60"), trend)

    age = existing["9a18007b850fc2966c20"] if "9a18007b850fc2966c20" in existing else None
    if age:
        age["position"].update({"x": 950, "y": 315, "z": 5000, "width": 440, "height": 405, "tabOrder": 6000})
        age["visual"]["visualType"] = "clusteredBarChart"
        project(age["visual"], "Category", [col("dim_faixa_etaria", "faixa_etaria", "Faixa etária")])
        project(age["visual"], "Y", [measure("Total Movimenta", "Movimentações")])
        age["visual"]["visualContainerObjects"] = container("Movimentações por faixa etária")
        age["visual"].setdefault("objects", {})["categoryAxis"] = [{"properties": {"axisType": expr("'Categorical'"), "gridlineShow": expr("false")}}]
        save(visual_file("9a18007b850fc2966c20"), age)
    else:
        write_visual("perfil_faixa_etaria", "clusteredBarChart", (950,315,5000,440,405),
                     {"Category":[col("dim_faixa_etaria","faixa_etaria","Faixa etária")],"Y":[measure("Total Movimenta","Movimentações")]},
                     "Movimentações por faixa etária", {"categoryAxis":[{"properties":{"axisType":expr("'Categorical'"),"gridlineShow":expr("false")}}]})

    write_visual("unidade_salarial_chart", "clusteredBarChart", (1400,315,5000,490,405),
                 {"Category":[col("fato_movimentacoes","descricao_unidade_salarial","Unidade de pagamento")],"Y":[measure("Total Movimenta","Movimentações")]},
                 "Movimentações por unidade de pagamento salarial",
                 {"categoryAxis":[{"properties":{"axisType":expr("'Categorical'"),"gridlineShow":expr("false")}}]})
    unit_path = visual_file("unidade_salarial_chart")
    unit_data = load(unit_path)
    unit_data["visual"]["query"]["sortDefinition"] = {"sort":[{"field":measure("Total Movimenta") ["field"],"direction":"Descending"}],"isDefaultSort":True}
    save(unit_path, unit_data)

    # Dropdown filters in the header.
    slicers = [("filtro_competencia","dCalendario","NomeMes","Competência",900,270),
               ("filtro_faixa_etaria","dim_faixa_etaria","faixa_etaria","Faixa etária",1180,300),
               ("filtro_unidade_salarial","fato_movimentacoes","descricao_unidade_salarial","Unidade salarial",1490,400)]
    for name, entity, prop, label, x, width in slicers:
        write_visual(name, "slicer", (x,35,800,width,70), {"Values":[col(entity,prop,label)]},
                     label, {"data":[{"properties":{"mode":expr("'Dropdown'")}}]})

    # Sector ranking with monthly context, replacing the old isolated sector chart.
    write_visual("detalhamento_acionavel", "tableEx", (30,750,7000,1860,300),
                 {"Values":[col("dCalendario","NomeMes","Competência"),col("dim_setor","setor","Setor"),
                            measure("Total Movimenta","Movimentações"),measure("Total Admiss","Admissões"),
                            measure("Total Desligamentos","Desligamentos"),measure("Saldo de Empregos","Saldo líquido"),
                            measure("Sal","Salário médio válido")]},
                 "Detalhamento mensal por setor | explore os filtros acima")

    # Header band and explicit context for the 2025 client readout.
    write_visual("cabecalho_executivo", "textbox", (30,20,0,1840,95), title=None,
                 objects={"general":[{"properties":{"paragraphs":[{"textRuns":[{"value":"Mercado de trabalho | Distrito Federal","textStyle":{"fontFamily":"Segoe UI Semibold","fontSize":24,"color":"#FFFFFF","bold":True}},{"value":"   •   CAGED | Competências de 2025","textStyle":{"fontFamily":"Segoe UI","fontSize":14,"color":"#EDE9FE"}}]}]}}]})
    header = load(visual_file("cabecalho_executivo"))
    header["visual"]["visualContainerObjects"] = {"background":[{"properties":{"show":expr("true"),"color":{"solid":{"color":expr("'#5B21B6'")}},"transparency":expr("0D")}}],
                                                  "border":[{"properties":{"show":expr("true"),"color":{"solid":{"color":expr("'#5B21B6'")}},"radius":expr("8L")}}]}
    save(visual_file("cabecalho_executivo"), header)

    # Retain the existing sector analysis as the lower detail table's scope.
    sector = existing.get("f14344f955e19383dcae")
    if sector:
        sector["isHidden"] = True
        save(visual_file("f14344f955e19383dcae"), sector)

    page_path = PAGE_DIR / "page.json"
    page = load(page_path)
    page["displayName"] = "Visão Geral | CAGED DF"
    page["objects"]["background"] = [{"properties":{"color":{"solid":{"color":{"expr":{"Literal":{"Value":"'#F4F5F9'"}}}}},"transparency":{"expr":{"Literal":{"Value":"0D"}}}}}]
    save(page_path, page)

    # Apply palette to the active custom theme, keeping the existing theme identity.
    theme = load(THEME)
    theme["name"] = "CAGED Executivo | Roxo e Azul"
    theme["dataColors"] = ["#5B21B6", "#2563EB", "#8B5CF6", "#1E1B4B", "#64748B", "#38BDF8"]
    theme["background"] = "#F4F5F9"
    theme["foreground"] = "#1E1B4B"
    theme["foregroundNeutralSecondary"] = "#64748B"
    theme["tableAccent"] = "#5B21B6"
    theme["textClasses"]["callout"].update({"fontFace":"Segoe UI Semibold","color":"#1E1B4B"})
    theme["textClasses"]["title"].update({"fontFace":"Segoe UI Semibold","color":"#1E1B4B"})
    theme["textClasses"]["label"].update({"fontFace":"Segoe UI","color":"#64748B"})
    global_style = theme.setdefault("visualStyles", {}).setdefault("*", {}).setdefault("*", {})
    global_style["background"] = [{"show":True,"color":{"solid":{"color":"#FFFFFF"}},"transparency":0}]
    global_style["border"] = [{"show":True,"width":1,"radius":8,"color":{"solid":{"color":"#E2E8F0"}}}]
    global_style["dropShadow"] = [{"show":True,"preset":"Custom","angle":90,"shadowDistance":2,"shadowBlur":5,"shadowSpread":0,"transparency":90}]
    theme.setdefault("visualStyles", {}).setdefault("slicer", {}).setdefault("*", {})["data"] = [{"mode":"Dropdown"}]
    theme["visualStyles"].setdefault("cardVisual", {}).setdefault("*", {})["categoryLabels"] = [{"show":False}]
    theme["visualStyles"]["cardVisual"]["*"]["label"] = [{"show":False}]
    theme["visualStyles"].setdefault("page", {}).setdefault("*", {})["background"] = [{"color":{"solid":{"color":"#F4F5F9"}},"transparency":0}]
    save(THEME, theme)

if __name__ == "__main__":
    main()
