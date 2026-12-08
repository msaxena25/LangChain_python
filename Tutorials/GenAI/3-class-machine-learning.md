
# Machine Learning – Topics to cover

| #  | Topic                                                  | Priority  |
| -- | ------------------------------------------------------ | --------- |
| 1  | Supervised vs Unsupervised Learning                    | High      |
| 2  | Classification vs Regression                           | High      |
| 3  | Linear & Logistic Regression                           | High      |
| 4  | Decision Tree, Random Forest, XGBoost                  | High      |
| 5  | KNN, K-Means and SVM                                   | High      |
| 6  | Overfitting, Underfitting, Bias-Variance               | Very high |
| 7  | Train, Validation and Test Split                       | Very high |
| 8  | Evaluation Metrics: Precision, Recall, F1, ROC-AUC     | Very high |
| 9  | Feature Engineering, Normalization and Standardization | High      |
| 10 | PCA and Dimensionality Reduction                       | Medium    |


## Supervised vs Unsupervised Learning

**Supervised Learning**

The model learns from labeled data (input + correct output).

Examples:

- Predict house prices.
- Detect spam emails.
- Predict whether a customer will leave.

**Unsupervised Learning**

The model learns patterns from unlabeled data.

Examples:

- Customer segmentation.
- Grouping similar documents.
- Identifying unusual data patterns.

---------

## Classification vs Regression

Both are Supervised Learning techniques, meaning the model learns from labelled training data.

Classification predicts a `category or class`.

Examples:
- Email → Spam or Not Spam
- Customer → Will Churn or Will Not Churn
- Image → Cat, Dog, or Bird
- Transaction → Fraudulent or Genuine

Regression predicts a `continuous numerical value`.

Examples:
- House price → ₹75 lakh
- Temperature → 32.5°C
- Salary → ₹18 lakh

**Classification predicts which category? Regression predicts how much or how many?**

---------------

## Linear Regression vs Logistic Regression

Both are important `supervised learning algorithms`, but they solve different problems.

**Linear Regression**

Purpose: `Predict a continuous numerical value`.  
Example: Predicting house prices based on area.

```
Area    price
100     40 L
150     60 L
200     80 L
```
The model learns the relationship between area and price.

```py
# package to implement this - 
from sklearn.linear_model import LinearRegression
```

**Logistic Regression**

`Predict the probability of a class, usually for classification`.

Example: Predict whether a customer will default on a loan.

The model might output:

- 0.90 → 90% probability of default
- 0.15 → 15% probability of default

```py
from sklearn.linear_model import LogisticRegression
```

### Remember these two categories

- `Classification`: Predicts a class (Yes/No, Fraud/Genuine, Spam/Not Spam).
- `Regression`: Predicts a numerical value (house price, salary, sales).

---------------------

## Decision Tree, Random Forest and XGBoost

These are three important ML algorithms frequently asked in AI/ML interviews.

First, one important clarification: Decision Tree, Random Forest and XGBoost are generally not used to train LLMs such as Llama, GPT or Gemini.

**Imagine you're developing an AI-powered banking application.**

Your application has two different requirements:
- Predict whether a customer is likely to default on a loan.
- Allow customers to ask questions about loan policies through a chatbot.

**Requirement A: Loan default prediction**

```
What is Monthly Income? = 80,000
What is your Credit Score? = 720
How many Existing Loan? = 2
What about Repayment History? = Good

So by using Decision Tree / Random Forest / XGBoost

Predicted probability of default = 12 %
```

**Requirement B: Loan policy chatbot**

This part is GENERATIVE AI / RAG + LLM. LLM generates a natural-language response using retrieved policy documents.

## Decision Tree

A Decision Tree makes predictions by asking a sequence of questions. Example we have seen above. Based on the answers, it reaches a prediction.

## Random Forest

This is also called `Bagging (Bootstrap Aggregating)`.

Random Forest is an ensemble algorithm that combines `multiple Decision Trees`. Instead of depending on one tree, it builds many trees and combines their predictions.

```
Ex: 10 trees created. 7 trees predict Yes and 3 predicts No. The final prediction is Yes (majority voting).
```

