# MachineLearning – Neural Network Time Integrator
> by: Kaidiliya DILIXIATI
---
## Overview
This work was developed during my internship and focuses on integrating
machine learning models into SWEET as a new time integrator.

## Main steps completed:
- Generated training data from SWEET simulations.
- Split the data into training and testing sets.
- Trained neural network models (CNN, GNN) on the training data, Tested the models on unseen data and produced plots to evaluate results.
- Saved the trained models as `.pt` files for inference. 

## Changes performed
The following changes were implemented in SWEET:

- **New file**
  - `src/include/sweet/TimeTree/InteriorNodes/NN.hpp`:  
    Neural network (NN) time integrator.

- **Modified files for registration**
  - `src/include/sweet/Data/GenericContainer/Base.hpp`
  - `src/include/sweet/TimeTree/InteriorNodes_Registry.hpp`
  - `src/programs/PDE_SWESphere2D/DataContainer/Simulation.hpp`

- **Build system**
  - Updated `SConstruct` to automatically detect Python headers and libraries.


- **Python scripts**
  - Added a new folder `MachineLearning/` with the following scripts:
    - `python_NN.py`: interface between SWEET and Python, used to export datasets from SWEET.
    - `train_CNN.py`: training script for convolutional neural networks (CNN) using the exported datasets.
    - `train_GNN.py`: training script for graph neural networks (GNN) using the exported datasets.
    - `__init__.py`: marks the folder as a Python package.

  These scripts were developed as part of the internship to enable data export,
  model training, and evaluation.


## How to compile and run

1. **Activate the SWEET environment**
```bash
. ./activate.sh
```
2. **Compile the program (example with PDE_SWESphere2D)**
```bash
scons --program=programs/PDE_SWESphere2D
```
3. **Run to generate datasets with the NN time integrator**

```bash
./build/programs/PDE_SWESphere2D_COMP_plspec_pldeal_spspec_spdeal_fft_thomp_release  -M 128 --timestepping-method="NN(ERK(ln, order=4))" --dt=300 --benchmark-name=galewsky -t 129600 -o 129600 -v 2
```

4. **Python training scripts**
The `MachineLearning/` folder contains scripts to train and test ML models on
datasets exported from SWEET:

```bash
# Train a CNN model
python3 MachineLearning/train_CNN.py

# Train a GNN model
python3 MachineLearning/train_GNN.py
```
Each script:

Splits the dataset into 60% training, 20% validation, 20% test.

Trains the model and saves the final weights as .pt files
(e.g., model_final_CNN.pt, model_final_GNN.pt).

Produces plots of training curves and prediction results to evaluate model performance.

Model weights are not included in this repository.
