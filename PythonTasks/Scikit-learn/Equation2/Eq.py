
# =====================================================
# PROJECT TITLE: LINEAR REGRESSION USING SCIKIT-LEARN
# EQUATION: 7a + 3b + 4c + 9d
# =====================================================

# Import the libraries
from random import randint
from sklearn.linear_model import LinearRegression

# Create a range limit and training data count
TRAIN_SET_LIMIT = 1000
TRAIN_SET_COUNT = 100

# Create empty lists for input and output
TRAIN_INPUT = list()
TRAIN_OUTPUT = list()

# Generate randomly created training data
for i in range(TRAIN_SET_COUNT):

    # Generate random numbers
    a = randint(0, TRAIN_SET_LIMIT)
    b = randint(0, TRAIN_SET_LIMIT)
    c = randint(0, TRAIN_SET_LIMIT)
    d = randint(0, TRAIN_SET_LIMIT)

    # Calculate output using the equation
    op = (7*a) + (3*b) + (4*c) + (9*d)

    # Store input and output values
    TRAIN_INPUT.append([a, b, c, d])
    TRAIN_OUTPUT.append(op)

# Create a Linear Regression model
predictor = LinearRegression(n_jobs=-1)

# Train the Linear Regression model
predictor.fit(X=TRAIN_INPUT, y=TRAIN_OUTPUT)

# Create testing dataset
X_TEST = [[10, 20, 30, 40]]

# Predict the output
outcome = predictor.predict(X=X_TEST)

# Get the coefficients
coefficients = predictor.coef_

# Display the results
print("Outcome:", outcome)
print("Coefficients:", coefficients)
