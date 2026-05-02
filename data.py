from time import perf_counter
from datetime import time
from CityRouteOptimizer import CityRouteOptimizer


def get_time(function):
    start_time = perf_counter()
    function()
    end_time = perf_counter()
    return end_time - start_time


def get_runtime(csv_files: list[str]) -> None:
    result = []

    for path in csv_files:
        opt = CityRouteOptimizer(path)
        result.append(
            {
                "file": path,
                "all_nodes": get_time(lambda: opt.all_nodes_route()),
                "shortest_length": get_time(lambda: opt.get_shortest_route(28, 49)),
                "shortest_time": get_time(
                    lambda: opt.get_shortest_time_route(28, 49, time(8, 0))
                ),
            }
        )

    for r in result:
        print(
            f"File: {r['file']}, "
            f"All Nodes: {r['all_nodes']:.4f}s, "
            f"Shortest Length: {r['shortest_length']:.4f}s, "
            f"Shortest Time: {r['shortest_time']:.4f}s"
        )


get_runtime(["./data/city_small.csv", "./data/city_mid.csv", "./data/city_big.csv"])
