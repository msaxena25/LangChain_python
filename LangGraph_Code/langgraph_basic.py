"""
Project: AI-Based Topic Report & Evaluation System

1. Generate a detailed report based on the topic.
Example:
How does pollution affect our lives?

2. System will evaluate the generated answer a score from 0 to 5 based Answer corretness, completeness and relevance.

3. Generate a short summary of the question and answer.

"""

"""
First Tool -  generate detail answer
Second Tool -  Score answer
Third Tool - Generate summary
"""

from langchain_core.prompts import PromptTemplate
from langgraph.graph import StateGraph, START, END, state
from typing import TypedDict
from langchain_ollama import ChatOllama
from langchain_core.output_parsers import StrOutputParser

# Create State 

class Report(TypedDict):
    topic: str
    answer: str
    score: float
    summary: str
    retry_count: int
    
# ollama_model =  ChatOllama(model="llama3.1:8b", temperature=0.1)

from Langchain_Code.shared.load_gemini_model import model

promptTemplate1 = PromptTemplate(
    template='Generate a detailed report on {topic}',
    input_variables=['topic']
)

promptTemplate2 = PromptTemplate(
    template="Generate a 5 pointer summary from following generated Answer {answer}",
    input_variables=['answer']
)

promptTemplate3 = PromptTemplate(
    template="""Based on provided answer of topic, generate a score from 0 to 5 based on Answer corretness, completeness and relevent. 
    Topic: {topic}
    Answer: {answer}
    """,
    input_variables=['topic', 'answer']
)

promptTemplate4 = PromptTemplate(
    template="""You have given a Topic, already generated Answer and Feedback score. Your Job is to understand question, already generated answer carefully and Score. Then Improve answer and return that.
    Topic: {topic}
    Answer: {answer}
    Score: {score}
    """,
    input_variables=['topic', 'answer', 'score']
)

builder = StateGraph(Report) # Create Graph

'''
# This is a simple way to create Node. But best way is using LCEL way.

def generate_answer(state: Report):
    prompt = promptTemplate1.format(topic=state['topic'])
    response = ollama_model.invoke(prompt)
    return { 'answer': response.content}
'''

# Use LCEL chaining is better way - You can combine the prompt, LLM and parser into one chain.

answer_chain = promptTemplate1 | model | StrOutputParser()

def generate_answer(state: Report):
    response = answer_chain.invoke({'topic': state['topic']})
    return { 'answer': response} # Node should return a dictionary.

summary_chain = promptTemplate2 | model | StrOutputParser()

def generate_summary(state: Report):
    response = summary_chain.invoke({'answer': state['answer']})
    return { 'summary': response}

'''
Pydantic is a very good choice for your generate_score node.

This ensures that the LLM output follows a defined schema and that the score is validated as a numerical value between 0 and 5.
'''

'''
# Very Simply way

def generate_score(state: Report):
    prompt = promptTemplate3.format(topic=state['topic'], text=state['answer'])
    response = ollama_model.invoke(prompt)
    return {'score': float(response.content)} # Convert response to float because state requires float value.
'''

# Structured Way with Pydantic

from pydantic import BaseModel, Field

class ScoreSchema(BaseModel):
    score: int =  Field(description='Score between 0 to 5', ge=0, le=5)

# Created structured Model for Score Node
structured_model =  model.with_structured_output(ScoreSchema)

def generate_score(state: Report):
    prompt = promptTemplate3.format(topic=state['topic'], answer=state['answer'])
    response = structured_model.invoke(prompt)
    return {'score': response.score} # Now Model will return score instead content property.


builder.add_node('generate_answer', generate_answer)

builder.add_node('generate_summary', generate_summary)

builder.add_node('generate_score', generate_score)

