from __future__ import annotations
import asyncio
from dataclasses import dataclass
from pydantic_graph import GraphRunContext, Graph, BaseNode, End
from rich.prompt import Prompt

@dataclass
class MachineState:
    user_balance: float = 0.0
    product: str | None = None


@dataclass
class InsertCoin(BaseNode[MachineState]):
    async def run(self, ctx: GraphRunContext[MachineState]) -> CoinsInserted:
        return CoinsInserted(float(Prompt.ask("Insert coins")))
    

@dataclass
class CoinsInserted(BaseNode[MachineState]):
    amount: float

    async def run(self, ctx: GraphRunContext[MachineState]) -> SelectProduct | Purchase:
        ctx.state.user_balance += self.amount
        if ctx.state.product is not None:
            return Purchase(ctx.state.product)
        else:
            return SelectProduct()
        
@dataclass
class SelectProduct(BaseNode[MachineState]):
  async def run(self, ctx: GraphRunContext[MachineState]) -> Purchase:
      return Purchase(Prompt.ask('Select product'))
  
PRODUCT_PRICES = {  
  'water': 1.25,
  'soda': 1.50,
  'crisps': 1.75,
  'chocolate': 2.00,
}

@dataclass
class Purchase(BaseNode[MachineState, None, None]):
    product: str

    async def run(self, ctx: GraphRunContext[MachineState]) -> End | SelectProduct | InsertCoin:
        if price := PRODUCT_PRICES.get(self.product):
            if ctx.state.user_balance >= price:
                ctx.state.user_balance -= price
                return End("Success")
            else:
                diff = price - ctx.state.user_balance
                print(f"You are short of {diff}. Insert more coin")
                return InsertCoin()
        else:
            print(f"No such product {ctx.state.product}, reselect")
            return SelectProduct() 


vending_machine_graph = Graph(
    nodes=[InsertCoin, CoinsInserted, SelectProduct, Purchase]
)

async def main():
    state = MachineState()
    await vending_machine_graph.run(InsertCoin(), state=state)
    print(f"Purchase successful of product {state.product} change={state.user_balance}")


if __name__ == "__main__":
    asyncio.run(main())

