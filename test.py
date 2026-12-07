python - <<'PY'
from app.workflows.research_graph import research_graph

print("GRAPH TYPE:")
print(type(research_graph))

print("\nBUILDER DIRECT EDGES:")
builder = getattr(research_graph, "builder", None)
print(getattr(builder, "edges", "Builder edges unavailable"))

print("\nCOMPILED GRAPH EDGES:")
graph = research_graph.get_graph()
for edge in graph.edges:
    print(f"{edge.source} -> {edge.target}")

print("\nMERMAID GRAPH:")
print(graph.draw_mermaid())

print("\nEXPANDED GRAPH:")
try:
    expanded = research_graph.get_graph(xray=True)
    print(expanded.draw_mermaid())
except Exception as exc:
    print("Expanded graph inspection failed:", repr(exc))
PY