builder.add_edge(START, 'generate_answer') # START node connect with generate_answer
builder.add_edge('generate_answer', 'generate_score')  # generate_answer will pass execution to generate_score
builder.add_edge('generate_answer', 'generate_summary') # generate_answer will pass execution to generate_summary
builder.add_edge('generate_score', END) # generate_score dont need to call any Node, so connect with END
builder.add_edge('generate_summary', END) # generate_summary is last so connect with END

'''
NOTES - 

END means the graph execution is complete.
A node without outgoing edges is also a terminal node.
'''

graph =  builder.compile()

# print('Lets see graph schema.........')

# Python displays the object's representation:
#print(graph) # <langgraph.graph.state.CompiledStateGraph object at 0x00000204FC135160>

# Gets the graph representation
# print(graph.get_graph())

# This returns a Mermaid diagram representing your graph.
# print(graph.get_graph().draw_mermaid())

'''
 __start__([<p>__start__</p>]):::first
        generate_answer(generate_answer)
        generate_summary(generate_summary)
        generate_score(generate_score)
        __end__([<p>__end__</p>]):::last
        __start__ --> generate_answer;
        generate_answer --> generate_score;
        generate_answer --> generate_summary;
        generate_score --> __end__;
        generate_summary --> __end__;
'''

'''
result = graph.invoke({
    'topic': 'How does pollution affect our lives?',
    'answer': '',
    'score': 0,
    'summary': ''
})

print('Answer..')
print(result)
'''

#---------------------------------------------------------------------------

# Continuous CLI-based chatbot

'''
while True:
    topic = input('Enter your Question: ' )
    if topic.lower() == 'exit':
        break
    print('Generating Answer..')
    result = graph.invoke({
    'topic': topic,
    'answer': '',
    'score': 0,
    'summary': ''
    })
    print('Question: ', result['topic'])
    print('Answer:' , result['answer'])
    print('Summary:' , result['summary'])
    print('Score:' , result['score'])
'''
    
#----------------------------------------------------------------------

# Implement Condition Edge, Routing, Cycle


# If Score is less then 4 then return improve else return summary
# We will call this routing for 2 attempts using retry_count to Control Cycle.

# Evaluation
def node_routing(state: Report):
    print('Attempt count:', state['retry_count'])
    print('Score', state['score'])
    if state['retry_count'] < 2 and state['score'] < 4:
        return 'improve'
    else:
        return 'summary'

# Improvement Operation
def improve_answer(state: Report):
    prompt = promptTemplate4.format(topic=state['topic'], answer=state['answer'], score=state['score'])
    response = model.invoke(prompt)
    return {'answer': response.content, 'retry_count': state['retry_count'] + 1 }

builder1 = StateGraph(Report)
builder1.add_node('generate_answer', generate_answer)
builder1.add_node('generate_summary', generate_summary)
builder1.add_node('generate_score', generate_score)
builder1.add_node('improve_answer', improve_answer)

builder1.add_edge(START, 'generate_answer') # START node connect with generate_answer
builder1.add_edge('generate_answer', 'generate_score')  # generate_answer will pass execution to generate_score

# Conditional Routing andd Creating Branching

builder1.add_conditional_edges('generate_score', node_routing, 
                              {
                                'improve': 'improve_answer',
                                'summary': 'generate_summary'
                                } 
                              )
builder1.add_edge('improve_answer', 'generate_score') # This create cycle
builder1.add_edge('generate_summary', END)

graph =  builder1.compile() # Compile after doing all connections

topic = input('Enter your Question: ' )
print('Generating Answer..')
result = graph.invoke({
'topic': topic,
'answer': '',
'score': 0,
'summary': '',
'retry_count': 0
})
print('Question: ', result['topic'])
print('Answer:' , result['answer'])
print('Summary: ' , result['summary'])
print('Score: ' , result['score'])
print('Total attempt: ', result['retry_count'])

'''
Question:  Can you check and tell me, How many annual leaves allowed to me? I assumed it is 10 leaves per year.

Generating Answer..
Attempt count: 0
Score 1
Attempt count: 1
Score 1
Attempt count: 2
Score 1
Then result..
'''
