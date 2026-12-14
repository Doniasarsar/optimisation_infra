"""Construction du graphe LangGraph : 5 nœuds exécutés séquentiellement."""

from langgraph.graph import END, StateGraph

from nodes.analyze import analyze
from nodes.detect import detect
from nodes.export import export
from nodes.ingest import ingest
from nodes.recommend import recommend
from nodes.predict import predict
from state import AppState


def build_graph():
    graph = StateGraph(AppState)

    graph.add_node("ingest", ingest)
    graph.add_node("analyze", analyze)
    graph.add_node("detect", detect)
    graph.add_node("recommend", recommend)
    graph.add_node("export", export)
    graph.add_node("predict", predict)

    graph.set_entry_point("ingest")
    graph.add_edge("ingest", "analyze")
    graph.add_edge("analyze", "predict")
    graph.add_edge("predict", "detect")
    graph.add_edge("detect", "recommend")
    graph.add_edge("recommend", "export")
    graph.add_edge("export", END)

    return graph.compile()
