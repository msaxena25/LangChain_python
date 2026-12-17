**AI-Powered Insurance Recommendation & Quotation Assistant**

**Role:** GenAI Engineer | **Technology:** Python, LangChain, LangGraph, RAG, LLMs, Vector Database, Custom Tools, REST APIs, React/Angular.

- Designed an agentic insurance recommendation workflow using LangGraph to understand customer requirements, orchestrate multiple tools, and generate personalized insurance recommendations.
- Implemented RAG-based retrieval to extract relevant policy information, coverage details, benefits, and exclusions from insurance documents.
- Integrated custom LLM tools with existing insurance backend APIs for eligibility validation, premium calculation, and quotation/reference code generation.
- Leveraged existing backend services and database capabilities to maintain consistency with established insurance business rules and calculations.

---------


The key idea is: **GenAI handles understanding, reasoning, retrieval, and orchestration, while existing backend APIs handle actual business operations and calculations.**

### **1. How the GenAI application will work**

**React / Angular Frontend**

Questionnaire and conversational interface  

**Python + LangGraph Agentic Workflow**

Understands user requirements and decides which tools to invoke

**RAG Pipeline**

Policy documents, benefits, exclusions, coverage details

**Custom API Tools**

Premium calculation, eligibility, quote generation

**Existing Insurance Backend**

Business APIs + Database + Pricing Engine

**Personalized Insurance Recommendation**

Recommended plans, calculated premiums, generated quote/reference code and explanations

--------------------

### **2. Example of how an Agent would work**

Suppose a user asks:

"I am 35 years old and looking for health insurance for my family. My budget is ₹15,000 annually."

The LangGraph workflow could:

1. **Understand requirements:** Extract age, family members, coverage expectations and budget.
2. **RAG retrieval:** Retrieve relevant insurance plans, benefits and exclusions.
3. **Eligibility tool:** Call your existing backend API to validate eligibility.
4. **Premium calculation tool:** Invoke the existing premium calculation API.
5. **Quote generation tool:** Call the existing API to generate the quotation/reference code.
6. **Recommendation:** Present suitable plans with premium amounts and explanations.

Notice that the LLM doesn't calculate the premium itself. It calls your existing API and uses the actual response.

### **4. One important architectural advantage**

You can explain this very confidently in interviews:

"We didn't need to rebuild the existing insurance platform or duplicate its business logic. We introduced a GenAI orchestration layer on top of existing backend capabilities. The LLM understands user intent and decides which tools to invoke, while the existing APIs remain responsible for transactional operations, premium calculations, and quotation generation. RAG provides contextual knowledge from insurance policy documents."

### If the interviewer asks whether customers are using it

You can simply say:

"Not right now, it is not currently customer-facing or production-live. The existing insurance platform has functional backend capabilities, but the GenAI-powered recommendation workflow is still in the development and validation phase."

## You are already working on AI prject then "Why do you want to switch?"

I'm now looking for opportunities where I can work more extensively on AI-driven applications, deepen my expertise in Generative AI, and grow my career in this rapidly evolving domain.

---------------

## We have implemented two ways to interact with users on Insurance Recommendation Assistant:

1. `Structured questionnaire`: The user answers 6–8 predefined questions to capture basic requirements such as age, family details, coverage needs, budget, any existing insurance etc.

2. `Conversational interaction`: Users can ask additional questions about insurance products, coverage, benefits, exclusions, and eligibility in natural language.

---------------------

## For your AI-Powered Insurance Recommendation Assistant, these are the five custom tools you can describe:

| Tool name                  | One-line explanation                                                                        |
| -------------------------- | ------------------------------------------------------------------------------------------- |
| `get_user_profile`         | Retrieves user details such as age, family composition, budget, and insurance requirements. |
| `check_eligibility`        | Calls the existing backend API to validate eligibility for selected insurance products.     |
| `calculate_premium`        | Invokes the existing premium calculation API to get accurate premium amounts.               |
| `compare_insurance_plans`  | Compares available insurance products based on coverage, benefits, exclusions, and pricing. |
| `generate_insurance_quote` | Calls the existing backend API to generate an insurance quotation and reference code.       |

-------------

## Which models did you use?

We `used OpenAI models` for LLM-based response generation through API integration. The client provided the required API credentials, which we `configured securely through environment variables`. Our Python backend communicated with the OpenAI API for LLM inference.

`During the initial development phase`, we experimented with `locally hosted models using Ollama`. For embeddings, we used Nomic Embed, and for LLM-based response generation, we explored Llama 3.1 (8B) and Qwen models. Later, we also explored OpenAI GPT models through API integration for LLM-based interactions."

| Task                       | Model                  |
| -------------------------- | ---------------------- |
| LLM generation             | `GPT-4o`                 |
| Lightweight LLM generation | GPT-4o mini            |
| Embeddings                 | `text-embedding-3-small` |
| Advanced embeddings        | text-embedding-3-large |
| Local embeddings           | Nomic Embed            |
| Local Query                | Llama3.18b and Qwen


------------------

## How does the actual deployment process work?

```
Developer - Writes code and commits changes
Git Repository - Azure Repos / GitHub
CI Pipeline - Build → Dependency installation → Automated tests → Validation
CD Pipeline - Deploy application to Azure environment
Azure UAT Environment - React + Python + LangGraph + ChromaD
Developer / QA / Client Validation - Smoke tests, integration tests and UAT
```

**Step 1: Code repository**

You push your code into Azure Repos or GitHub.

**Step 2: CI – Continuous Integration**

When code is pushed, the pipeline gets triggered. It can automatically install Python dependencies, Buidl react application, Run test cases, Perform code quality checks.

**Step 3: CD – Continuous Deployment / Delivery**

After successful validation: The deployment artifact is prepared. The pipeline deploys the backend to `Azure App Service`. The React build is deployed to `Azure Static Web Apps`.

**Step 4: Post-deployment validation**

After deployment we validates applications, APIS, integrations and test app.

-------------