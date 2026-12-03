
# =====================================================
# PROJECT TITLE: LINEAR REGRESSION USING SCIKIT-LEARN
# EQUATION: 10a + 2b + 3c
# =====================================================

# Import the libraries
from random import randint
from sklearn.linear_model import LinearRegression

# Set the training data limit and count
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

    # Calculate output using the equation
    op = (10*a) + (2*b) + (3*c)

    # Store input and output values
    TRAIN_INPUT.append([a, b, c])
    TRAIN_OUTPUT.append(op)

# Create a Linear Regression model
predictor = LinearRegression(n_jobs=-1)

# Train the model
predictor.fit(X=TRAIN_INPUT, y=TRAIN_OUTPUT)

# Create testing dataset
X_TEST = [[10, 20, 30]]

# Predict the output
outcome = predictor.predict(X=X_TEST)

# Get the coefficients
coefficients = predictor.coef_

# Display the results
print("Outcome:", outcome)
print("Coefficients:", coefficients)

