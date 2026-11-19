import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, Subset
import os
import numpy as np
import matplotlib.pyplot as plt
import time

PHI_SCALE = 15000
VORT_SCALE = 2e-4
DIV_SCALE = 5e-6

# CNN model definition
class VorticityCNN(nn.Module):
    def __init__(self):
        super(VorticityCNN, self).__init__()
        self.net = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1, dtype=torch.float64),
            nn.ReLU(),
            nn.Conv2d(32, 64, 3, padding=1, dtype=torch.float64),
            nn.ReLU(),
            nn.Conv2d(64, 3, 3, padding=1, dtype=torch.float64)
        )

    def forward(self, x):
        return self.net(x)

# Dataset class
class SWEETDataset(Dataset):
    def __init__(self, folder="./data/xi_ti_pairs_10D"):
        self.folder = folder
        self.inputs = sorted([f for f in os.listdir(folder) if f.startswith("xi")])
        self.targets = sorted([f for f in os.listdir(folder) if f.startswith("ti")])

    def __len__(self):
        return len(self.inputs)

    def __getitem__(self, idx):
        xi = torch.load(os.path.join(self.folder, self.inputs[idx]))
        ti = torch.load(os.path.join(self.folder, self.targets[idx]))
        return xi, ti

# Vorticity visualization
def plot_vorticity_comparison(pred, target, step_name):
    v_pred = pred.detach().cpu().numpy() * VORT_SCALE
    v_target = target.detach().cpu().numpy() * VORT_SCALE
    lat = np.linspace(-90, 90, v_pred.shape[0])
    lon = np.linspace(0, 360, v_pred.shape[1])

    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    axs[0].contourf(lon, lat, v_target, levels=100, cmap='viridis')
    axs[0].set_title("Ground Truth")
    axs[1].contourf(lon, lat, v_pred, levels=100, cmap='viridis')
    axs[1].set_title("Model Prediction")
    plt.savefig(f"compare_{step_name}.png")
    plt.close()

# Plot training and validation loss curves
def plot_training_curves(train_losses, val_rmses):
    epochs = np.arange(1, len(train_losses) + 1)
    plt.figure(figsize=(10, 5))
    plt.plot(epochs, train_losses, label="Training Loss")
    plt.plot(epochs, val_rmses, label="Validation RMSE")
    plt.xlabel("Epoch")
    plt.ylabel("Loss / RMSE")
    plt.title("Training and Validation Curves")
    plt.legend()
    plt.grid(True)
    plt.savefig("training_curves.png")
    plt.close()

# Training and evaluation
def train_model():
    print("[INFO] Loading dataset...")
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "xi_ti_pairs_10D")
    dataset = SWEETDataset(data_dir)

    print(f"[INFO] Dataset loaded: {len(dataset)} samples")

    n_total = len(dataset)
    n_train = int(0.7 * n_total)
    n_val = int(0.15 * n_total)
    n_test = n_total - n_train - n_val

    train_dataset = Subset(dataset, range(0, n_train))
    val_dataset = Subset(dataset, range(n_train, n_train + n_val))
    test_dataset = Subset(dataset, range(n_train + n_val, n_total))

    print(f"[INFO] Dataset split: {n_train} train, {n_val} val, {n_test} test")

    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=False)
    val_loader = DataLoader(val_dataset, batch_size=4, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=1, shuffle=False)

    print("[INFO] Initializing model, criterion, optimizer...")
    model = VorticityCNN().to(dtype=torch.float64)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    print("[INFO] Model initialized. Starting training loop...")

    train_losses = []
    val_rmses = []

    for epoch in range(10):
        print(f"[INFO] Starting epoch {epoch+1} / 10")
        model.train()
        total_train_loss = 0
        for step, (xi, ti) in enumerate(train_loader):
            optimizer.zero_grad()
            output = model(xi)
            loss = criterion(output, ti)
            loss.backward()
            optimizer.step()
            total_train_loss += loss.item()
            if (step+1) % 500 == 0:
                print(f"[Epoch {epoch+1}] Step {step+1}/{n_train} - Batch Loss: {loss.item():.6f}")

        avg_train_loss = total_train_loss / len(train_loader)
        train_losses.append(avg_train_loss)
        print(f"[Epoch {epoch+1}] Average Training Loss: {avg_train_loss:.6f}")

        model.eval()
        total_val_loss = 0
        with torch.no_grad():
            for xi, ti in val_loader:
                pred = model(xi)
                total_val_loss += criterion(pred, ti).item()
        avg_rmse = np.sqrt(total_val_loss / len(val_loader))
        val_rmses.append(avg_rmse)
        print(f"[Epoch {epoch+1}] Validation RMSE: {avg_rmse:.6f}")

    plot_training_curves(train_losses, val_rmses)
    print("[INFO] Training curves saved as training_curves.png")

    print("[INFO] Starting final test set evaluation...")
    model.eval()
    total_loss = 0
    with torch.no_grad():
        for xi, ti in test_loader:
            pred = model(xi)
            total_loss += criterion(pred, ti).item()
    test_rmse = np.sqrt(total_loss / len(test_loader))
    print(f"[INFO] Final Test RMSE: {test_rmse:.6f}")

    torch.save(model.state_dict(), "model_final_CNN.pt")
    print("Training complete! Model saved as model_final_CNN.pt")

    print("[INFO] Measuring inference time...")
    times = []
    with torch.no_grad():
        for i, (xi, ti) in enumerate(test_loader):
            if i >= 100:
                break
            start = time.time()
            _ = model(xi)
            end = time.time()
            times.append(end - start)
    print(f"[INFO] Average inference time per sample: {np.mean(times):.4f} seconds")

    print("[INFO] Generating comparison plot for one test sample...")
    xi, ti = next(iter(test_loader))
    pred = model(xi)
    pred_vort = pred[0, 1]
    target_vort = ti[0, 1]
    plot_vorticity_comparison(pred_vort, target_vort, "final_test")
    print("[INFO] Plot saved as compare_final_test.png")

if __name__ == "__main__":
    train_model()
