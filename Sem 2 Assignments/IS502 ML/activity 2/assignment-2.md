Activity 2
Neural Networks for Regression and Multi-Class Classification
MSc – IS502 Problem Solving Programming Using Machine Learning
Stelios P. Neophytides
Objective
The purpose of this activity is to apply supervised learning techniques using neural net-
works on real datasets.
You will:
• apply MLP regression using scikit-learn
• evaluate the regression model using 3-fold cross-validation
• perform hyperparameter tuning using grid search
• build a convolutional neural network in PyTorch for multi-class classification
• evaluate the classification model using appropriate metrics
• compare multiple hyperparameter configurations for the CNN
• (Bonus) apply the save best weights technique during CNN training
Datasets
Part A – Regression
Use the fetch_california_housing() dataset from scikit-learn.
• The dataset is for a regression task.
• Apply feature scaling in this part.
Part B – Multi-Class Classification
Use the load_digits() dataset from scikit-learn.
• The dataset contains grayscale images of handwritten digits.
• There are 10 classes.
• Reshape the images appropriately for input to a convolutional neural network.
PartA–MLPRegressionwith3-FoldCross-Validation
and Grid Search (50%)
1. Load the California Housing dataset.
2. Display:
1
• dataset shape
• feature names
• summary statistics
3. Split the data into training and test sets.
4. Apply feature scaling correctly:
• fit the scaler on the training data only
• transform validation and test data using the fitted scaler
5. Use KFold with:
• n_splits = 3
• shuffle = True
• random_state = 42
6. Use GridSearchCV to tune the MLP regressor.
7. Tune the following hyperparameters:
• hidden_layer_sizes
• activation
• solver
• learning_rate_init
• alpha
8. Use at least the following values in your grid:
• hidden_layer_sizes: (32,), (64,), (64,32)
• activation: relu, tanh
• solver: adam, sgd
• learning_rate_init: 0.001, 0.01
• alpha: 0.0001, 0.001
9. Report:
• best hyperparameter combination
• best cross-validation score
10. Retrain the best model on the full training set.
11. Evaluate the final model on the test set.
2
12. Report the following metrics:
• Mean Squared Error (MSE)
• Mean Absolute Error (MAE)
• R2
13. Produce the following plots:
• predicted vs actual values
• training loss curve of the final model
Discussion:
• Why is feature scaling important for MLP regression?
• Why is 3-fold cross-validation more reliable than a single validation split?
• What does R2 indicate in this task?
• Which hyperparameters had the strongest effect on performance?
• Did the tuned model improve over a reasonable baseline configuration?
PartB–PyTorchMulti-ClassClassificationwithCNNs
and Hyperparameter Tuning (50%)
1. Load the Digits dataset.
2. Display:
• dataset shape
• number of classes
• one or more sample images
3. Normalize the image values.
4. Reshape the data so that each sample has shape:
(1, 8, 8)
5. Split the data into training, validation, and test sets.
6. Convert the data into PyTorch tensors.
7. Build a convolutional neural network for multi-class classification.
8. Your CNN must include:
• at least one convolutional layer
3
• an activation function
• a pooling layer
• at least one fully connected layer
• an output layer suitable for 10 classes
9. Train the model using CrossEntropyLoss.
10. Perform hyperparameter tuning by comparing multiple configurations.
11. Tune the following hyperparameters:
• activation function
• optimizer
• learning rate
• number of filters
• batch size
12. Use at least the following values in your experiments:
• activation function: ReLU, Tanh
• optimizer: Adam, SGD
• learning rate: 0.001, 0.0005
• number of filters: 16, 32
• batch size: 32, 64
13. Evaluate at least four different hyperparameter configurations.
14. Present the tested configurations in a results table.
15. For each epoch, track:
• training loss
• validation loss
• training accuracy
• validation accuracy
16. Plot:
• training loss vs validation loss
• training accuracy vs validation accuracy
17. Select the best configuration based on validation performance.
4
18. Evaluate the final selected model on the test set.
19. Report:
• accuracy
• precision
• recall
• F1-score
• confusion matrix
Discussion:
• Why are convolutional neural networks appropriate for image data?
• What is the role of convolution in this task?
• What is the role of pooling?
• Why is CrossEntropyLoss appropriate for multi-class classification?
• How can the training and validation plots be used to detect overfitting?
• Which hyperparameters had the strongest effect on classification performance?
Bonus – Save Best Weights Technique (10%)
1. During CNN training, monitor the validation loss.
2. Whenever the validation loss improves, save the current model weights.
3. After training finishes, reload the best saved weights.
4. Evaluate the restored model on the test set.
Discussion:
• Why might the best model occur before the final epoch?
• What is the difference between saving the best weights and simply using the last
epoch model?
Deliverables
Youmustsubmitasazipfilewiththenamingconvention{NameSurname} {StudentID}2.zip
the following:
1. Your Python notebook with the naming convention:
{NameSurname} {StudentID} NeuralNetworks.ipynb
2. A PDF report containing:
5
• key plots
• results tables
• concise discussion answers for each part
Naming convention:
{NameSurname} {StudentID} NeuralNetworks.pdf
Helpful Documentation
• Scikit-learn MLPRegressor:
https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.
MLPRegressor.html
• Scikit-learn GridSearchCV:
https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.
GridSearchCV.html
• PyTorch documentation:
https://pytorch.org/docs/stable/index.html
• PyTorch Conv2d:
https://pytorch.org/docs/stable/generated/torch.nn.Conv2d.html
• PyTorch CrossEntropyLoss:
https://pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html
Academic Integrity
All submitted work must be your own. Discussion of concepts is allowed, but code and
written explanations must be independently produced.