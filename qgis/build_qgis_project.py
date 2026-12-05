"""
build_qgis_project.py - build the QGIS project and export the maps.

Run with the Python that ships with QGIS (3.28 or later), from the repo root:
    Windows (OSGeo4W shell):  python-qgis qgis/build_qgis_project.py
    Linux:                    QT_QPA_PLATFORM=offscreen python3 qgis/build_qgis_project.py

Creates qgis/kebbi_livelihoods.qgz (relative paths, so it opens anywhere the
repo is cloned) and exports two A4 maps to outputs/maps/.
"""
import os
import sys
from pathlib import Path

from qgis.core import (
    QgsApplication, QgsProject, QgsVectorLayer, QgsGraduatedSymbolRenderer, QgsClassificationJenks,
    QgsStyle, QgsFillSymbol, QgsPalLayerSettings, QgsTextFormat, QgsVectorLayerSimpleLabeling,
    QgsTextBufferSettings, QgsPrintLayout, QgsLayoutItemMap, QgsLayoutItemLabel, QgsLayoutItemLegend,
    QgsLayoutItemScaleBar, QgsLayoutPoint, QgsLayoutSize, QgsUnitTypes, QgsLayoutExporter,
    QgsRectangle, QgsLayoutItemPicture, QgsRasterLayer, QgsLegendStyle, QgsRendererRange,
)
from qgis.PyQt.QtGui import QColor, QFont

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "geo"
FILES = {"lga_indicators": GEO / "kebbi_lga_indicators.geojson",
         "state_outline": GEO / "kebbi_state_outline.geojson"}
OUT = ROOT / "outputs" / "maps"
OUT.mkdir(parents=True, exist_ok=True)
QGZ = ROOT / "qgis" / "kebbi_livelihoods.qgz"

qgs = QgsApplication([], False)
qgs.initQgis()
project = QgsProject.instance()
project.clear()
project.setTitle("Kebbi livelihoods programme: LGA outcome maps")
from qgis.core import QgsCoordinateReferenceSystem
project.setCrs(QgsCoordinateReferenceSystem("EPSG:32631"))  # UTM 31N, suits Kebbi


def layer(name, table):
    lyr = QgsVectorLayer(str(FILES[table]), name, "ogr")
    if not lyr.isValid():
        sys.exit(f"Could not load {FILES[table]}")
    return lyr


def labels(lyr, expr, size=7.5):
    s = QgsPalLayerSettings()
    s.fieldName = expr
    s.isExpression = True
    fmt = QgsTextFormat()
    fmt.setFont(QFont("Arial"))
    fmt.setSize(size)
    fmt.setColor(QColor("#1b1b1b"))
    buf = QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(0.8)
    buf.setColor(QColor("white"))
    fmt.setBuffer(buf)
    s.setFormat(fmt)
    lyr.setLabeling(QgsVectorLayerSimpleLabeling(s))
    lyr.setLabelsEnabled(True)


def graduated(lyr, field, ramp_name, title_fmt="%1 - %2", classes=5):
    r = QgsGraduatedSymbolRenderer(field)
    r.setClassificationMethod(QgsClassificationJenks())
    base = QgsFillSymbol.createSimple({"outline_color": "#ffffff", "outline_width": "0.3"})
    r.setSourceSymbol(base)
    r.setSourceColorRamp(QgsStyle.defaultStyle().colorRamp(ramp_name))
    r.updateClasses(lyr, classes)
    r.updateColorRamp(QgsStyle.defaultStyle().colorRamp(ramp_name))
    lyr.setRenderer(r)


# Base: every Kebbi LGA in light grey with names (shows LGAs not surveyed)
base = layer("LGA not surveyed", "lga_indicators")
base.setRenderer(base.renderer().__class__(QgsFillSymbol.createSimple(
    {"color": "#e4e4e4", "outline_color": "#ffffff", "outline_width": "0.3"})))
labels(base, '"lga"')

income = layer("Average income change (%)", "lga_indicators")
income.setSubsetString('"surveyed" = \'Yes\'')
graduated(income, "pct_change_avg_income", "Greens")

complaints = layer("Complaints resolved (%)", "lga_indicators")
complaints.setSubsetString('"surveyed" = \'Yes\' AND "complaints_submitted" > 0')
graduated(complaints, "pct_complaints_resolved", "RdYlGn", classes=4)

outline = layer("Kebbi State boundary", "state_outline")
outline.setRenderer(outline.renderer().__class__(QgsFillSymbol.createSimple(
    {"color": "0,0,0,0", "outline_color": "#1f3a5f", "outline_width": "0.8"})))

osm = QgsRasterLayer("type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0",
                     "OpenStreetMap (needs internet)", "wms")

for lyr in (osm, base, income, complaints, outline):
    if lyr.isValid():
        project.addMapLayer(lyr, False)
