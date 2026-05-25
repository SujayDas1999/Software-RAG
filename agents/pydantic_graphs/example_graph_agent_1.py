from dataclasses import dataclass
from pydantic_graph import GraphRunContext, BaseNode, Graph, End


@dataclass
class NodeA(BaseNode[int]):
    track_number: int

    async def run(self, ctx:GraphRunContext) -> BaseNode:
        print("Calling node A")
        return NodeB(self.track_number)

@dataclass
class NodeB(BaseNode[int]):
    track_number: int

    async def run(self, ctx:GraphRunContext) -> BaseNode | End:
        print('Calling Node B')
        if self.track_number == 1:
            return End(f'Stop Node B with value ----> {self.track_number}')
        else:
            return NodeC(self.track_number)

@dataclass
class NodeC(BaseNode[int]):
    track_number: int

    async def run(self, ctx:GraphRunContext) -> End:
        print(f"Calling Node C")
        return End(f'Stop Node C with value ---> {self.track_number}')
    

graph = Graph(nodes=[NodeA, NodeB, NodeC])
graph_run_result = graph.run_sync(start_node=NodeA(track_number=4))

# print('#' + 40)
# print(history)
# for history_part in history:
#     print(history_part)
#     print()

# print('#' + 40)
# print(result)

print(graph_run_result.output)