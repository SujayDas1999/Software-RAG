# from typing import Any

# from guardrails import Guard, OnFailAction
# from pydantic import BaseModel
# from guardrails.hub import (
#     PromptInjectionDetector,
#     GroundedAIHallucination,
#     LlamaGuard7B,
#     ResponseEvaluator,
#     NSFWText
# )

# # PromptInjectionDetector(), GroundedAIHallucination(), LlamaGuard7B(), ResponseEvaluator()

# _guardrail = None

# class guardrails():
#     def __init__(self):
#         self.input_guardrail = Guard(
#             base_url='http://localhost:11434/v1',
#             api_key="ollama",
#         ).use(
#             NSFWText(on_fail=OnFailAction.EXCEPTION, threashold=0.5, validation_method="sentence"),
#             PromptInjectionDetector(threshold=0.5, on_fail=OnFailAction.EXCEPTION),
            
#         )

#         self.output_guardrail = Guard(
#             base_url='http://localhost:11434/v1',
#             api_key="ollama",
#         ).use(
#             LlamaGuard7B(
#                 on_fail=OnFailAction.EXCEPTION,
#                 policies=["O1"]
#             ),
#         )

#     def validate_user_input(self, user_prompt: str):
#         return self.input_guardrail.validate(
#             llm_output=user_prompt
#         )
    
#     def parse_llm_output(self, llm_output:str):
#         return self.output_guardrail.validate(
#             llm_output=llm_output
#         )
    


# def get_guardrail():
#     global _guardrail
    
#     if _guardrail is None:
#         _guardrail = guardrails()
       
#     return _guardrail