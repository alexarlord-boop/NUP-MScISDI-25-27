# IS502 ML Assignment 2 — Design Spec
**Date:** 2026-04-18  
**Student:** Aleksandr Petrunin (1251114137)  
**Deliverable:** `AleksandrPetrunin_1251114137_NeuralNetworks.ipynb`

---

## Problem

Implement and evaluate neural network models for two tasks:
- **Part A**: MLP regression on California Housing (scikit-learn)
- **Part B**: CNN multi-class classification on Digits (PyTorch)
- **Bonus**: Save-best-weights technique during CNN training

---

## Approach

Single linear notebook (Option A) — one `.ipynb` file, sections numbered to match the rubric. Markdown cells written in a student exploratory voice: observations, interpretations, surprises — not textbook recitation.

---

## Part A — MLP Regression

### Steps
1. Load `fetch_california_housing()`, display shape, feature names, summary stats
2. Train/test split (80/20, `random_state=42`)
3. Fit `StandardScaler` on train only; transform val/test
4. `GridSearchCV` with `KFold(n_splits=3, shuffle=True, random_state=42)`:
   - `hidden_layer_sizes`: (32,), (64,), (64,32)
   - `activation`: relu, tanh
   - `solver`: adam, sgd
   - `learning_rate_init`: 0.001, 0.01
   - `alpha`: 0.0001, 0.001
   - Scoring: `neg_mean_squared_error`
5. Report best params, best CV score
6. Retrain best estimator on full training set
7. Evaluate on test: MSE, MAE, R²
8. Plots: predicted vs actual scatter, training loss curve (`loss_curve_`)

### Markdown Commentary Points
- Before EDA: what California Housing is and what we're predicting
- After stats: note on feature scale differences and why that matters for gradient-based optimisers
- After grid search: which hyperparameters seemed most influential, any surprises
- After metrics: plain-language interpretation of R², MSE relative to target range

### Discussion (rubric questions)
- Why feature scaling is important for MLP
- Why 3-fold CV is more reliable than a single split
- What R² indicates
- Which hyperparameters had strongest effect
- Did tuning improve over a baseline?

---

## Part B — CNN Multi-Class Classification

### Steps
1. Load `load_digits()`, display shape, class count, sample images
2. Normalise pixel values (÷16 to get [0,1])
3. Reshape to `(N, 1, 8, 8)`
4. Split: 70% train / 15% val / 15% test (`random_state=42`)
5. Convert to PyTorch tensors, create `DataLoader`s
6. Define `DigitsCNN`:
   - `Conv2d(1, filters, 3, padding=1)` → activation → `MaxPool2d(2)` → `Flatten` → `Linear` → `Linear(10)`
7. Train-eval loop: track train/val loss + accuracy per epoch
8. Hyperparameter configurations (≥4):
   - Config 1: ReLU, Adam, lr=0.001, filters=16, batch=32
   - Config 2: ReLU, Adam, lr=0.001, filters=32, batch=64
   - Config 3: Tanh, SGD, lr=0.001, filters=16, batch=32
   - Config 4: ReLU, SGD, lr=0.0005, filters=32, batch=32
9. Results table: config × metrics
10. Select best config by validation accuracy
11. **Bonus**: during best-config training, save weights whenever val loss improves (`torch.save`); reload after training
12. Evaluate final model on test: accuracy, precision, recall, F1, confusion matrix heatmap

### Markdown Commentary Points
- Before CNN section: why a flat MLP struggles with 8×8 image structure
- After training each config: brief note on loss/accuracy curves — is it converging? overfitting?
- After confusion matrix: which digit pairs get confused and why (visual similarity)

### Discussion (rubric questions)
- Why CNNs suit image data
- Role of convolution / pooling
- Why CrossEntropyLoss for multi-class
- How train/val plots detect overfitting
- Which hyperparameters most affected performance

### Bonus Discussion
- Why best model may occur before final epoch
- Difference between best-weights and last-epoch model

---

## Infrastructure

- Python 3.14 in `.venv`
- Install if missing: `scikit-learn`, `torch`, `torchvision`, `matplotlib`, `seaborn`, `pandas`
- All random states fixed to 42 for reproducibility

---

## File Naming

- Notebook: `AleksandrPetrunin_1251114137_NeuralNetworks.ipynb`
- Location: `Sem 2 Assignments/IS502 ML/`