Key points:
- Reduces overfitting compared with a single deep tree in many cases.
- Uses multiple trees.
- Combines predictions using majority voting (classification) or averaging (regression)

## XGBoost

XGBoost stands for `Extreme Gradient Boosting`.

It is also an ensemble algorithm, but it works differently from Random Forest.

It builds trees sequentially. Each new tree created based on correcting errors made by the previous tree.

Example:
- Tree 1 makes predictions.
- Tree 2 focuses on correcting Tree 1's errors.
- Tree 3 further improves the combined predictions.
- Final output combines all tree contributions.

Key points:
- Often performs very well on structured/tabular data.
- Uses gradient boosting.
- Requires more tuning than a basic Decision Tree.

## How to use in code ?

You generally `use an existing ML library` instead of implementing the algorithm yourself.

```py
from sklearn.ensemble import RandomForestClassifier

# Training data
X_train = [
    [80000, 720, 2],
    [30000, 550, 4],
    [90000, 780, 1],
    [25000, 500, 5]
]

# 0 = No default, 1 = Default
y_train = [0, 1, 0, 1]

# Create model
model = RandomForestClassifier(n_estimators=100) # Build 100 trees

# Train model
model.fit(X_train, y_train)

# Predict the class - Predict for a new customer
prediction = model.predict([[75000, 710, 2]])

# Get class probabilities
prediction_prob = model.predict_proba([[75000, 710, 2]])

print(prediction)
```

**Note - Decision Tree, Random Forest and XGBoost support both classification and regression.**

--------

## K-Nearest Neighbors (KNN)

KNN predicts the output for a new data point by looking at its nearest existing data points.

Important points:
- K represents the number of nearest neighbors.
- Commonly uses `Euclidean distance`.
- It is a lazy learning algorithm: it doesn't build a traditional model during training.
- Feature scaling is important because distance calculations depend on feature values.

**Suppose we have these customer features:**

- Annual income
- Credit score

```
Customer	Income (₹ lakh)	Credit score	Risk
A	            3	        500	        High
B	            4	        520	        High
C	            8	        750	        Low
D	            9	        780	        Low
E	            5	        600	        High
```

Now a new customer arrives:
- Income = ₹4.5 lakh
- Credit score = 540

KNN calculates the distance between this new customer and existing customers. The distance in KNN is not necessarily geographical distance. It is usually a mathematical distance calculated using the customer's features like score, income, premium_paid_history etc.

Suppose we choose `K = 3`.

The algorithm finds the three nearest customers: A, B & E

Majority voting:
- High Risk = 3
- Low Risk = 0

So for this new customer - prediction will be High Risk.

Note - KNN can make incorrect predictions. if we have Poor-quality historical data, Wrong value of K etc.

## Support Vector Machine (SVM)

Purpose: Classification and Regression.

SVM tries to find the best decision boundary (hyperplane) that separates different classes.

-----------

## Overfitting

Overfitting means the model learns the training data too closely, including noise and unnecessary patterns.

The model has memorized the training examples instead of learning patterns that generalize well.

## Underfitting

Underfitting means the model is too simple to learn the actual patterns in the data. Underfitting happens because of Important features are missing, Insufficient training.

## Bias and Variance

`Bias` means the model makes overly simple assumptions and fails to learn important patterns.

Suppose  loan default depend on income, credit score, existing loan etc. but Model considered only one feature like Income and based on it might predicts.

If income is above ₹10 lakh → Low Risk. Otherwise → High Risk.

This is too simple. It ignores other important factors. Even after training, the model makes many mistakes.

That's called **High Bias**.

`Variance` means the model is too sensitive to the training data. 

Imagine instead that you build a very complex Decision Tree. It learns every small detail of the training customers, even unusual cases.

The model creates very specific rules based on individual training examples. It gets 99% accuracy on training data but performs poorly on new customers.

That's called **High Variance**.

### Remember this simple analogy

- `High Bias`: Student studies only one chapter. They don't learn enough to answer most questions.
- `High Variance`: Student memorizes the exact practice questions but struggles when the exam questions change slightly.
- `Good model`: Student understands the concepts and can solve new questions.

------------