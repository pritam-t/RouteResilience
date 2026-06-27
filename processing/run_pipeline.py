import os
import random
import numpy as np
import torch
import matplotlib.pyplot as plt
import networkx as nx

from PIL import Image
from torchvision import transforms
from skimage.morphology import skeletonize
import sknw


# =========================
# CONFIG
# =========================
INPUT_DIR = "assets/sample_images"
OUTPUT_DIR = "assets/outputs"

MASK_DIR = os.path.join(OUTPUT_DIR, "mask")
SKEL_DIR = os.path.join(OUTPUT_DIR, "skeleton")
GRAPH_DIR = os.path.join(OUTPUT_DIR, "graph")
DAMAGED_DIR = os.path.join(OUTPUT_DIR, "damaged")
FINAL_DIR = os.path.join(OUTPUT_DIR, "combined_4panel")

for d in [MASK_DIR, SKEL_DIR, GRAPH_DIR, DAMAGED_DIR, FINAL_DIR]:
    os.makedirs(d, exist_ok=True)


# =========================
# LOAD MODEL
# =========================
device = torch.device("cpu")

model = torch.load("model\unet_resnet34_best.pth", map_location=device)
model.eval()


transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor()
])


# =========================
# PIPELINE FUNCTIONS
# =========================
def predict_mask(image):
    img = transform(image).unsqueeze(0)

    with torch.no_grad():
        pred = model(img)

    mask = torch.sigmoid(pred).squeeze().numpy()
    mask = (mask > 0.5).astype(np.uint8)

    return mask


def build_graph(mask):
    skeleton = skeletonize(mask).astype(np.uint8)
    graph = sknw.build_sknw(skeleton)
    return skeleton, graph


def damage_graph(G, ratio=0.1):
    H = G.copy()
    nodes = list(H.nodes())

    remove = random.sample(nodes, int(len(nodes) * ratio))
    H.remove_nodes_from(remove)

    return H


def save_4panel(image, mask, skeleton, graph, damaged_graph, save_path):
    fig, ax = plt.subplots(2, 2, figsize=(10, 10))

    # 1. Satellite
    ax[0, 0].imshow(image)
    ax[0, 0].set_title("Satellite")
    ax[0, 0].axis("off")

    # 2. Mask
    ax[0, 1].imshow(mask, cmap="gray")
    ax[0, 1].set_title("Road Mask")
    ax[0, 1].axis("off")

    # 3. Skeleton + Graph
    pos = {n: n for n in graph.nodes()}
    ax[1, 0].imshow(skeleton, cmap="gray")
    nx.draw(graph, pos, node_size=1, width=0.3, ax=ax[1, 0])
    ax[1, 0].set_title("Skeleton + Graph")

    # 4. Damaged Graph
    pos2 = {n: n for n in damaged_graph.nodes()}
    nx.draw(damaged_graph, pos2, node_size=1, width=0.3, ax=ax[1, 1])
    ax[1, 1].set_title("Damaged Network")

    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()


# =========================
# MAIN PROCESSOR
# =========================
def process_image(path, name):
    print(f"\nProcessing: {name}")

    image = Image.open(path).convert("RGB")

    # 1. MASK
    mask = predict_mask(image)
    plt.imsave(os.path.join(MASK_DIR, f"{name}_mask.png"), mask, cmap="gray")

    # 2. SKELETON + GRAPH
    skeleton, graph = build_graph(mask)
    plt.imsave(os.path.join(SKEL_DIR, f"{name}_skeleton.png"), skeleton, cmap="gray")

    graph_path = os.path.join(GRAPH_DIR, f"{name}.graphml")
    nx.write_graphml(graph, graph_path)

    # 3. DAMAGE SIMULATION
    damaged_graph = damage_graph(graph)
    plt.figure(figsize=(5, 5))
    nx.draw(damaged_graph, pos={n: n for n in damaged_graph.nodes()}, node_size=1, width=0.3)
    plt.gca().invert_yaxis()
    dmg_path = os.path.join(DAMAGED_DIR, f"{name}_damaged.png")
    plt.savefig(dmg_path)
    plt.close()

    # 4. FINAL 4-PANEL OUTPUT
    final_path = os.path.join(FINAL_DIR, f"{name}_summary.png")

    save_4panel(image, mask, skeleton, graph, damaged_graph, final_path)

    print(f"Saved outputs for {name}")


# =========================
# RUN ALL IMAGES
# =========================
if __name__ == "__main__":

    files = [f for f in os.listdir(INPUT_DIR)
             if f.lower().endswith((".png", ".jpg", ".jpeg"))]

    if len(files) == 0:
        print("No images found in sample_images folder")
        exit()

    for f in files:
        name = os.path.splitext(f)[0]
        path = os.path.join(INPUT_DIR, f)

        process_image(path, name)

    print("\nDONE: All images processed successfully 🚀")