root = project.layerTreeRoot()
for lyr in (outline, complaints, income, base, osm):
    if lyr.isValid():
        root.addLayer(lyr)
root.findLayer(complaints.id()).setItemVisibilityChecked(False)
if osm.isValid():
    root.findLayer(osm.id()).setItemVisibilityChecked(False)
# QGIS draws labels after all layers, so the base layer's LGA names stay
# readable even though the choropleth sits above its grey fill.


def make_layout(name, title, subtitle, layers):
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName(name)
    page = layout.pageCollection().page(0)
    page.setPageSize("A4", page.Landscape)

    m = QgsLayoutItemMap(layout)
    m.attemptMove(QgsLayoutPoint(8, 26, QgsUnitTypes.LayoutMillimeters))
    m.attemptResize(QgsLayoutSize(190, 176, QgsUnitTypes.LayoutMillimeters))
    m.setLayers(layers)
    ext = base.extent()
    from qgis.core import QgsCoordinateTransform
    tr = QgsCoordinateTransform(base.crs(), project.crs(), project)
    ext = tr.transformBoundingBox(ext)
    ext.scale(1.06)
    m.setCrs(project.crs())
    m.zoomToExtent(ext)
    m.setFrameEnabled(True)
    layout.addLayoutItem(m)

    t = QgsLayoutItemLabel(layout)
    t.setText(title)
    tf = QgsTextFormat()
    tf.setFont(QFont("Arial"))
    tf.setSize(18)
    tf.setColor(QColor("#1f3a5f"))
    t.setTextFormat(tf)
    t.attemptMove(QgsLayoutPoint(8, 6, QgsUnitTypes.LayoutMillimeters))
    t.attemptResize(QgsLayoutSize(280, 10, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(t)

    st = QgsLayoutItemLabel(layout)
    st.setText(subtitle)
    sf = QgsTextFormat()
    sf.setFont(QFont("Arial"))
    sf.setSize(9.5)
    sf.setColor(QColor("#555555"))
    st.setTextFormat(sf)
    st.attemptMove(QgsLayoutPoint(8, 16, QgsUnitTypes.LayoutMillimeters))
    st.attemptResize(QgsLayoutSize(280, 8, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(st)

    lg = QgsLayoutItemLegend(layout)
    lg.setLinkedMap(m)
    lg.setAutoUpdateModel(False)
    model = lg.model().rootGroup()
    model.removeAllChildren()
    for lyr in layers:
        if lyr is not osm:
            model.addLayer(lyr)
    lg.setTitle("Legend")
    lg.rstyle(QgsLegendStyle.Title).textFormat().setFont(QFont("Arial", 11))
    lg.attemptMove(QgsLayoutPoint(205, 30, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(lg)

    sb = QgsLayoutItemScaleBar(layout)
    sb.setStyle("Single Box")
    sb.setLinkedMap(m)
    sb.setUnits(QgsUnitTypes.DistanceKilometers)
    sb.setNumberOfSegments(4)
    sb.setNumberOfSegmentsLeft(0)
    sb.setUnitsPerSegment(25)
    sb.setUnitLabel("km")
    sb.attemptMove(QgsLayoutPoint(205, 160, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(sb)

    note = QgsLayoutItemLabel(layout)
    note.setText("Data: programme household survey (n = 150), cleaned in Python and aggregated in SQL.\n"
                 "Boundaries: Nigeria LGA polygons (2003), naijR open-source package.\n"
                 "Grey LGAs were not in the survey sample. Projection: WGS 84 / UTM zone 31N.\n"
                 "Map: Simon Mbaya James")
    nf = QgsTextFormat()
    nf.setFont(QFont("Arial"))
    nf.setSize(7.5)
    nf.setColor(QColor("#555555"))
    note.setTextFormat(nf)
    note.attemptMove(QgsLayoutPoint(205, 176, QgsUnitTypes.LayoutMillimeters))
    note.attemptResize(QgsLayoutSize(85, 26, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(note)

    project.layoutManager().addLayout(layout)
    exp = QgsLayoutExporter(layout)
    s = QgsLayoutExporter.ImageExportSettings()
    s.dpi = 150
    exp.exportToImage(str(OUT / f"{name}.png"), s)
    exp.exportToPdf(str(OUT / f"{name}.pdf"), QgsLayoutExporter.PdfExportSettings())


make_layout("map_income_change", "Change in average household income by LGA",
            "Percentage change in mean monthly income, before vs after the programme, Kebbi State",
            [outline, income, base])
make_layout("map_complaint_resolution", "Complaint resolution rate by LGA",
            "Share of submitted complaints recorded as resolved (LGAs with at least one complaint)",
            [outline, complaints, base])

project.writeEntry("Paths", "/Absolute", False)
project.write(str(QGZ))
print("wrote", QGZ)
qgs.exitQgis()
