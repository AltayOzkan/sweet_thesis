
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, Subset
import os
import numpy as np
import matplotlib.pyplot as plt
import time
from torch_geometric.nn import GCNConv

PHI_SCALE = 15000
VORT_SCALE = 2e-4
DIV_SCALE = 5e-6
N_LAT, N_LON = 128, 256

#  Edge Index (4-neighbor grid graph) 
def generate_edge_index(n_lat, n_lon):
    edges = []
    for i in range(n_lat):
        for j in range(n_lon):
            idx = i * n_lon + j
            if i > 0:
                edges.append([idx, (i-1)*n_lon + j])
            if i < n_lat - 1:
                edges.append([idx, (i+1)*n_lon + j])
            edges.append([idx, i*n_lon + (j-1)%n_lon])
            edges.append([idx, i*n_lon + (j+1)%n_lon])
    return torch.tensor(edges, dtype=torch.long).T

#  Dataset 
class SWEETDataset(Dataset):
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.xi_files = sorted([f for f in os.listdir(data_dir) if f.startswith("xi")])
        self.ti_files = sorted([f for f in os.listdir(data_dir) if f.startswith("ti")])

    def __len__(self):
        return len(self.xi_files)

    def __getitem__(self, idx):
        xi = torch.load(os.path.join(self.data_dir, self.xi_files[idx]))
        ti = torch.load(os.path.join(self.data_dir, self.ti_files[idx]))
        xi = xi.permute(1, 2, 0).reshape(-1, 3).float()
        ti = ti.permute(1, 2, 0).reshape(-1, 3).float()
        return xi, ti

#  Improved GNN Model 
class AIFSInspiredGNN(nn.Module):
    def __init__(self, in_dim=3, hidden_dim=64, out_dim=3):
        super().__init__()
        self.gcn1 = GCNConv(in_dim, hidden_dim)
        self.gcn2 = GCNConv(hidden_dim, hidden_dim)
        self.gcn3 = GCNConv(hidden_dim, hidden_dim)
        self.gcn4 = GCNConv(hidden_dim, out_dim)

    def forward(self, x, edge_index):
        x1 = torch.relu(self.gcn1(x, edge_index))
        x2 = torch.relu(self.gcn2(x1, edge_index))
        x3 = torch.relu(self.gcn3(x2 + x1, edge_index))
        out = self.gcn4(x3 + x2, edge_index)
        return out

#  Visualization 
def plot_vorticity_comparison(pred, target, step_name):
    v_pred = pred.detach().cpu().numpy().reshape(N_LAT, N_LON) * VORT_SCALE
    v_target = target.detach().cpu().numpy().reshape(N_LAT, N_LON) * VORT_SCALE
    lat = np.linspace(-90, 90, N_LAT)
    lon = np.linspace(0, 360, N_LON)
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    axs[0].contourf(lon, lat, v_target, levels=100, cmap='viridis')
    axs[0].set_title("Ground Truth")
    axs[1].contourf(lon, lat, v_pred, levels=100, cmap='viridis')
    axs[1].set_title("Model Prediction")
    plt.savefig(f"compare_{step_name}.png")
    plt.close()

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
    plt.savefig("training_curves_gnn.png")
    plt.close()

#  Train Function 
def train_model():
    print("[INFO] Loading dataset...")

    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "xi_ti_pairs_10D")
    dataset = SWEETDataset(data_dir)

    print(f"[INFO] Dataset loaded: {len(dataset)} samples")

    n_total = len(dataset)
    n_train = int(0.7 * n_total)
    n_val = int(0.15 * n_total)
    n_test = n_total - n_train - n_val
    print(f"[INFO] Dataset split: {n_train} train, {n_val} val, {n_test} test")

    train_set = Subset(dataset, range(0, n_train))
    val_set = Subset(dataset, range(n_train, n_train + n_val))
    test_set = Subset(dataset, range(n_train + n_val, n_total))

    train_loader = DataLoader(train_set, batch_size=4, shuffle=False)
    val_loader = DataLoader(val_set, batch_size=4, shuffle=False)
    test_loader = DataLoader(test_set, batch_size=1, shuffle=False)

    print("[INFO] Generating edge index...")
    edge_index = generate_edge_index(N_LAT, N_LON).to("cpu")
    print("[INFO] Initializing model...")
    model = AIFSInspiredGNN()
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    train_losses, val_rmses = [], []
    for epoch in range(10):
        print(f"[INFO] Starting epoch {epoch+1} / 10")
        model.train()
        total_train_loss = 0
        for step, (xi, ti) in enumerate(train_loader):
            xi, ti = xi[0], ti[0]
            optimizer.zero_grad()
            pred = model(xi, edge_index)
            loss = criterion(pred, ti)
            loss.backward()
            optimizer.step()
            total_train_loss += loss.item()
            if (step+1) % 500 == 0:
                print(f"[Epoch {epoch+1}] Step {step+1}/{len(train_loader)} Loss: {loss.item():.6f}")
        avg_loss = total_train_loss / len(train_loader)
        train_losses.append(avg_loss)

        model.eval()
        val_loss = 0
        with torch.no_grad():
            for xi, ti in val_loader:
                xi, ti = xi[0], ti[0]
                pred = model(xi, edge_index)
                val_loss += criterion(pred, ti).item()
        val_rmse = np.sqrt(val_loss / len(val_loader))
        val_rmses.append(val_rmse)
        print(f"[Epoch {epoch+1}] Train Loss: {avg_loss:.6f} | Val RMSE: {val_rmse:.6f}")

    plot_training_curves(train_losses, val_rmses)
    print("[INFO] Training curves saved as training_curves_gnn.png")
    torch.save(model.state_dict(), "model_final_GNN.pt")
    print("[INFO] Model saved as model_final_GNN.pt")

    print("[INFO] Inference Time Evaluation...")
    times = []
    with torch.no_grad():
        for i, (xi, ti) in enumerate(test_loader):
            if i >= 100:
                break
            xi = xi[0]
            start = time.time()
            _ = model(xi, edge_index)
            end = time.time()
            times.append(end - start)
    print(f"[INFO] Avg Inference Time: {np.mean(times):.4f} seconds")

    print("[INFO] Generating final prediction visualization...")
    xi, ti = next(iter(test_loader))
    xi, ti = xi[0], ti[0]
    pred = model(xi, edge_index)
    plot_vorticity_comparison(pred[:, 1], ti[:, 1], "final_test_gnn")
    print("[INFO] Plot saved as compare_final_test.png")
    print("GNN training complete.")

if __name__ == "__main__":
    train_model()